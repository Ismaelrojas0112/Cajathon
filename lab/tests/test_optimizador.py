"""Pruebas del optimizador: cada plan factible cumple todas las restricciones."""
from datetime import date

import numpy as np
import pytest

from ciclopago_lab import motor as m, optimizador as o

P = m.Producto("PE", factor=0.85, tea=0.35)
D0 = date(2027, 3, 15)
F = m.calendario_mensual(D0, 12)
UN = np.array([1500, 1400, 1300, 1200, 1500, 2500, 4000, 5000, 5200, 4500, 2500, 1600.0])


@pytest.mark.parametrize("objetivo", ["holgura", "interes"])
def test_plan_cumple_restricciones(objetivo):
    rs = o.Restricciones(factor_asesor=0.80, objetivo=objetivo)
    r = o.plan_adaptado(15_000, D0, F, P, UN, None, rs)
    assert r.factible
    filas = m.simular(15_000, D0, F, r.capital, P)
    cuotas = np.array([f.cuota_programada for f in filas])
    assert np.all(cuotas <= rs.factor_asesor * UN + 1e-6)          # factor por periodo
    assert max(r.capital) <= rs.concentracion_max * 15_000 + 1e-6  # concentración
    assert filas[-1].saldo_final == pytest.approx(0, abs=0.01)     # cancela el crédito
    assert sum(1 for a in r.capital if a < 0.02 * 15_000 - 1e-6) <= rs.max_gracia


def test_holgura_iguala_la_relacion_cuota_utilidad():
    r = o.plan_adaptado(15_000, D0, F, P, UN, None, o.Restricciones(0.80))
    cuotas = np.array([f.cuota_programada for f in m.simular(15_000, D0, F, r.capital, P)])
    ratio = cuotas / UN
    # con holgura, el peor periodo queda muy por debajo del tope
    assert ratio.max() < 0.80 * 0.8


def test_holgura_no_cuesta_mas_que_lo_necesario():
    """La v1 es la de menor interés; la de holgura cuesta más, pero poco."""
    def interes(obj):
        r = o.plan_adaptado(15_000, D0, F, P, UN, None, o.Restricciones(0.80, objetivo=obj))
        return sum(f.interes for f in m.simular(15_000, D0, F, r.capital, P))
    assert interes("interes") <= interes("holgura") <= interes("interes") * 1.25


def test_no_factible_con_diagnostico():
    r = o.plan_adaptado(200_000, D0, F, P, UN, None, o.Restricciones(0.80))
    assert not r.factible and "monto" in r.diagnostico
