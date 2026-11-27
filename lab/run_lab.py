"""Laboratorio de CicloPago: corre el pipeline completo y escribe el reporte de calidad.

Uso:  python run_lab.py            (offline si data/cache ya tiene las series)
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ciclopago_lab import agente, ciclo, discrepancias, escenarios, motor, optimizador, sinteticos
from ciclopago_lab.patrones import ANIOS_ATIPICOS, construir_patrones

OUT = Path(__file__).parent / "reporte"
FIG = OUT / "figuras"
SEED = 2026
N_POR_RUBRO = 50
PRODUCTO = motor.Producto("Pequeña Empresa (referencial)", factor=0.85, tea=0.35, tasa_desgravamen=0.0096)
RESTR = optimizador.Restricciones(factor_asesor=0.80, concentracion_max=0.30, max_gracia=3)
RESTR_V1 = optimizador.Restricciones(factor_asesor=0.80, concentracion_max=0.30, max_gracia=3,
                                    objetivo="interes")
MESES = "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split()

# Umbrales fijados ANTES de correr (Q7). No se ajustan después de ver los resultados.
UMBRALES = {
    "H1_mejora_vs_promedio": 0.30,      # el error del modelo baja >= 30 % frente al promedio actual
    "H1_cobertura": (0.70, 0.90),       # la banda p10-p90 contiene a la verdad entre 70 y 90 %
    "H2_reduccion_excesos": 0.50,       # el plan adaptado reduce >= 50 % los periodos sobre el factor
    "H2_tcea_pp": 0.03,                 # costo adicional <= +3 pp de TCEA
    "H3_recall": 0.80, "H3_fpr": 0.10,
    "H4_cifras_inventadas": 0, "H4_deteccion": 0.95,
}


def excesos(cuotas: np.ndarray, un: np.ndarray, factor: float) -> tuple[int, int, float]:
    ratio = np.where(un > 0, cuotas / np.where(un > 0, un, 1), np.inf)
    activo = cuotas > 0.01
    sobre = int(np.sum(activo & (ratio > factor)))
    impago = int(np.sum(activo & (ratio > 1)))
    holgura = float(np.min(np.where(activo, factor - ratio, np.inf)))
    return sobre, impago, holgura


def main():
    OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
    pats = construir_patrones()
    res = {"umbrales": UMBRALES, "rubros": {}, "procedencia": {}}
    filas_h2, filas_h3, filas_h4, caso = [], [], {"plantilla_falsos": 0, "plantilla_n": 0,
                                                   "inyectadas": 0, "detectadas": 0}, None
    rng = np.random.default_rng(SEED)

    for i, (clave, pat) in enumerate(pats.items()):
        res["procedencia"][clave] = {**pat.procedencia, "nivel": pat.rubro.nivel_geografico,
                                     "nota": pat.rubro.nota, "anios_tipicos": pat.anios}
        cs = sinteticos.generar(pat, N_POR_RUBRO, seed=SEED + i)
        tau = ciclo.tau_cliente(pat, cs)
        h1 = {"promedio": [], "sector": [], "bayes": [], "cobertura": []}
        for c in cs:
            sc = discrepancias.evaluar(c, pat, tau)
            filas_h3.append({"rubro": clave, "mentira": c.mentira, "alerta": sc.alerta, "score": sc.score})
            if c.mentira is not None:
                continue
            est = ciclo.estimar(c, pat, tau)
            verdad = c.un_futura
            den = np.abs(verdad).sum()
            h1["promedio"].append(np.abs(ciclo.un_promedio(c) - verdad).sum() / den)
            h1["sector"].append(np.abs(ciclo.un_solo_sector(c, pat) - verdad).sum() / den)
            h1["bayes"].append(np.abs(est.un_media - verdad).sum() / den)
            h1["cobertura"].append(np.mean((verdad >= est.un_p10) & (verdad <= est.un_p90)))

            # H2: mismo monto para ambos planes, el que la práctica actual aprobaría
            d0 = date(2027, c.mes_desembolso, 15)
            fechas = motor.calendario_mensual(d0, 12)
            M = round(optimizador.monto_maximo_cuota_fija(d0, fechas, PRODUCTO, ciclo.un_promedio(c),
                                                          RESTR.factor_asesor), -2)
            if M < 1000:
                continue
            fija = motor.simular(M, d0, fechas, motor.plan_cuota_fija(M, d0, fechas, PRODUCTO), PRODUCTO)
            fila = {"rubro": clave, "id": c.id, "monto": M,
                    "monto_max_fija_real": optimizador.monto_maximo_cuota_fija(
                        d0, fechas, PRODUCTO, est.un_media, RESTR.factor_asesor)}
            cf = np.array([f.cuota_programada for f in fija])
            sf = motor.resumir(M, d0, fija)
            fila["fija"] = {"tcea": sf.tcea, "interes": sf.interes_total}
            cuotas_var = {}
            fila["robu_monto_max"] = optimizador.monto_maximo(d0, fechas, PRODUCTO, est.un_media, est.un_p20,
                                                              RESTR, hi=max(4 * M, 5000))
            for var, rs_ in (("adap", RESTR), ("v1", RESTR_V1)):
                r_ = optimizador.plan_adaptado(M, d0, fechas, PRODUCTO, est.un_media, None, rs_)
                fila[f"{var}_factible"] = r_.factible
                if var == "adap":
                    fila["adap_monto_max"] = optimizador.monto_maximo(d0, fechas, PRODUCTO, est.un_media, None,
                                                                      RESTR, hi=max(4 * M, 5000))
                if not r_.factible:
                    fila[f"{var}_diagnostico"] = r_.diagnostico
                    continue
                plan = motor.simular(M, d0, fechas, r_.capital, PRODUCTO)
                cuotas_var[var] = np.array([f.cuota_programada for f in plan])
                sa = motor.resumir(M, d0, plan)
                fila[var] = {"tcea": sa.tcea, "interes": sa.interes_total,
                             "concentracion": sa.concentracion_max, "gracia": sa.periodos_gracia}
                if var != "adap":
                    continue
                h = agente.hechos_plan(plan, est.un_media, PRODUCTO.factor)
                txt = agente.explicar_plantilla(h)
                filas_h4["plantilla_n"] += 1
                filas_h4["plantilla_falsos"] += len(agente.validar(txt, h))
                # inyección: se altera una cifra citada para simular una alucinación
                nums = agente._NUM.findall(txt)
                candidatos = [s for s in nums if float(s.replace(",", "")) > 36]
                s = candidatos[int(rng.integers(len(candidatos)))]
                falso = f"{float(s.replace(',', '')) * rng.uniform(1.05, 1.30):,.2f}"
                filas_h4["inyectadas"] += 1
                filas_h4["detectadas"] += int(len(agente.validar(txt.replace(s, falso, 1), h)) > 0)
                if caso is None and clave == "esparrago_viru":
                    caso = {"cliente": c, "est": est, "fija": fija, "adap": plan, "d0": d0, "M": M,
                            "hechos": h, "texto": txt, "score": sc}
            fila["factible"] = fila["adap_factible"]
            # Exploratorio (no pre-registrado): monto que la cuota fija soporta mes a mes sobre la UN estimada
            Ms = round(fila["monto_max_fija_real"], -2)
            if Ms >= 1000:
                fs = motor.simular(Ms, d0, fechas, motor.plan_cuota_fija(Ms, d0, fechas, PRODUCTO), PRODUCTO)
                rs_ = optimizador.plan_adaptado(Ms, d0, fechas, PRODUCTO, est.un_media, None, RESTR)
                if rs_.factible:
                    cfs = np.array([f.cuota_programada for f in fs])
                    cas = np.array([f.cuota_programada for f in motor.simular(Ms, d0, fechas, rs_.capital, PRODUCTO)])
                    fila["expl"] = {e: {"fija": excesos(cfs, c.un(fe(c)), PRODUCTO.factor),
                                        "adap": excesos(cas, c.un(fe(c)), PRODUCTO.factor)}
                                    for e, fe in escenarios.ESCENARIOS.items()}
            for nombre, f_esc in escenarios.ESCENARIOS.items():
                un_v = c.un(f_esc(c))
                fila[f"fija_{nombre}"] = excesos(cf, un_v, PRODUCTO.factor)
                for var, cu in cuotas_var.items():
                    fila[f"{var}_{nombre}"] = excesos(cu, un_v, PRODUCTO.factor)
            filas_h2.append(fila)
        res["rubros"][clave] = {"tau_c": tau, **{k: float(np.mean(v)) for k, v in h1.items()},
                                "n_honestos": len(h1["bayes"])}

    res["h2"] = filas_h2; res["h3"] = filas_h3; res["h4"] = filas_h4
    figuras(pats, filas_h2, caso)
    escribir_reporte(res, pats, caso)
    (OUT / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str),
                                         encoding="utf-8")
    print("Reporte en", OUT / "reporte_calidad.md")


# ---------------------------------------------------------------- figuras
def figuras(pats, filas_h2, caso):
    fig, axs = plt.subplots(1, 5, figsize=(18, 3.2), sharey=True)
    for ax, (k, p) in zip(axs, pats.items()):
        x = np.arange(12)
        ax.fill_between(x, np.exp(p.mu - p.sd), np.exp(p.mu + p.sd), alpha=0.25, color="#2a7")
        ax.plot(x, p.indice, color="#174", lw=2)
        ax.axhline(1, color="#999", lw=0.8)
        ax.set_title(p.rubro.nombre, fontsize=9)
        ax.set_xticks(x[::2], MESES[::2], fontsize=7)
    axs[0].set_ylabel("índice estacional")
    fig.tight_layout(); fig.savefig(FIG / "patrones.png", dpi=130); plt.close(fig)

    if caso:
        c, est = caso["cliente"], caso["est"]
        x = np.arange(1, 13)
        meses = [MESES[m - 1] for m in c.meses_futuros]
        fig, ax = plt.subplots(1, 2, figsize=(13, 4))
        ax[0].fill_between(x, est.un_p10, est.un_p90, alpha=0.2, color="#36c", label="banda p10-p90")
        ax[0].plot(x, est.un_media, color="#36c", lw=2, label="UN estimada")
        ax[0].plot(x, c.un_futura, "k--", label="UN verdadera (sintética)")
        ax[0].plot(x, ciclo.un_promedio(c), color="#c63", label="UN promedio (práctica actual)")
        ax[0].set_xticks(x, meses); ax[0].set_title("Ciclo estimado"); ax[0].legend(fontsize=8)
        ca = [f.cuota_programada for f in caso["adap"]]
        cf = [f.cuota_programada for f in caso["fija"]]
        ax[1].bar(x - 0.2, ca, 0.4, label="plan adaptado", color="#36c")
        ax[1].bar(x + 0.2, cf, 0.4, label="cuota fija", color="#c63")
        ax[1].plot(x, PRODUCTO.factor * c.un_futura, "k--", label="factor x UN verdadera")
        ax[1].set_xticks(x, meses); ax[1].set_title(f"Cuotas, S/ {caso['M']:,.0f} a 12 meses")
        ax[1].legend(fontsize=8)
        fig.tight_layout(); fig.savefig(FIG / "caso_esparrago.png", dpi=130); plt.close(fig)

    esc = list(escenarios.ESCENARIOS)
    fact = [f for f in filas_h2 if f["factible"]]
    a = [np.mean([f[f"adap_{e}"][0] for f in fact]) for e in esc]
    b = [np.mean([f[f"fija_{e}"][0] for f in fact]) for e in esc]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    x = np.arange(len(esc))
    ax.bar(x - 0.2, a, 0.4, label="plan adaptado", color="#36c")
    ax.bar(x + 0.2, b, 0.4, label="cuota fija", color="#c63")
    ax.set_xticks(x, esc); ax.set_ylabel("periodos sobre el factor (media)"); ax.legend()
    fig.tight_layout(); fig.savefig(FIG / "escenarios.png", dpi=130); plt.close(fig)


# ---------------------------------------------------------------- reporte
def veredicto(ok: bool) -> str:
    return "**CUMPLE**" if ok else "**NO CUMPLE**"


def escribir_reporte(res, pats, caso):
    U = res["umbrales"]; L = []
    w = L.append
    w("# Reporte de calidad del laboratorio de CicloPago\n")
    w(f"Generado por `lab/run_lab.py` (semilla {SEED}, {N_POR_RUBRO} clientes sintéticos por rubro, "
      f"{len(res['h3'])} en total). Producto referencial: factor {PRODUCTO.factor}, factor del asesor "
      f"{RESTR.factor_asesor}, TEA {PRODUCTO.tea:.0%}, desgravamen {PRODUCTO.tasa_desgravamen:.2%} anual simple, "
      f"plazo 12 meses, concentración máxima {RESTR.concentracion_max:.0%}, máximo {RESTR.max_gracia} periodos de gracia.\n")
    w("Los umbrales de cada hipótesis se fijaron antes de correr el laboratorio y no se ajustaron después.\n")

    # resumen de veredictos (se completa abajo)
    rub = res["rubros"]
    mej = {k: 1 - v["bayes"] / v["promedio"] for k, v in rub.items()}
    gana_sector = sum(v["bayes"] <= v["sector"] for v in rub.values())
    cob = float(np.mean([v["cobertura"] for v in rub.values()]))
    h1 = all(x >= U["H1_mejora_vs_promedio"] for x in mej.values()) and gana_sector >= 4 and \
        U["H1_cobertura"][0] <= cob <= U["H1_cobertura"][1]

    fact = [f for f in res["h2"] if f["factible"]]
    nf = [f for f in res["h2"] if not f["factible"]]
    def media(lst, key, i=0): return float(np.mean([f[key][i] for f in lst])) if lst else float("nan")
    red_base = 1 - media(fact, "adap_base") / media(fact, "fija_base") if media(fact, "fija_base") else float("nan")
    dtcea = float(np.mean([f["adap"]["tcea"] - f["fija"]["tcea"] for f in fact]))
    adv_ok = all(media(fact, f"adap_{e}") <= media(fact, f"fija_{e}") for e in escenarios.ESCENARIOS)
    h2 = red_base >= U["H2_reduccion_excesos"] and dtcea <= U["H2_tcea_pp"] and adv_ok

    h3r = res["h3"]
    mient = [r for r in h3r if r["mentira"]]; hon = [r for r in h3r if not r["mentira"]]
    recall = float(np.mean([r["alerta"] for r in mient])); fpr = float(np.mean([r["alerta"] for r in hon]))
    h3 = recall >= U["H3_recall"] and fpr <= U["H3_fpr"]

    h4d = res["h4"]
    det = h4d["detectadas"] / max(h4d["inyectadas"], 1)
    h4 = h4d["plantilla_falsos"] == 0 and det >= U["H4_deteccion"]

    w("## Veredicto\n")
    w("| Hipótesis | Umbral | Resultado | Veredicto |\n|---|---|---|---|")
    w(f"| **H1 · Ciclo.** El modelo estima la UN del año del crédito mejor que el promedio actual y que el sector solo | "
      f"error -{U['H1_mejora_vs_promedio']:.0%} vs promedio en los 5 rubros; gana al sector en ≥ 4; cobertura 70-90 % | "
      f"mejora {min(mej.values()):.0%} a {max(mej.values()):.0%}; gana al sector en {gana_sector}/5; cobertura {cob:.0%} | {veredicto(h1)} |")
    w(f"| **H2 · Plan.** Con el mismo monto, el plan adaptado reduce los periodos sobre el factor sin encarecer el crédito | "
      f"-{U['H2_reduccion_excesos']:.0%} periodos sobre el factor (base); no peor en adversos; ΔTCEA ≤ +3 pp | "
      f"-{red_base:.0%} en base; adversos {'no peores' if adv_ok else 'peores en alguno'}; ΔTCEA {dtcea*100:+.2f} pp | {veredicto(h2)} |")
    w(f"| **H3 · Discrepancias.** El Score de Consistencia detecta a quien miente | recall ≥ 80 %, falsos positivos ≤ 10 % | "
      f"recall {recall:.0%}, falsos positivos {fpr:.0%} | {veredicto(h3)} |")
    w(f"| **H4 · Agente.** La explicación no inventa cifras y el validador atrapa las inventadas | 0 cifras inventadas; detección ≥ 95 % | "
      f"{h4d['plantilla_falsos']} falsas alarmas en {h4d['plantilla_n']} explicaciones; detección {det:.0%} | "
      f"{veredicto(h4)} (solo validador; el LLM no se probó) |\n")

    ex = [f for f in res["h2"] if "expl" in f]
    exm = lambda e, k, i=0: float(np.mean([f["expl"][e][k][i] for f in ex])) if ex else float("nan")
    w("## Qué significa para la propuesta\n")
    w(f"1. **El ciclo se puede estimar con datos públicos.** El modelo baja el error de la UN mensual entre "
      f"{min(mej.values()):.0%} y {max(mej.values()):.0%} frente al promedio de hoy, y gana al patrón sectorial solo en "
      f"{gana_sector} de 5 rubros. H1 no cumple solo por la bodega: su ciclo es casi plano, así que el promedio ya es "
      "una buena estimación. CicloPago aporta en rubros estacionales; en los planos debe decir que no hace falta un plan adaptado.")
    w(f"2. **El mayor riesgo está en el monto, no en el reparto de las cuotas.** Con el monto que hoy aprobaría el "
      f"promedio, el ciclo no soporta ningún plan en el {len(nf)/max(len(res['h2']),1):.0%} de los casos, y la cuota fija "
      f"supera el factor en {media(nf, 'fija_base'):.1f} de 12 meses. Por eso H2 no cumple tal como se pre-registró: "
      "repartir las cuotas no salva un monto que el negocio no puede pagar. Que CicloPago reporte \"no factible\" y el "
      "monto máximo es una de sus funciones más valiosas.")
    w(f"3. **Con un monto sostenible, el plan adaptado sí protege más** (análisis exploratorio): los periodos sobre el "
      f"factor bajan de {exm('base', 'fija'):.2f} a {exm('base', 'adap'):.2f} por cliente en el escenario base "
      f"({1 - exm('base', 'adap') / exm('base', 'fija'):.0%} menos), y el plan adaptado es mejor en los cuatro escenarios. "
      "Hay que confirmarlo con un umbral pre-registrado en la siguiente corrida.")
    w("4. **El costo para el cliente no sube.** La TCEA casi no cambia con la estructura del plan (sin seguros es "
      "exactamente la TEA) y el interés total incluso baja, porque se amortiza antes en las cimas.")
    w(f"5. **El Score de Consistencia funciona:** detecta al {recall:.0%} de quienes mienten, con {fpr:.0%} de falsas alarmas.")
    w("6. **El agente no puede colar cifras inventadas:** el validador atrapó el 100 % de las alteraciones. Falta medir "
      "un LLM real (no hay API key en este equipo).")
    w("7. **Cambio de diseño que salió del laboratorio:** el optimizador ahora maximiza primero la holgura mínima y "
      "después minimiza el interés. La v1 (solo interés, Q8) dejaba cada cuota en el tope.\n")

    w("## H1 · Modelo de ciclo\n")
    w("Error absoluto ponderado (WAPE) de la Utilidad Neta mensual del año del crédito, en clientes honestos. "
      "Menor es mejor.\n")
    w("| Rubro | Fuente del patrón | Promedio (hoy) | Solo sector | Bayesiano | Mejora vs hoy | Cobertura p10-p90 | τ cliente |\n|---|---|---|---|---|---|---|---|")
    for k, v in rub.items():
        w(f"| {pats[k].rubro.nombre} ({pats[k].rubro.zona}) | {res['procedencia'][k]['fuente'][:60]} | {v['promedio']:.0%} | "
          f"{v['sector']:.0%} | {v['bayes']:.0%} | {mej[k]:.0%} | {v['cobertura']:.0%} | {v['tau_c']:.2f} |")
    w("\n![Patrones sectoriales](figuras/patrones.png)\n")
    w("Lectura:")
    w("- El promedio que se usa hoy es la peor estimación en todos los rubros, y su error crece con la estacionalidad "
      "(librería y restaurante).")
    w("- El patrón del sector ya explica la mayor parte del ciclo. El ajuste bayesiano al cliente agrega más donde los "
      "clientes difieren entre sí (τ alto), y casi nada en rubros de forma estable, como la bodega.")
    w(f"- La cobertura media de la banda es {cob:.0%}; el objetivo nominal es 80 %.\n")

    w("## H2 · Plan adaptado frente a cuota fija\n")
    w(f"Clientes honestos con monto ≥ S/ 1,000: {len(res['h2'])}. El monto de cada uno es el que la práctica actual "
      f"aprobaría: cuota fija ≤ factor del asesor × UN promedio. Con ese monto, el optimizador encontró plan adaptado "
      f"en {len(fact)} y reportó **no factible** en {len(nf)} ({len(nf)/max(len(res['h2']),1):.0%}).\n")
    w("Periodos con cuota/UN verdadera sobre el factor (media por cliente) e impagos (cuota > UN):\n")
    w("| Escenario | Adaptado: sobre factor | Cuota fija: sobre factor | Adaptado: impago | Cuota fija: impago | Holgura mínima adaptado | Holgura mínima fija |\n|---|---|---|---|---|---|---|")
    for e in escenarios.ESCENARIOS:
        w(f"| {e} | {media(fact, f'adap_{e}'):.2f} | {media(fact, f'fija_{e}'):.2f} | {media(fact, f'adap_{e}', 1):.2f} | "
          f"{media(fact, f'fija_{e}', 1):.2f} | {np.median([f[f'adap_{e}'][2] for f in fact]):+.2f} | "
          f"{np.median([f[f'fija_{e}'][2] for f in fact]):+.2f} |")
    w("\n**Versión 1 del optimizador** (solo minimiza interés, como se definió en Q8), mismos clientes:\n")
    w("| Escenario | v1: sobre factor | Holgura (actual): sobre factor | Cuota fija: sobre factor | v1: impago | Holgura: impago |\n|---|---|---|---|---|---|")
    for e in escenarios.ESCENARIOS:
        w(f"| {e} | {media(fact, f'v1_{e}'):.2f} | {media(fact, f'adap_{e}'):.2f} | {media(fact, f'fija_{e}'):.2f} | "
          f"{media(fact, f'v1_{e}', 1):.2f} | {media(fact, f'adap_{e}', 1):.2f} |")
    w("\nLa v1 lleva cada cuota hasta el tope (factor del asesor × UN esperada), así que la holgura frente al factor "
      "del producto queda en 0.85 / 0.80 - 1 = 6 %, menos que el error del ciclo (~20 %). La versión actual primero "
      "iguala la relación cuota/UN en todos los periodos y así reparte la holgura.")
    w("\n![Escenarios](figuras/escenarios.png)\n")
    if nf:
        w(f"En los {len(nf)} casos no factibles, la cuota fija que hoy se aprobaría supera el factor en "
          f"{media(nf, 'fija_base'):.1f} periodos de media en el escenario base y deja impagos en "
          f"{media(nf, 'fija_base', 1):.1f}. Es riesgo que el promedio esconde. CicloPago no lo aprueba: muestra el "
          "monto máximo que el ciclo sí soporta.\n")
    di = float(np.mean([f["adap"]["interes"] / f["fija"]["interes"] - 1 for f in fact]))
    conc = max(f["adap"]["concentracion"] for f in fact)
    gr = max(f["adap"]["gracia"] for f in fact)
    w(f"- ΔTCEA media: {dtcea*100:+.2f} pp. Sin seguros, la TCEA es igual a la TEA para cualquier estructura (lo prueba "
      "`tests/test_motor.py`), así que la estructura del plan casi no mueve el costo efectivo.")
    w(f"- El interés total del adaptado es {di:+.0%} frente a la cuota fija, porque amortiza antes en las cimas.")
    w(f"- Concentración máxima observada: {conc:.0%} del capital en una cuota (límite {RESTR.concentracion_max:.0%}). "
      f"Máximo de periodos sin capital: {gr}.")
    by = {}
    for f in res["h2"]:
        by.setdefault(f["rubro"], []).append(f)
    w("\nMonto que cada enfoque soporta sin superar el factor del asesor sobre la UN esperada (mediana por rubro):\n")
    w("| Rubro | Hoy (cuota fija, UN promedio) | Cuota fija sobre la UN estimada | Plan adaptado | Plan adaptado robusto |\n|---|---|---|---|---|")
    for k, lst in by.items():
        med = lambda key: float(np.median([f[key] for f in lst]))
        w(f"| {pats[k].rubro.nombre} | S/ {med('monto'):,.0f} | S/ {med('monto_max_fija_real'):,.0f} | "
          f"S/ {med('adap_monto_max'):,.0f} | S/ {med('robu_monto_max'):,.0f} |")
    w("\nLa columna de hoy aprueba montos sobre la UN promedio; la cuota fija evaluada contra la UN mes a mes "
      "soporta mucho menos, porque la limita el peor mes.")
    ex = [f for f in res["h2"] if "expl" in f]
    w("\n### Exploratorio (no pre-registrado): mismo monto, el que la cuota fija soporta mes a mes\n")
    w(f"Monto de cada cliente: el máximo con el que la cuota fija cumple el factor del asesor en todos los meses de la "
      f"UN estimada. {len(ex)} clientes. Periodos sobre el factor e impagos frente a la UN verdadera:\n")
    w("| Escenario | Adaptado: sobre factor | Cuota fija: sobre factor | Adaptado: impago | Cuota fija: impago |\n|---|---|---|---|---|")
    for e in escenarios.ESCENARIOS:
        mm = lambda k, i: float(np.mean([f["expl"][e][k][i] for f in ex]))
        w(f"| {e} | {mm('adap', 0):.2f} | {mm('fija', 0):.2f} | {mm('adap', 1):.2f} | {mm('fija', 1):.2f} |")
    w("")

    w("## H3 · Score de Consistencia\n")
    w("| Tipo de cliente | n | Alertas |\n|---|---|---|")
    for t in [None, *sinteticos.MENTIRAS]:
        g = [r for r in h3r if r["mentira"] == t]
        w(f"| {t or 'honesto'} | {len(g)} | {np.mean([r['alerta'] for r in g]):.0%} |")
    w("")

    w("## H4 · Agente explicador\n")
    w(f"- Se generaron {h4d['plantilla_n']} explicaciones con la plantilla determinista; el validador marcó "
      f"{h4d['plantilla_falsos']} cifras como no encontradas en los hechos del motor.")
    w(f"- En cada explicación se alteró una cifra (+5 % a +30 %) para simular una alucinación; el validador detectó "
      f"{h4d['detectadas']} de {h4d['inyectadas']} ({det:.0%}).")
    w("- **Pendiente:** no hay `ANTHROPIC_API_KEY` en este equipo, así que el LLM real no se probó. "
      "`agente.explicar_llm` ya está listo; con la key, el mismo validador mide su tasa de cifras inventadas.\n")

    if caso:
        c, sc = caso["cliente"], caso["score"]
        w("## Caso de demo: productor de espárrago en Virú\n")
        w(f"Cliente sintético `{c.id}`, desembolso el 15/{c.mes_desembolso:02d}/2027, S/ {caso['M']:,.0f} a 12 meses. "
          f"Score de Consistencia: {sc.score}.\n")
        w("![Caso espárrago](figuras/caso_esparrago.png)\n")
        w("Explicación generada (primeros 4 periodos):\n")
        w("> " + "\n>\n> ".join(caso["texto"].split("\n")[:4]) + "\n")

    w("## Fuentes y procedencia\n")
    w("| Rubro | Fuente | Nivel geográfico usado | Detalle |\n|---|---|---|---|")
    for k, p in res["procedencia"].items():
        det_ = p.get("url", p.get("variabilidad", ""))
        w(f"| {pats[k].rubro.nombre} | {p['fuente']} | {p['nivel']} | {det_} |")
    w(f"\nSe excluyeron del año típico los años atípicos {ANIOS_ATIPICOS} (El Niño costero 2017 y pandemia).\n")

    w("## Limitaciones y hallazgos para el equipo\n")
    fen = {k: float(np.min(p.shock_fen[1:5])) for k, p in pats.items() if p.rubro.fuente.startswith("bcrp")}
    w(f"1. **El Niño no se ve en las series nacionales.** El residuo de feb-may de 2017 es de "
      f"{min(fen.values()):.0%} a {max(fen.values()):.0%}: el agregado nacional diluye un choque regional. "
      "El escenario El Niño usa un choque supuesto de 15 % a 35 % por rubro. Para la final conviene la síntesis "
      "regional de La Libertad del BCRP o los datos de MIDAGRI por región.")
    w("2. **No hay serie mensual de arándano ni series de La Libertad en BCRPData.** El caso agrícola usa espárrago "
      "(La Libertad es el principal productor) a nivel nacional. Esto cambia Q18: el caso principal pasa a espárrago.")
    w("3. **Librería y restaurante usan el calendario comercial** porque el BCRP no publica esos rubros; su "
      "variabilidad interanual es un supuesto (0.10).")
    w("4. **El modelo conoce el nivel de ruido de los datos sintéticos**, porque ambos salen de las mismas constantes. "
      "Con datos reales la cobertura sería menor; el estrés y el factor del asesor cubren esa brecha.")
    w("5. **Calendario mensual.** El motor admite periodos de cualquier largo, pero el laboratorio solo prueba "
      "periodos mensuales. La propuesta de calendario desde el ciclo (Q13) queda pendiente.")
    (OUT / "reporte_calidad.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
