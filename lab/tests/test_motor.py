"""Pruebas del motor contra cálculos manuales (valores fijados a mano) e invariantes."""
from datetime import date

import pytest

from ciclopago_lab import motor as m

P = m.Producto("Pequeña Empresa", factor=0.85, tea=0.35, tasa_desgravamen=0.0096)
P_SIN_SEG = m.Producto("Sin seguros", factor=0.85, tea=0.35, tasa_desgravamen=0.0)
D0 = date(2026, 1, 15)
FECHAS = [date(2026, 2, 15), date(2026, 3, 15)]  # 31 y 28 días


def test_ted_base_360():
    # (1.35)^(1/360) - 1, calculado a mano
    assert m.ted(0.35) == pytest.approx(0.000833971, abs=1e-9)


def test_cargos_por_dias_exactos():
    i, d, s = m.cargos_periodo(10_000, 31, P)
    assert i == pytest.approx(261.79, abs=0.01)   # 10000 * (1.35^(31/360) - 1)
    assert d == pytest.approx(8.27, abs=0.01)     # 10000 * 0.0096 * 31 / 360
    assert s == 0


def test_imputacion_parcial_y_pendientes_no_capitalizan():
    filas = m.simular(10_000, D0, FECHAS, [5_000, 5_000], P, pagos=[200, 6_000])
    f1, f2 = filas
    # Pago de 200: primero seguros (8.27), luego interés (191.73); no alcanza capital.
    assert f1.pagado_seguros == pytest.approx(8.27, abs=0.01)
    assert f1.pagado_interes == pytest.approx(191.73, abs=0.01)
    assert f1.pagado_capital == 0
    assert f1.pend_interes == pytest.approx(70.06, abs=0.01)
    assert f1.pend_capital == pytest.approx(5_000)
    # El pendiente suma a la deuda total, pero no al saldo de capital.
    assert f1.saldo_final == pytest.approx(10_000)
    assert f1.deuda_total == pytest.approx(10_070.06, abs=0.01)
    # Periodo 2: interés sobre 10 000 (no sobre 10 070) por 28 días.
    assert f2.interes == pytest.approx(10_000 * (1.35 ** (28 / 360) - 1), abs=1e-6)
    # Primero se paga el interés pendiente.
    assert f2.pagado_interes == pytest.approx(70.06 + f2.interes, abs=0.01)


def test_cuota_fija_cancela_el_credito_con_cuotas_iguales():
    fechas = m.calendario_mensual(D0, 12)
    caps = m.plan_cuota_fija(15_000, D0, fechas, P)
    filas = m.simular(15_000, D0, fechas, caps, P)
    cuotas = [f.cuota_programada for f in filas]
    assert max(cuotas) - min(cuotas) < 0.01
    assert filas[-1].saldo_final == pytest.approx(0, abs=0.01)


@pytest.mark.parametrize("caps", [
    [1_000] * 10,                                   # amortización lineal
    [0, 0, 500, 3_000, 4_000, 2_500, 0, 0, 0, 0],    # plan estacional con gracia
])
def test_tcea_sin_seguros_es_igual_a_la_tea(caps):
    """Invariante: sin seguros, el costo efectivo es la TEA para cualquier estructura."""
    fechas = m.calendario_mensual(D0, len(caps))
    filas = m.simular(10_000, D0, fechas, caps, P_SIN_SEG)
    assert m.tcea(10_000, D0, filas) == pytest.approx(0.35, abs=1e-6)


def test_tcea_con_seguros_supera_la_tea():
    fechas = m.calendario_mensual(D0, 12)
    caps = m.plan_cuota_fija(15_000, D0, fechas, P)
    filas = m.simular(15_000, D0, fechas, caps, P)
    assert m.tcea(15_000, D0, filas) > 0.35


def test_multirriesgo_sobre_valor_asegurable():
    p = m.Producto("Con multirriesgo", 0.85, 0.35, 0.0, tasa_multirriesgo=0.003, valor_asegurable=20_000)
    _, _, s = m.cargos_periodo(10_000, 30, p)
    assert s == pytest.approx(20_000 * 0.003 * 30 / 360)


def test_tea_no_puede_superar_tope_bcrp():
    with pytest.raises(ValueError):
        m.Producto("X", 0.85, tea=0.90)


def test_factor_menor_que_uno():
    with pytest.raises(ValueError):
        m.Producto("X", 1.0, tea=0.35)
