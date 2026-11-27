"""Clientes sintéticos (Q14): patrón real del sector x desviación propia + ruido.

Se guarda el ciclo verdadero (pasado y futuro) para poder medir el modelo. Una parte de los
clientes miente de forma sembrada (Q15): exagera su valle, infla sus ventas o declara un
margen mayor que el real.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .patrones import Patron

MENTIRAS = ("valle", "inflado", "margen")
SIGMA_DECLARADO = 0.15   # error honesto de lo que el cliente declara
SIGMA_EVIDENCIA = 0.03   # comprobantes electrónicos y billeteras digitales
SIGMA_IDIO = 0.04        # ruido mensual propio del negocio


@dataclass
class Cliente:
    id: str
    rubro: str
    mes_desembolso: int               # 1..12; el desembolso es el día 15 de ese mes
    meses_pasados: np.ndarray         # 12 meses calendario previos (1..12)
    meses_futuros: np.ndarray         # 12 meses calendario de las fechas de pago
    ventas_pasadas: np.ndarray        # verdad
    ventas_futuras: np.ndarray        # verdad
    margen: float                     # verdad
    gastos_fijos: float
    carga_familiar: float
    ventas_declaradas: np.ndarray
    margen_declarado: float
    evidencia: np.ndarray             # ventas de los 3 últimos meses según transacciones
    mentira: str | None
    desplazamiento: int               # meses que su ciclo se adelanta o atrasa vs el sector

    def un(self, ventas: np.ndarray, margen: float | None = None) -> np.ndarray:
        m = self.margen if margen is None else margen
        return ventas * m - self.gastos_fijos - self.carga_familiar

    @property
    def un_futura(self) -> np.ndarray:
        return self.un(self.ventas_futuras)


def generar(pat: Patron, n: int, seed: int, tasa_mentira: float = 0.3) -> list[Cliente]:
    r = pat.rubro
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a = int(rng.integers(1, 13))
        pasados = (np.arange(a - 12, a) - 1) % 12 + 1
        futuros = (np.arange(a + 1, a + 13) - 1) % 12 + 1
        L = np.log(r.ventas_media) + rng.normal(0, 0.25)
        k = int(rng.choice([-1, 0, 1], p=[0.2, 0.6, 0.2]))
        delta = (np.roll(pat.mu, k) - pat.mu) + rng.normal(0, 0.06, 12)
        y1, y2 = rng.choice(len(pat.nu), size=2, replace=False)

        def ventas(meses, anio):
            idx = meses - 1
            return np.exp(L + pat.mu[idx] + delta[idx] + pat.nu[anio][idx] + rng.normal(0, SIGMA_IDIO, 12))

        vp, vf = ventas(pasados, y1), ventas(futuros, y2)
        margen = float(np.clip(r.margen + rng.normal(0, 0.03), 0.08, 0.9))
        gf = r.gastos_fijos * float(np.exp(rng.normal(0, 0.15)))
        cf = r.carga_familiar * float(np.exp(rng.normal(0, 0.15)))
        decl = vp * np.exp(rng.normal(0, SIGMA_DECLARADO, 12))
        evid = vp[-3:] * np.exp(rng.normal(0, SIGMA_EVIDENCIA, 3))
        mdecl = margen + rng.normal(0, 0.02)
        mentira = None
        if rng.random() < tasa_mentira:
            mentira = MENTIRAS[i % 3]
            if mentira == "valle":
                bajos = decl < np.median(decl)
                decl = np.where(bajos, decl * rng.uniform(0.45, 0.65, 12), decl)
            elif mentira == "inflado":
                decl = decl * rng.uniform(1.30, 1.60)
            else:
                mdecl = margen + rng.uniform(0.10, 0.15)
        out.append(Cliente(f"{r.clave}-{i:03d}", r.clave, a, pasados, futuros, vp, vf, margen,
                           gf, cf, decl, float(mdecl), evid, mentira, k))
    return out
