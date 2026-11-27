"""Score de Consistencia (Q15): cruza lo declarado con el sector y con la evidencia.

Tres reglas, cada una con un umbral fijado antes de correr el laboratorio:
- forma: lo declarado se aleja del patrón sectorial más de lo plausible (chi-cuadrado) o
  el valle declarado es más profundo de lo que el sector y el ruido explican;
- nivel: lo declarado en los meses con evidencia de transacciones no coincide con ella;
- margen: el margen declarado está fuera del rango del rubro.
Cada regla que se activa genera una pregunta de verificación para la visita.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import stats

from .patrones import Patron
from .sinteticos import SIGMA_DECLARADO, SIGMA_EVIDENCIA, SIGMA_IDIO, Cliente

UMBRAL_P_FORMA = 0.01
UMBRAL_Z_VALLE = -2.5
UMBRAL_NIVEL = 0.20      # |log(declarado / evidencia)| promedio
UMBRAL_Z_MARGEN = 2.5
SD_MARGEN_RUBRO = 0.036  # dispersión de márgenes entre clientes del rubro


@dataclass
class Score:
    score: int
    alerta: bool
    reglas: dict = field(default_factory=dict)
    preguntas: list[str] = field(default_factory=list)


def evaluar(c: Cliente, pat: Patron, tau_c: float) -> Score:
    idx = c.meses_pasados - 1
    r = np.log(c.ventas_declaradas) - pat.mu[idx]
    r = r - r.mean()
    var = tau_c ** 2 + pat.sd[idx] ** 2 + SIGMA_DECLARADO ** 2 + SIGMA_IDIO ** 2
    chi2 = float(np.sum(r ** 2 / var))
    p_forma = float(stats.chi2.sf(chi2, df=11))
    # valle: el mes más bajo frente a lo esperado
    z_valle = float(np.min(r / np.sqrt(var)))
    nivel = float(np.mean(np.log(c.ventas_declaradas[-3:] / c.evidencia)))
    z_margen = (c.margen_declarado - pat.rubro.margen) / SD_MARGEN_RUBRO
    reglas = {"p_forma": p_forma, "z_valle": z_valle, "nivel": nivel, "z_margen": z_margen}
    preguntas, penal = [], 0
    if p_forma < UMBRAL_P_FORMA or z_valle < UMBRAL_Z_VALLE:
        penal += 40
        m = int(c.meses_pasados[int(np.argmin(r / np.sqrt(var)))])
        preguntas.append(f"Las ventas declaradas del mes {m} son mucho más bajas de lo que el rubro y la "
                         "zona explican. Pida comprobantes, compras a proveedores o movimientos de ese mes.")
    if abs(nivel) > UMBRAL_NIVEL:
        penal += 35
        preguntas.append(f"Lo declarado en los últimos 3 meses difiere {np.expm1(abs(nivel)):.0%} de las "
                         "transacciones registradas. Verifique cuaderno de ventas y billeteras digitales.")
    if z_margen > UMBRAL_Z_MARGEN:
        penal += 25
        preguntas.append(f"El margen declarado ({c.margen_declarado:.0%}) está por encima del rango del rubro "
                         f"({pat.rubro.margen:.0%} ± 7 pp). Verifique precios de compra y de venta.")
    return Score(max(0, 100 - penal), bool(preguntas), reglas, preguntas)
