"""Motor financiero determinista de CicloPago.

Reglas (FAQ NEG-01, preguntas 6 y 7):
- TEA única -> TED base 360; el interés se aplica por los días exactos de cada periodo
  sobre el saldo de capital: interés = saldo * ((1 + TED)^días - 1).
- Seguros con interés simple base 360: desgravamen sobre el saldo de capital,
  multirriesgo sobre el valor asegurable: seguro = base * tasa_anual * días / 360.
- Orden de imputación: primero los pendientes (seguros, interés, capital) y luego los del
  periodo (seguros, interés, capital). Cualquiera puede pagarse parcialmente.
- Lo no cubierto queda pendiente en su concepto: suma a la deuda total, no al saldo de
  capital (no se capitaliza).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Producto:
    nombre: str
    factor: float                 # tope Cuota/Utilidad Neta (< 1)
    tea: float                    # tasa efectiva anual, p. ej. 0.35
    tasa_desgravamen: float = 0.0096   # anual simple sobre el saldo (0.08 % mensual)
    tasa_multirriesgo: float = 0.0     # anual simple sobre el valor asegurable
    valor_asegurable: float = 0.0
    tea_maxima_bcrp: float = 0.8343    # referencia de tope; la TEA no puede superarla

    def __post_init__(self):
        if not 0 < self.factor < 1:
            raise ValueError("El factor debe estar entre 0 y 1")
        if self.tea > self.tea_maxima_bcrp:
            raise ValueError("La TEA supera la tasa máxima del BCRP")


def ted(tea: float) -> float:
    """Tasa efectiva diaria base 360."""
    return (1 + tea) ** (1 / 360) - 1


def factor_interes(tea: float, dias: int) -> float:
    """Fracción de interés del periodo: (1 + TED)^días - 1 == (1 + TEA)^(días/360) - 1."""
    return (1 + tea) ** (dias / 360) - 1


def dias_periodos(desembolso: date, fechas: list[date]) -> list[int]:
    previas = [desembolso] + fechas[:-1]
    dias = [(f - p).days for p, f in zip(previas, fechas)]
    if any(d <= 0 for d in dias):
        raise ValueError("Las fechas de pago deben ser crecientes")
    return dias


def calendario_mensual(desembolso: date, n: int, dia: int = 15) -> list[date]:
    fechas, y, m = [], desembolso.year, desembolso.month
    for _ in range(n):
        m += 1
        if m > 12:
            m, y = 1, y + 1
        fechas.append(date(y, m, dia))
    return fechas


@dataclass
class FilaPeriodo:
    n: int
    fecha: date
    dias: int
    saldo_inicial: float
    interes: float
    desgravamen: float
    multirriesgo: float
    capital_programado: float
    cuota_programada: float
    pago: float
    pagado_seguros: float
    pagado_interes: float
    pagado_capital: float
    pend_seguros: float
    pend_interes: float
    pend_capital: float
    saldo_final: float

    @property
    def deuda_total(self) -> float:
        return self.saldo_final + self.pend_seguros + self.pend_interes


def cargos_periodo(saldo: float, dias: int, p: Producto) -> tuple[float, float, float]:
    interes = saldo * factor_interes(p.tea, dias)
    desg = saldo * p.tasa_desgravamen * dias / 360
    multi = p.valor_asegurable * p.tasa_multirriesgo * dias / 360
    return interes, desg, multi


def simular(monto: float, desembolso: date, fechas: list[date], capital: list[float],
            p: Producto, pagos: list[float] | None = None) -> list[FilaPeriodo]:
    """Simula un plan definido por su amortización programada de capital por periodo.

    La cuota programada de cada periodo es pendientes + seguros + interés + capital programado.
    `pagos` permite simular que el cliente paga menos (escenario adverso); por defecto paga
    la cuota programada completa.
    """
    dias = dias_periodos(desembolso, fechas)
    saldo = monto
    ps = pi = pc = 0.0  # pendientes por concepto
    filas = []
    for i, (f, d, a) in enumerate(zip(fechas, dias, capital)):
        interes, desg, multi = cargos_periodo(saldo, d, p)
        a = min(a, max(saldo - pc, 0.0))
        cap_obj = min(a + pc, saldo)  # el capital pendiente se suma al exigible del periodo
        cuota = ps + pi + desg + multi + interes + cap_obj
        pago = cuota if pagos is None else pagos[i]
        resto = pago
        # 1) pendientes, en orden seguros, interés, capital
        pag_s = min(resto, ps); resto -= pag_s
        pag_i = min(resto, pi); resto -= pag_i
        # 2) conceptos del periodo, en orden seguros, interés, capital
        seg = desg + multi
        x = min(resto, seg); pag_s += x; resto -= x
        x = min(resto, interes); pag_i += x; resto -= x
        pag_c = min(resto, cap_obj); resto -= pag_c
        ps = ps + seg - pag_s
        pi = pi + interes - pag_i
        pc = cap_obj - pag_c
        saldo_ini = saldo
        saldo -= pag_c
        filas.append(FilaPeriodo(i + 1, f, d, saldo_ini, interes, desg, multi, a, cuota, pago,
                                 pag_s, pag_i, pag_c, ps, pi, pc, saldo))
    return filas


def plan_cuota_fija(monto: float, desembolso: date, fechas: list[date], p: Producto,
                    tol: float = 1e-7) -> list[float]:
    """Amortizaciones de un plan de cuota fija (cuota total constante, incluidos seguros)."""
    dias = dias_periodos(desembolso, fechas)

    def saldo_final(c: float) -> tuple[float, list[float]]:
        saldo, caps = monto, []
        for d in dias:
            i, s1, s2 = cargos_periodo(saldo, d, p)
            a = c - i - s1 - s2
            caps.append(a)
            saldo -= a
        return saldo, caps

    lo, hi = 0.0, monto * 2
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if saldo_final(mid)[0] > 0:
            lo = mid
        else:
            hi = mid
    return saldo_final(hi)[1]


def tir_diaria(flujos: list[tuple[int, float]]) -> float:
    """TIR diaria de flujos (día, monto) por bisección."""
    def vpn(r):
        return sum(m / (1 + r) ** t for t, m in flujos)
    lo, hi = 0.0, 0.01
    for _ in range(200):
        mid = (lo + hi) / 2
        if vpn(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def tcea(monto: float, desembolso: date, filas: list[FilaPeriodo]) -> float:
    """TCEA base 360 a partir de los pagos efectivos (cuotas con seguros)."""
    flujos = [(0, -monto)] + [((f.fecha - desembolso).days, f.pago) for f in filas]
    return (1 + tir_diaria(flujos)) ** 360 - 1


@dataclass
class Resumen:
    interes_total: float
    seguros_total: float
    tcea: float
    cuotas: list[float] = field(default_factory=list)
    concentracion_max: float = 0.0
    periodos_gracia: int = 0


def resumir(monto: float, desembolso: date, filas: list[FilaPeriodo]) -> Resumen:
    caps = [f.pagado_capital for f in filas]
    return Resumen(
        interes_total=sum(f.interes for f in filas),
        seguros_total=sum(f.desgravamen + f.multirriesgo for f in filas),
        tcea=tcea(monto, desembolso, filas),
        cuotas=[f.cuota_programada for f in filas],
        concentracion_max=max(caps) / monto,
        periodos_gracia=sum(1 for f in filas if f.saldo_inicial > 1e-6 and f.capital_programado < 1e-6),
    )
