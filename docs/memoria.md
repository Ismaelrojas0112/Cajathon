# Memoria del proyecto CicloPago

Registro de decisiones, contexto y pendientes de las sesiones de trabajo con Claude. Se actualiza al cerrar cada sesión: lo nuevo va arriba de cada sección y lo que cambia se marca como reemplazado en vez de borrarse.

Documentos relacionados: [concepto para el formulario](../Concept%20Solution%20NEG-01%20—%20commit&profit.md) · [glosario](../GLOSSARY.md) · [CLAUDE.md](../CLAUDE.md)

## Contexto del reto (fuente: expediente NEG-01 y FAQ, leídos el 2026-11-26)

- **Pregunta del reto:** estimar el ciclo económico de cada negocio (modelo de negocio, sector, zona, factores externos) y proponer desde la admisión un plan de pagos con cuotas y periodos adaptados, sin superar la capacidad de pago en ninguna etapa.
- **Mínimo exigido:** (a) un modelo predictivo del ciclo que combine el patrón sectorial-zonal con los datos del cliente, (b) un motor del plan bajo las reglas del producto y (c) la explicación de por qué cada cuota es alta o baja. Chatbots genéricos, dashboards o formularios no bastan.
- **Reglas de cálculo (FAQ):** TEA única, a TED base 360, por días exactos sobre el saldo de capital. Seguros con interés simple base 360: desgravamen sobre el saldo, multirriesgo o vivienda sobre el valor asegurable. Orden de imputación: seguros, interés, capital, con pagos parciales permitidos. Lo no cubierto queda pendiente en su concepto, no se capitaliza y se paga primero en el periodo siguiente. La TEA no puede superar la tasa máxima del BCRP. No hay límite a la diferencia de interés frente a la cuota fija.
- **Factor:** la relación Cuota/Utilidad Neta no supera el factor del producto en ninguna etapa, evaluada sobre la utilidad esperada y nunca sobre un promedio. El factor es único por producto y menor que 1 (ej. 0.65 en inclusión, 0.85 en Pequeña Empresa). La Utilidad Neta ya descuenta otras deudas y la carga familiar (salvo en PJ 100 % formales). El asesor puede usar un factor menor.
- **Datos:** la Caja no entrega datos, ni anonimizados. Se usan perfiles sintéticos propios. El ciclo no debe salir del historial de pagos.
- **LLM:** se permite un modelo externo vía API, solo para la demo.
- **Alcance:** créditos nuevos (admisión, ampliación, recuperación). El plan se fija antes del desembolso. Las reprogramaciones son opcionales y no suman puntos.
- **Riesgos que hay que mitigar:** estimación optimista del ciclo, concentración de capital, encarecimiento por exceso de periodos de gracia, sobreendeudamiento y dependencia del modelo.

## Fechas y evaluación (fuente: bases públicas)

- **Formulario del Concept Solution:** la fecha límite se movió al **2026-11-27** (según el equipo). Decisión: validar la idea con el laboratorio **antes** de llenarlo.
- **Selección de 12 finalistas:** 2026-11-30.
- **Hackathon presencial:** **3 y 4 de diciembre de 2026**, Hub Digital UPAO, Trujillo.
- **Criterios de la final:**
  - Impacto: 35 %.
  - **Funcionalidad y validación técnica: 35 %**, de los cuales 15 % es pruebas y evidencia de validación.
  - Innovación: 20 %.
  - Presentación: 10 %.
- **Condición mínima:** la funcionalidad crítica tiene que promediar ≥ 3/5.
- **Equipo:**
  - Joseph: modelo, motor y agente.
  - Ismael: interfaz, integración y datos públicos.
  - Alexandra: negocio, reglas, validación y pitch.

## Decisiones tomadas

