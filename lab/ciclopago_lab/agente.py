"""Agente explicador (H4): explica cada cuota con los hechos del motor y nunca inventa cifras.

- `hechos_plan` arma los hechos (la única fuente de cifras que el agente puede citar).
- `explicar_llm` llama a Claude si hay ANTHROPIC_API_KEY; si no, `explicar_plantilla` produce
  una explicación determinista con las mismas reglas.
- `validar` extrae cada número del texto y lo busca en los hechos; un número que no está es
  una cifra inventada y bloquea la explicación.
"""
from __future__ import annotations

import json
import os
import re

import numpy as np

from .motor import FilaPeriodo

MODELO = "claude-opus-5-5"


def etapa(un: np.ndarray) -> list[str]:
    q1, q2 = np.quantile(un, [1 / 3, 2 / 3])
    return ["valle" if u <= q1 else "cima" if u >= q2 else "transición" for u in un]


def hechos_plan(filas: list[FilaPeriodo], un_esperada: np.ndarray, factor: float) -> list[dict]:
    et = etapa(un_esperada)
    out = []
    for f, u, e in zip(filas, un_esperada, et):
        out.append({
            "periodo": f.n, "fecha": f.fecha.isoformat(), "dias": f.dias, "etapa": e,
            "cuota": round(f.cuota_programada, 2), "capital": round(f.capital_programado, 2),
            "interes": round(f.interes, 2), "seguros": round(f.desgravamen + f.multirriesgo, 2),
            "utilidad_neta_esperada": round(float(u), 2),
            "cuota_sobre_un": round(f.cuota_programada / u, 2) if u > 0 else None,
            "factor": factor, "saldo_final": round(f.saldo_final, 2),
        })
    return out


def explicar_plantilla(h: list[dict]) -> str:
    lineas = []
    for x in h:
        base = (f"Periodo {x['periodo']} ({x['fecha']}): cuota de S/ {x['cuota']:,.2f}. "
                f"La utilidad neta esperada es S/ {x['utilidad_neta_esperada']:,.2f} y la etapa es {x['etapa']}. ")
        if x["capital"] <= 0.01:
            base += (f"Solo cubre seguros (S/ {x['seguros']:,.2f}) e interés (S/ {x['interes']:,.2f}); "
                     "no amortiza capital porque el negocio está en su punto bajo.")
        elif x["etapa"] == "cima":
            base += (f"Es alta porque en la cima se amortiza el máximo capital posible (S/ {x['capital']:,.2f}) "
                     "después de cubrir seguros e interés.")
        else:
            base += f"Amortiza S/ {x['capital']:,.2f} de capital, lo que la capacidad de esta etapa permite."
        if x["cuota_sobre_un"] is not None:
            base += f" La relación cuota/utilidad es {x['cuota_sobre_un']:.2f}, por debajo del factor {x['factor']:.2f}."
        lineas.append(base)
    return "\n".join(lineas)


def explicar_llm(h: list[dict]) -> str | None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODELO, max_tokens=4000,
        system=("Eres el asistente del Asesor de Negocios de una caja municipal. Explica en español, "
                "para el comité, por qué cada cuota es alta o baja. Usa SOLO cifras que aparezcan en los "
                "hechos JSON, con el mismo redondeo. No calcules cifras nuevas."),
        messages=[{"role": "user", "content": json.dumps(h, ensure_ascii=False)}],
    )
    return msg.content[0].text


_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _numeros_permitidos(h: list[dict]) -> set[float]:
    ok: set[float] = set()
    for x in h:
        for k, v in x.items():
            if isinstance(v, (int, float)) and v is not None:
                for d in (0, 1, 2):
                    ok.add(round(float(v), d))
                ok.add(round(float(v) * 100, 0))  # porcentajes
            if k == "fecha":
                ok.update(float(p) for p in v.split("-"))
    return ok


def validar(texto: str, h: list[dict]) -> list[float]:
    """Devuelve las cifras del texto que no están en los hechos (cifras inventadas)."""
    ok = _numeros_permitidos(h)
    malos = []
    for s in _NUM.findall(texto):
        v = float(s.replace(",", ""))
        if v <= 36 and v == int(v):   # ordinales y conteos pequeños (periodo 3, 12 meses)
            continue
        if not any(abs(v - a) <= 0.005 for a in ok):
            malos.append(v)
    return malos
