"""Patrón sectorial-zonal: índice estacional mensual por rubro a partir de series públicas.

Con STL sobre el logaritmo de la serie se obtienen:
- mu[m]: índice estacional medio (log, centrado) del mes m;
- nu[año, m]: desviación de cada año respecto de mu (variabilidad interanual real);
- sd[m]: desviación típica interanual por mes.
Si no hay serie mensual del rubro, se construye el patrón con el calendario comercial y la
fuente queda declarada como supuesto.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from . import fuentes


@dataclass
class Rubro:
    clave: str
    nombre: str
    zona: str
    fuente: str                    # "bcrp:<code>" o "calendario"
    nivel_geografico: str          # nivel efectivamente usado (Q17)
    margen: float                  # margen bruto típico (1 - costo variable / ventas)
    ventas_media: float            # S/ al mes, escala del rubro
    gastos_fijos: float            # S/ al mes
    carga_familiar: float          # S/ al mes
    calendario: list[float] | None = None
    proxy_fen: tuple[str, float] | None = None   # (rubro de referencia, multiplicador)
    nota: str = ""


RUBROS = [
    Rubro("esparrago_viru", "Productor de espárrago", "Virú, La Libertad", "bcrp:PN01792AM",
          "nacional (La Libertad concentra la producción; no hay serie mensual regional en BCRPData)",
          margen=0.45, ventas_media=22_000, gastos_fijos=2_200, carga_familiar=1_200,
          nota="Producción nacional de espárrago (miles de t), BCRP."),
    Rubro("transporte_carga", "Transporte de carga agrícola", "Chao-Virú, La Libertad", "bcrp:PN01756AM",
          "nacional (índice agrícola)", margen=0.40, ventas_media=16_000, gastos_fijos=2_000,
          carga_familiar=1_100, nota="PBI agrícola (índice 2007=100), BCRP."),
    Rubro("bodega_trujillo", "Bodega", "Trujillo", "bcrp:PN01767AM", "nacional (PBI comercio)",
          margen=0.22, ventas_media=30_000, gastos_fijos=1_600, carga_familiar=1_300,
          nota="PBI comercio (índice 2007=100), BCRP."),
    Rubro("libreria_trujillo", "Librería y útiles", "Trujillo", "calendario",
          "calendario comercial (campaña escolar)", margen=0.32, ventas_media=14_000,
          gastos_fijos=1_400, carga_familiar=1_000,
          calendario=[1.35, 2.30, 2.20, 1.00, 0.65, 0.60, 0.70, 0.65, 0.60, 0.60, 0.65, 1.00],
          proxy_fen=("bodega_trujillo", 1.0),
          nota="Supuesto documentado: campaña escolar ene-mar, Navidad en dic."),
    Rubro("restaurante_huanchaco", "Restaurante de playa", "Huanchaco, Trujillo", "calendario",
          "calendario comercial (verano, Semana Santa, Fiestas Patrias, Festival de la Primavera)",
          margen=0.38, ventas_media=18_000, gastos_fijos=2_000, carga_familiar=1_100,
          calendario=[1.65, 1.75, 1.30, 1.05, 0.70, 0.65, 1.00, 0.80, 0.90, 0.85, 0.70, 1.10],
          proxy_fen=("bodega_trujillo", 2.0),
          nota="Supuesto documentado: verano dic-mar; el FEN 2017 golpeó el turismo de playa."),
]

FEN_2017 = [(2017, m) for m in (2, 3, 4, 5)]  # El Niño costero 2017
ANIOS_ATIPICOS = [2017, 2020, 2021]  # FEN costero y pandemia: no forman el año típico


@dataclass
class Patron:
    rubro: Rubro
    mu: np.ndarray                       # (12,) log-índice medio, centrado
    nu: np.ndarray                       # (años, 12) desviaciones interanuales
    sd: np.ndarray                       # (12,)
    anios: list[int]
    shock_fen: np.ndarray = field(default_factory=lambda: np.zeros(12))  # log, por mes
    procedencia: dict = field(default_factory=dict)

    @property
    def indice(self) -> np.ndarray:
        return np.exp(self.mu)


def _desde_serie(r: Rubro) -> Patron:
    code = r.fuente.split(":")[1]
    d = fuentes.bcrp_mensual(code)
    s = pd.Series({pd.Timestamp(a, m, 1): v for a, m, v in d["serie"]}).asfreq("MS")
    s = s.interpolate()
    log = np.log(s)
    res = STL(log, period=12, robust=True).fit()
    df = pd.DataFrame({"seas": res.seasonal, "resid": res.resid})
    df["anio"], df["mes"] = df.index.year, df.index.month
    mu = df.groupby("mes")["seas"].mean().to_numpy().copy()
    mu -= mu.mean()
    # año típico: estacional + residuo, sin los meses del FEN 2017 (se tratan como shock)
    df["total"] = df["seas"] + df["resid"]
    piv = df.pivot(index="anio", columns="mes", values="total")
    piv = piv.drop(index=ANIOS_ATIPICOS, errors="ignore").dropna()
    nu = piv.to_numpy().copy() - mu
    nu -= nu.mean(axis=1, keepdims=True)  # solo forma, no nivel
    shock = np.zeros(12)
    for a, m in FEN_2017:
        shock[m - 1] = df.loc[(df.anio == a) & (df.mes == m), "resid"].iloc[0]
    return Patron(r, mu, nu, nu.std(axis=0, ddof=1), list(piv.index), shock,
                  {"fuente": d["nombre"], "url": d["url"], "descargado": d["descargado"],
                   "observaciones": len(d["serie"])})


def _desde_calendario(r: Rubro, ref: Patron | None, seed: int = 7) -> Patron:
    mu = np.log(np.array(r.calendario))
    mu -= mu.mean()
    rng = np.random.default_rng(seed)
    nu = rng.normal(0, 0.10, size=(15, 12))
    nu -= nu.mean(axis=1, keepdims=True)
    shock = ref.shock_fen * r.proxy_fen[1] if ref is not None else np.zeros(12)
    return Patron(r, mu, nu, np.full(12, 0.10), list(range(2010, 2025)), shock,
                  {"fuente": "Calendario comercial (supuesto)",
                   "variabilidad": "sd interanual supuesta 0.10",
                   "shock_fen": f"{r.proxy_fen[1]}x el residuo FEN 2017 de {r.proxy_fen[0]}"})


def construir_patrones() -> dict[str, Patron]:
    out: dict[str, Patron] = {}
    for r in RUBROS:
        if r.fuente.startswith("bcrp:"):
            out[r.clave] = _desde_serie(r)
    for r in RUBROS:
        if r.fuente == "calendario":
            out[r.clave] = _desde_calendario(r, out.get(r.proxy_fen[0]))
    return out