| Fecha | Decisión |
|---|---|
| 2026-11-27 | **Laboratorio construido** en `lab/` (ver `lab/README.md`) y primer reporte en `lab/reporte/reporte_calidad.md`. El usuario pidió hacerlo con lo ya conversado: Q7, Q10, Q11 (parcial), Q12, Q14, Q15, Q16, Q17 y Q19 se adoptaron con su recomendación. |
| 2026-11-27 | **Q8 reemplazada:** el optimizador ya no solo minimiza el interés. Primero maximiza la holgura mínima (iguala la relación cuota/UN) y después minimiza el costo. La v1 llevaba cada cuota al tope y dejaba 6 % de holgura frente a un error del ciclo de ~20 %. |
| 2026-11-27 | **Q9 adoptada:** sin plan factible se reporta "no factible" con diagnóstico y monto máximo; nunca se degrada a cuota fija. |
| 2026-11-27 | **Q18 reemplazada:** BCRPData no tiene serie mensual de arándano ni series de La Libertad. El caso agrícola principal pasa a **espárrago en Virú** (serie nacional PN01792AM). Rubros: espárrago, transporte de carga agrícola (PBI agrícola), bodega (PBI comercio), librería y restaurante en Huanchaco (calendario comercial, supuesto). |
| 2026-11-27 | Optimizador con `scipy.optimize.milp` (HiGHS) en lugar de PuLP: PuLP 4 cambió su API. |
| 2026-11-27 | Se leyó la plataforma de equipos (reto, 10 FAQ, comunicados, formulario) y se volcó en `inforeto.md`. Cierre real del Concept Solution: **viernes 27 nov, 9:00 a. m.**; el formulario estaba en borrador con 1/11 campos. Playwright se instaló en el Python 3.13 local (antes no estaba). |
| 2026-11-26 | Harness de Claude Code montado: 19 skills en `.claude/skills/`, hook que bloquea comandos git destructivos, tracker de issues en markdown local (`.scratch/`), domain docs single-context. |
| 2026-11-26 | El factor se verifica **por periodo** (más estricto que "por etapa", así que cumple la FAQ). La **etapa** (cima, valle, transición) es solo una etiqueta para explicar. |
| 2026-11-26 | Calendario de pagos: el asesor lo define (respuesta inicial a Q5). *Pendiente de revisión en Q13: que el sistema lo proponga desde el ciclo.* |
| 2026-11-26 | El laboratorio evalúa **motor y agente**. |
| 2026-11-26 | Documento general del proyecto en `docs/proyecto.md`, a escribir al cerrar el grill. |
| 2026-11-26 | **Laboratorio:** scripts de Python **locales**, en pipeline, con **datos públicos reales** (APIs, curl o scraping con Playwright). **Ningún integrante ingresa datos**: los clientes son sintéticos. El cruce de lo que declara el cliente con los indicadores del sector (**discrepancias**) es un objetivo central. Termina en un **reporte de calidad** que valida las hipótesis. |
| 2026-11-26 | Se usa Playwright para Python en lugar del agent-browser de Vercel, porque Node no está instalado. |

## Hechos verificados sobre fuentes de datos (2026-11-27)

| Fuente | Estado desde script | Nota |
|---|---|---|
| BCRP, API BCRPData | **Funciona** (JSON, sin key) | Ej.: `https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN01770AM/json/2023-1/2023-6`. Producción agropecuaria mensual **nacional** por producto (PN01777AM+). Hay series de La Libertad para exportaciones por grupo de productos; **no se confirmó** una serie agropecuaria mensual de La Libertad. |
| BCRP, síntesis regional La Libertad | PDF mensual descargable | Ej.: `bcrp.gob.pe/docs/Sucursales/Trujillo/2026/sintesis-la-libertad-01-2026.pdf`. Requiere extraer datos del PDF. |
| datosabiertos.gob.pe (CKAN) | **Bloqueado** por WAF a curl | Necesita Playwright. |
| INEI | Timeout con curl | Probar con Playwright. |
| MIDAGRI SIEA | Responde (redirección 301) | Por explorar: producción y calendario de cosechas por región. |
| SENAMHI | Responde 200 | Por explorar: descarga de datos por estación. |
| SBS (tasas por tipo de crédito) | Timeout con curl | Probar con Playwright. |
| Caja Trujillo (web) | Error 500 a curl | No se encontró su PDF de "fórmulas y ejemplos". Sí existen los de **CMAC Tacna** y **Efectiva** (misma metodología regulada por la SBS), útiles como verdad independiente del motor. |

Entorno local (actualizado el 2026-11-27): Python 3.13 con pandas, numpy, scipy, statsmodels, matplotlib, pytest y Playwright. **No hay `ANTHROPIC_API_KEY`** ni CLI `claude` en el PATH.

## Resultados del laboratorio (2026-11-27, semilla 2026, 250 clientes sintéticos)

