"""Descarga de series públicas con caché y procedencia (Q16).

Se descarga una vez; después el pipeline corre offline desde `data/cache/`.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

CACHE = Path(__file__).resolve().parent.parent / "data" / "cache"
BCRP_URL = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{code}/json/{ini}/{fin}"
MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6,
         "Jul": 7, "Ago": 8, "Sep": 9, "Set": 9, "Oct": 10, "Nov": 11, "Dic": 12}


def bcrp_mensual(code: str, ini: str = "2010-1", fin: str = "2025-12", refrescar: bool = False) -> dict:
    """Devuelve {"code", "nombre", "url", "descargado", "serie": [[año, mes, valor], ...]}."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"bcrp_{code}_{ini}_{fin}.json"
    if f.exists() and not refrescar:
        return json.loads(f.read_text(encoding="utf-8"))
    url = BCRP_URL.format(code=code, ini=ini, fin=fin)
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    d = r.json()
    serie = []
    for p in d["periods"]:
        mes, anio = p["name"].split(".")
        v = p["values"][0]
        try:
            serie.append([int(anio), MESES[mes], float(v)])
        except ValueError:
            continue  # "n.d."
    out = {"code": code, "nombre": d["config"]["series"][0]["name"], "url": url,
           "descargado": datetime.now(timezone.utc).isoformat(timespec="seconds"), "serie": serie}
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out
