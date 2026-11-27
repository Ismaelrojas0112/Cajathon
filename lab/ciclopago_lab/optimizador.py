"""Optimizador del plan adaptado (Q8, Q9): programación lineal entera mixta (scipy.optimize.milp, solver HiGHS).

Variables: capital amortizado A_t >= 0 y g_t binaria (periodo de gracia, sin capital).
Saldo S_t = S_{t-1} - A_t, con S_0 = monto. El interés y el desgravamen son lineales en el
saldo, así que la cuota también lo es:
    cuota_t = S_{t-1} * (fi_t + td * d_t / 360) + multirriesgo_t + A_t
Restricciones duras por periodo:
    cuota_t <= factor_asesor * UN_esperada_t        (regla del producto, con el factor del asesor)
    cuota_t <= factor_producto * UN_p20_t           (solo en la variante robusta)
    A_t <= concentracion_max * monto                 (concentración de capital)
    A_t >= capital_min * monto * (1 - g_t), sum g_t <= max_gracia
Objetivo (Restricciones.objetivo):
  "holgura" (por defecto): primero minimiza k, la mayor relación cuota/UN esperada (maximiza la
    holgura mínima), y con k fijo minimiza interés + seguros;
  "interes": solo minimiza interés + seguros (versión 1, la de Q8; el laboratorio mostró que lleva
    cada cuota al tope y deja sin holgura).
Sin solución factible se reporta "no factible" con diagnóstico; no se degrada a cuota fija.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from . import motor as m


@dataclass
class Restricciones:
    factor_asesor: float
    concentracion_max: float = 0.30
    max_gracia: int = 3
    capital_min: float = 0.02
    objetivo: str = "holgura"   # "holgura": max. holgura mínima y luego min. costo; "interes": solo min. costo


@dataclass
class Resultado:
    factible: bool
    capital: list[float] | None
    diagnostico: str = ""


def _tasas(desembolso, fechas, p: m.Producto):
    dias = m.dias_periodos(desembolso, fechas)
    r = [m.factor_interes(p.tea, d) + p.tasa_desgravamen * d / 360 for d in dias]
    fijo = [p.valor_asegurable * p.tasa_multirriesgo * d / 360 for d in dias]
    return r, fijo


def plan_adaptado(monto: float, desembolso: date, fechas: list[date], p: m.Producto,
                  un_esperada: np.ndarray, un_baja: np.ndarray | None, rs: Restricciones) -> Resultado:
    n = len(fechas)
    r, fijo = _tasas(desembolso, fechas, p)
    r, fijo = np.array(r), np.array(fijo)
    un = np.asarray(un_esperada, dtype=float)
    cap = rs.factor_asesor * un
    if un_baja is not None:  # variante robusta
        cap = np.minimum(cap, p.factor * np.asarray(un_baja))
    # x = [A_0..A_{n-1}, g_0..g_{n-1}, k];  S_{t-1} = monto - sum_{j<t} A_j
    # costo = sum_t r_t S_{t-1} = const - sum_j A_j * sum_{t>j} r_t
    N = 2 * n + 1
    costo = np.concatenate([-np.array([r[j + 1:].sum() for j in range(n)]), np.zeros(n + 1)])
    filas, lo, hi = [], [], []
    for t in range(n):
        a = np.zeros(N); a[:t] = -r[t]; a[t] = 1          # cuota_t <= cap_t
        filas.append(a); lo.append(-np.inf); hi.append(cap[t] - fijo[t] - r[t] * monto)
        b = a.copy(); b[2 * n] = -un[t]                    # cuota_t <= k * UN_t
        filas.append(b); lo.append(-np.inf); hi.append(-fijo[t] - r[t] * monto)
    a = np.zeros(N); a[:n] = 1
    filas.append(a); lo.append(monto); hi.append(monto)              # se amortiza todo
    for t in range(n):  # A_t >= capital_min * monto * (1 - g_t)
        a = np.zeros(N); a[t] = 1; a[n + t] = rs.capital_min * monto
        filas.append(a); lo.append(rs.capital_min * monto); hi.append(np.inf)
    a = np.zeros(N); a[n:2 * n] = 1
    filas.append(a); lo.append(0); hi.append(rs.max_gracia)            # periodos de gracia
    cons = LinearConstraint(np.array(filas), lo, hi)
    integ = np.r_[np.zeros(n), np.ones(n), 0]
    ub = np.r_[np.full(n, rs.concentracion_max * monto), np.ones(n), 10.0]

    def resolver(c, k_max):
        return milp(c, constraints=cons, integrality=integ,
                    bounds=Bounds(np.zeros(N), np.r_[ub[:-1], k_max]), options={"time_limit": 20})

    k_max = 10.0
    if rs.objetivo == "holgura":
        e = np.zeros(N); e[2 * n] = 1
        r1 = resolver(e, k_max)
        if r1.status != 0:
            return Resultado(False, None, diagnosticar(monto, desembolso, fechas, p, list(cap), rs))
        k_max = r1.x[2 * n] * 1.002 + 1e-9
    res = resolver(costo, k_max)
    if res.status != 0:
        return Resultado(False, None, diagnosticar(monto, desembolso, fechas, p, list(cap), rs))
    return Resultado(True, [max(v, 0.0) for v in res.x[:n]])


def diagnosticar(monto, desembolso, fechas, p, cap, rs) -> str:
    r, fijo = _tasas(desembolso, fechas, p)
    neg = [t + 1 for t in range(len(fechas)) if cap[t] <= 0]
    bajos = [t + 1 for t in range(len(fechas)) if 0 < cap[t] < monto * r[t] + fijo[t]]
    partes = []
    if neg:
        partes.append(f"la capacidad de pago es nula o negativa en los periodos {neg}")
    if bajos:
        partes.append(f"en los periodos {bajos} la capacidad no cubriría seguros e interés del saldo inicial")
    partes.append("el monto supera lo que el ciclo permite amortizar con estas restricciones")
    return "; ".join(partes)


def monto_maximo(desembolso, fechas, p, un_esperada, un_baja, rs, hi: float = 500_000) -> float:
    lo = 0.0
    for _ in range(18):
        mid = (lo + hi) / 2
        if plan_adaptado(mid, desembolso, fechas, p, un_esperada, un_baja, rs).factible:
            lo = mid
        else:
            hi = mid
    return lo


def monto_maximo_cuota_fija(desembolso, fechas, p, un_por_periodo: np.ndarray, factor: float) -> float:
    """La cuota fija escala con el monto: M_max = M0 * min(capacidad) / cuota(M0)."""
    m0 = 10_000.0
    caps = m.plan_cuota_fija(m0, desembolso, fechas, p)
    cuota = m.simular(m0, desembolso, fechas, caps, p)[0].cuota_programada
    return max(0.0, m0 * float(np.min(factor * un_por_periodo)) / cuota)