| Hipótesis | Resultado | Veredicto |
|---|---|---|
| H1 · Ciclo | El error de la UN baja entre 6 % y 68 % frente al promedio actual; gana al sector solo en 5/5 rubros; cobertura de la banda 85 %. | No cumple, solo por la bodega (ciclo plano). |
| H2 · Plan | Con el monto que hoy se aprobaría, el 59 % no tiene plan factible y los periodos sobre el factor bajan solo 24 %. | No cumple. |
| H3 · Discrepancias | Recall 87 %, falsos positivos 7 %. | Cumple. |
| H4 · Agente | 0 falsas alarmas en 72 explicaciones; detecta el 100 % de las cifras alteradas. | Cumple (solo el validador; el LLM real no se probó). |

Hallazgos:
- El mayor riesgo es el **monto** aprobado con la UN promedio, no el reparto de las cuotas. La cuota fija con ese monto supera el factor en 7.4 de 12 meses en los casos no factibles.
- Exploratorio: con un monto que la cuota fija soporta mes a mes, el plan adaptado reduce 58 % los periodos sobre el factor y 66 % los impagos, y es mejor en los 4 escenarios. Pendiente: pre-registrarlo.
- La TCEA no depende de la estructura del plan (sin seguros es exactamente la TEA).
- Las series nacionales no muestran El Niño 2017. El escenario usa un choque supuesto; para la final hacen falta datos regionales (síntesis BCRP La Libertad, MIDAGRI).

Siguiente paso sugerido: pre-registrar H2 con un monto sostenible, conseguir una API key para medir el LLM real y probar periodos no mensuales (Q13).

## Preguntas abiertas del grill (ronda 1, enviada el 2026-11-26)

Recomendación entre paréntesis. *Actualización del 2026-11-27: el laboratorio adoptó estas recomendaciones, salvo Q8 y Q18 (reemplazadas, ver decisiones) y Q13 (pendiente).*

- **Q7:** hipótesis H1 (ciclo), H2 (plan), H3 (discrepancias) y H4 (agente), con umbrales fijados antes de correr. (TCEA ≤ +3 pp; recall de discrepancias ≥ 0.8 con falsos positivos ≤ 10 %; 0 cifras inventadas.)
- **Q8:** el optimizador minimiza el interés total, con el factor del asesor como restricción dura por periodo, más los límites de concentración y de gracia. (Sí.)
- **Q9:** sin plan factible, se reporta "no factible" con diagnóstico, sin degradar a cuota fija. (Sí; cambia el riesgo 3 del formulario.)
- **Q10:** modelo de ciclo bayesiano jerárquico conjugado (partial pooling), sin PyMC. (Sí.)
- **Q11:** la verdad del motor son las fórmulas y ejemplos publicados más invariantes. (Usar los PDF de CMAC Tacna o Efectiva, porque no apareció el de Caja Trujillo.)
- **Q12:** LLM del banco del agente. (API key de Anthropic; mientras no haya, `claude -p`.)
- **Q13:** el sistema propone el calendario desde el ciclo, el asesor edita y el optimizador decide los montos. (Sí.)
- **Q14:** clientes sintéticos = patrón real del sector × desviación propia + ruido, con el ciclo verdadero guardado. (Sí, unos 50 por rubro, con semilla fija.)
- **Q15:** detector de discrepancias por forma, nivel y tendencia, y márgenes, con mentiras sembradas. (Sí.)
- **Q16:** fetch una vez con caché y procedencia, y el pipeline corre offline. (Sí.)
- **Q17:** bajada de nivel geográfico y temporal en cascada, con el nivel usado declarado en el reporte. (Sí.)
- **Q18:** rubros: arándano (Virú/Chao, caso principal), bodega Trujillo, librería Trujillo, restaurante en Huanchaco, transporte de carga agrícola. (Sí.)
- **Q19:** reporte en markdown con gráficos y veredicto por hipótesis. (Sí.)

## Cambios que probablemente habrá que hacer en el formulario

- **Modelo de ciclo:** quitar "Prophet o LightGBM" y describir el bayesiano jerárquico conjugado (depende de Q10).
- **Riesgo 3:** cambiar "degradar hacia cuota fija" por "reportar no factible con monto máximo o plazo mínimo" (depende de Q9).
- **Caso de demo:** concretar la "productora" como productora de arándano en Virú (depende de Q18).
- **Score de Consistencia:** pasa a ser central como detector de discrepancias con indicadores del sector (depende de Q15).
