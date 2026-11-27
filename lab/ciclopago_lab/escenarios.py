"""Escenarios adversos sobre las ventas verdaderas del año del crédito."""
from __future__ import annotations

import numpy as np

from .sinteticos import Cliente

# Choque de El Niño costero (feb-may) por rubro. Supuesto explícito: las series nacionales
# del BCRP casi no muestran el FEN 2017 (ver reporte), así que se usa un choque de estrés.
CHOQUE_FEN = {"esparrago_viru": 0.30, "transporte_carga": 0.30, "restaurante_huanchaco": 0.35,
              "bodega_trujillo": 0.15, "libreria_trujillo": 0.15}


def base(c: Cliente) -> np.ndarray:
    return c.ventas_futuras


def caida_ventas(c: Cliente, caida: float = 0.20) -> np.ndarray:
    return c.ventas_futuras * (1 - caida)


def campania_retrasada(c: Cliente, meses: int = 1) -> np.ndarray:
    """El ciclo llega un mes tarde: cada periodo recibe las ventas del mes anterior."""
    return np.roll(c.ventas_futuras, meses)


def el_nino(c: Cliente) -> np.ndarray:
    v = c.ventas_futuras.copy()
    s = CHOQUE_FEN[c.rubro]
    v[np.isin(c.meses_futuros, [2, 3, 4, 5])] *= 1 - s
    return v


ESCENARIOS = {"base": base, "caida_20": caida_ventas, "campania_retrasada": campania_retrasada,
              "el_nino": el_nino}
