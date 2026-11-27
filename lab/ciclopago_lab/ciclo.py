"""Modelo de ciclo: bayesiano jerárquico conjugado (Q10), sin PyMC.

log ventas[m] = L + mu[m] + delta[m] + nu[m] + error
  mu    : patrón sectorial-zonal (datos públicos)            -> fijo
  delta : desviación propia del cliente ~ N(0, tau_c^2)       -> se aprende del cliente
  nu    : variación del año (sector) ~ N(0, sd[m]^2)          -> distinta cada año
  error : lo declarado ~ N(0, s_decl^2); evidencia ~ N(0, s_ev^2)

tau_c se estima por Bayes empírico con todos los clientes del rubro (partial pooling).
El pronóstico del año del crédito usa L + mu + delta y un nu nuevo.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .patrones import Patron
from .sinteticos import SIGMA_DECLARADO, SIGMA_EVIDENCIA, SIGMA_IDIO, Cliente

SIGMA_MARGEN = 0.025  # incertidumbre del margen declarado (puntos de margen)


@dataclass
class Estimacion:
    ventas_media: np.ndarray
    un_media: np.ndarray
    un_p10: np.ndarray
    un_p20: np.ndarray
    un_p90: np.ndarray
    log_media: np.ndarray
    log_sd: np.ndarray


def tau_cliente(pat: Patron, clientes: list[Cliente]) -> float:
    """Bayes empírico: varianza de forma no explicada por el sector ni por el ruido."""
    v = []
    for c in clientes:
        r = np.log(c.ventas_declaradas) - pat.mu[c.meses_pasados - 1]
        v.append(np.var(r - r.mean(), ddof=1))
    t2 = np.mean(v) - np.mean(pat.sd ** 2) - SIGMA_DECLARADO ** 2 - SIGMA_IDIO ** 2
    return float(np.sqrt(max(t2, 0.03 ** 2)))


def estimar(c: Cliente, pat: Patron, tau_c: float, s_decl: float = SIGMA_DECLARADO,
            n_sim: int = 4000, seed: int = 0) -> Estimacion:
    # estado x = [L, delta_1..12, nu_1..12] (indexado por mes calendario)
    k = 25
    ys, H, R = [], [], []
    for j, m in enumerate(c.meses_pasados):
        ys.append(np.log(c.ventas_declaradas[j]) - pat.mu[m - 1])
        h = np.zeros(k); h[0] = 1; h[m] = 1; h[12 + m] = 1
        H.append(h); R.append(s_decl ** 2 + SIGMA_IDIO ** 2)
    for j, m in enumerate(c.meses_pasados[-3:]):
        ys.append(np.log(c.evidencia[j]) - pat.mu[m - 1])
        h = np.zeros(k); h[0] = 1; h[m] = 1; h[12 + m] = 1
        H.append(h); R.append(SIGMA_EVIDENCIA ** 2 + SIGMA_IDIO ** 2)
    y, H, Rinv = np.array(ys), np.array(H), np.diag(1 / np.array(R))
    m0 = np.zeros(k); m0[0] = y.mean()
    P0 = np.diag([1.0] + [tau_c ** 2] * 12 + list(pat.sd ** 2))
    P0inv = np.linalg.inv(P0)
    Ppost = np.linalg.inv(P0inv + H.T @ Rinv @ H)
    mpost = Ppost @ (P0inv @ m0 + H.T @ Rinv @ y)
    # pronóstico: L + mu + delta + nu_nuevo + ruido propio
    F = np.zeros((12, k))
    for i, m in enumerate(c.meses_futuros):
        F[i, 0] = 1; F[i, m] = 1
    idx = c.meses_futuros - 1
    media = F @ mpost + pat.mu[idx]
    cov = F @ Ppost @ F.T + np.diag(pat.sd[idx] ** 2 + SIGMA_IDIO ** 2)
    rng = np.random.default_rng(seed)
    draws = rng.multivariate_normal(media, cov, size=n_sim)
    margen = rng.normal(c.margen_declarado, SIGMA_MARGEN, size=(n_sim, 1))
    un = np.exp(draws) * margen - c.gastos_fijos - c.carga_familiar
    return Estimacion(np.exp(draws).mean(0), un.mean(0), np.percentile(un, 10, 0),
                      np.percentile(un, 20, 0), np.percentile(un, 90, 0), media, np.sqrt(np.diag(cov)))


def un_promedio(c: Cliente) -> np.ndarray:
    """Práctica actual: un ingreso estándar único (promedio de meses altos y bajos)."""
    return np.full(12, c.ventas_declaradas.mean() * c.margen_declarado - c.gastos_fijos - c.carga_familiar)


def un_solo_sector(c: Cliente, pat: Patron) -> np.ndarray:
    """Patrón del sector escalado al nivel declarado, sin ajuste al cliente."""
    nivel = c.ventas_declaradas.mean() / np.exp(pat.mu[c.meses_pasados - 1]).mean()
    v = nivel * np.exp(pat.mu[c.meses_futuros - 1])
    return v * c.margen_declarado - c.gastos_fijos - c.carga_familiar
