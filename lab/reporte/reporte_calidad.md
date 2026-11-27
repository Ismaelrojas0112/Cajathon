# Reporte de calidad del laboratorio de CicloPago

Generado por `lab/run_lab.py` (semilla 2026, 50 clientes sintéticos por rubro, 250 en total). Producto referencial: factor 0.85, factor del asesor 0.8, TEA 35%, desgravamen 0.96% anual simple, plazo 12 meses, concentración máxima 30%, máximo 3 periodos de gracia.

Los umbrales de cada hipótesis se fijaron antes de correr el laboratorio y no se ajustaron después.

## Veredicto

| Hipótesis | Umbral | Resultado | Veredicto |
|---|---|---|---|
| **H1 · Ciclo.** El modelo estima la UN del año del crédito mejor que el promedio actual y que el sector solo | error -30% vs promedio en los 5 rubros; gana al sector en ≥ 4; cobertura 70-90 % | mejora 6% a 68%; gana al sector en 5/5; cobertura 85% | **NO CUMPLE** |
| **H2 · Plan.** Con el mismo monto, el plan adaptado reduce los periodos sobre el factor sin encarecer el crédito | -50% periodos sobre el factor (base); no peor en adversos; ΔTCEA ≤ +3 pp | -24% en base; adversos peores en alguno; ΔTCEA +0.00 pp | **NO CUMPLE** |
| **H3 · Discrepancias.** El Score de Consistencia detecta a quien miente | recall ≥ 80 %, falsos positivos ≤ 10 % | recall 87%, falsos positivos 7% | **CUMPLE** |
| **H4 · Agente.** La explicación no inventa cifras y el validador atrapa las inventadas | 0 cifras inventadas; detección ≥ 95 % | 0 falsas alarmas en 72 explicaciones; detección 100% | **CUMPLE** (solo validador; el LLM no se probó) |

## Qué significa para la propuesta

1. **El ciclo se puede estimar con datos públicos.** El modelo baja el error de la UN mensual entre 6% y 68% frente al promedio de hoy, y gana al patrón sectorial solo en 5 de 5 rubros. H1 no cumple solo por la bodega: su ciclo es casi plano, así que el promedio ya es una buena estimación. CicloPago aporta en rubros estacionales; en los planos debe decir que no hace falta un plan adaptado.
2. **El mayor riesgo está en el monto, no en el reparto de las cuotas.** Con el monto que hoy aprobaría el promedio, el ciclo no soporta ningún plan en el 59% de los casos, y la cuota fija supera el factor en 7.4 de 12 meses. Por eso H2 no cumple tal como se pre-registró: repartir las cuotas no salva un monto que el negocio no puede pagar. Que CicloPago reporte "no factible" y el monto máximo es una de sus funciones más valiosas.
3. **Con un monto sostenible, el plan adaptado sí protege más** (análisis exploratorio): los periodos sobre el factor bajan de 1.06 a 0.45 por cliente en el escenario base (58% menos), y el plan adaptado es mejor en los cuatro escenarios. Hay que confirmarlo con un umbral pre-registrado en la siguiente corrida.
4. **El costo para el cliente no sube.** La TCEA casi no cambia con la estructura del plan (sin seguros es exactamente la TEA) y el interés total incluso baja, porque se amortiza antes en las cimas.
5. **El Score de Consistencia funciona:** detecta al 87% de quienes mienten, con 7% de falsas alarmas.
6. **El agente no puede colar cifras inventadas:** el validador atrapó el 100 % de las alteraciones. Falta medir un LLM real (no hay API key en este equipo).
7. **Cambio de diseño que salió del laboratorio:** el optimizador ahora maximiza primero la holgura mínima y después minimiza el interés. La v1 (solo interés, Q8) dejaba cada cuota en el tope.

## H1 · Modelo de ciclo

Error absoluto ponderado (WAPE) de la Utilidad Neta mensual del año del crédito, en clientes honestos. Menor es mejor.

| Rubro | Fuente del patrón | Promedio (hoy) | Solo sector | Bayesiano | Mejora vs hoy | Cobertura p10-p90 | τ cliente |
|---|---|---|---|---|---|---|---|
| Productor de espárrago (Virú, La Libertad) | Producción agropecuaria (miles de toneladas) - Agrícola - Es | 33% | 24% | 22% | 33% | 84% | 0.18 |
| Transporte de carga agrícola (Chao-Virú, La Libertad) | Producto bruto interno y demanda interna (índice 2007 = 100) | 54% | 25% | 22% | 59% | 84% | 0.20 |
| Bodega (Trujillo) | Producto bruto interno y demanda interna (índice 2007 = 100) | 20% | 20% | 19% | 6% | 88% | 0.15 |
| Librería y útiles (Trujillo) | Calendario comercial (supuesto) | 92% | 37% | 29% | 68% | 84% | 0.27 |
| Restaurante de playa (Huanchaco, Trujillo) | Calendario comercial (supuesto) | 56% | 33% | 26% | 54% | 85% | 0.24 |

![Patrones sectoriales](figuras/patrones.png)

Lectura:
- El promedio que se usa hoy es la peor estimación en todos los rubros, y su error crece con la estacionalidad (librería y restaurante).
- El patrón del sector ya explica la mayor parte del ciclo. El ajuste bayesiano al cliente agrega más donde los clientes difieren entre sí (τ alto), y casi nada en rubros de forma estable, como la bodega.
- La cobertura media de la banda es 85%; el objetivo nominal es 80 %.

## H2 · Plan adaptado frente a cuota fija

Clientes honestos con monto ≥ S/ 1,000: 174. El monto de cada uno es el que la práctica actual aprobaría: cuota fija ≤ factor del asesor × UN promedio. Con ese monto, el optimizador encontró plan adaptado en 72 y reportó **no factible** en 102 (59%).

Periodos con cuota/UN verdadera sobre el factor (media por cliente) e impagos (cuota > UN):

| Escenario | Adaptado: sobre factor | Cuota fija: sobre factor | Adaptado: impago | Cuota fija: impago | Holgura mínima adaptado | Holgura mínima fija |
|---|---|---|---|---|---|---|
| base | 4.65 | 6.14 | 2.22 | 4.46 | -0.32 | -0.78 |
| caida_20 | 10.61 | 9.49 | 8.88 | 8.29 | -1.13 | -2.22 |
| campania_retrasada | 4.85 | 6.14 | 3.11 | 4.46 | -0.65 | -0.78 |
| el_nino | 6.79 | 7.46 | 4.79 | 6.15 | -1.15 | -1.93 |

**Versión 1 del optimizador** (solo minimiza interés, como se definió en Q8), mismos clientes:

| Escenario | v1: sobre factor | Holgura (actual): sobre factor | Cuota fija: sobre factor | v1: impago | Holgura: impago |
|---|---|---|---|---|---|
| base | 4.81 | 4.65 | 6.14 | 2.38 | 2.22 |
| caida_20 | 10.26 | 10.61 | 9.49 | 8.62 | 8.88 |
| campania_retrasada | 4.97 | 4.85 | 6.14 | 3.22 | 3.11 |
| el_nino | 6.88 | 6.79 | 7.46 | 4.88 | 4.79 |

La v1 lleva cada cuota hasta el tope (factor del asesor × UN esperada), así que la holgura frente al factor del producto queda en 0.85 / 0.80 - 1 = 6 %, menos que el error del ciclo (~20 %). La versión actual primero iguala la relación cuota/UN en todos los periodos y así reparte la holgura.

![Escenarios](figuras/escenarios.png)

En los 102 casos no factibles, la cuota fija que hoy se aprobaría supera el factor en 7.4 periodos de media en el escenario base y deja impagos en 6.0. Es riesgo que el promedio esconde. CicloPago no lo aprueba: muestra el monto máximo que el ciclo sí soporta.

- ΔTCEA media: +0.00 pp. Sin seguros, la TCEA es igual a la TEA para cualquier estructura (lo prueba `tests/test_motor.py`), así que la estructura del plan casi no mueve el costo efectivo.
- El interés total del adaptado es -3% frente a la cuota fija, porque amortiza antes en las cimas.
- Concentración máxima observada: 30% del capital en una cuota (límite 30%). Máximo de periodos sin capital: 0.

Monto que cada enfoque soporta sin superar el factor del asesor sobre la UN esperada (mediana por rubro):

| Rubro | Hoy (cuota fija, UN promedio) | Cuota fija sobre la UN estimada | Plan adaptado | Plan adaptado robusto |
|---|---|---|---|---|
| Productor de espárrago | S/ 44,300 | S/ 29,369 | S/ 44,290 | S/ 34,438 |
| Transporte de carga agrícola | S/ 33,750 | S/ 14,414 | S/ 32,259 | S/ 26,747 |
| Bodega | S/ 30,200 | S/ 22,254 | S/ 30,260 | S/ 24,641 |
| Librería y útiles | S/ 20,400 | S/ 296 | S/ 4,560 | S/ 0 |
| Restaurante de playa | S/ 36,250 | S/ 10,911 | S/ 36,413 | S/ 25,532 |

La columna de hoy aprueba montos sobre la UN promedio; la cuota fija evaluada contra la UN mes a mes soporta mucho menos, porque la limita el peor mes.

### Exploratorio (no pre-registrado): mismo monto, el que la cuota fija soporta mes a mes

Monto de cada cliente: el máximo con el que la cuota fija cumple el factor del asesor en todos los meses de la UN estimada. 148 clientes. Periodos sobre el factor e impagos frente a la UN verdadera:

| Escenario | Adaptado: sobre factor | Cuota fija: sobre factor | Adaptado: impago | Cuota fija: impago |
|---|---|---|---|---|
| base | 0.45 | 1.06 | 0.16 | 0.47 |
| caida_20 | 3.97 | 5.60 | 2.51 | 4.00 |
| campania_retrasada | 0.78 | 1.06 | 0.39 | 0.47 |
| el_nino | 2.07 | 2.81 | 1.24 | 1.96 |

## H3 · Score de Consistencia

| Tipo de cliente | n | Alertas |
|---|---|---|
| honesto | 174 | 7% |
| valle | 27 | 74% |
| inflado | 26 | 92% |
| margen | 23 | 96% |

## H4 · Agente explicador

- Se generaron 72 explicaciones con la plantilla determinista; el validador marcó 0 cifras como no encontradas en los hechos del motor.
- En cada explicación se alteró una cifra (+5 % a +30 %) para simular una alucinación; el validador detectó 72 de 72 (100%).
- **Pendiente:** no hay `ANTHROPIC_API_KEY` en este equipo, así que el LLM real no se probó. `agente.explicar_llm` ya está listo; con la key, el mismo validador mide su tasa de cifras inventadas.

## Caso de demo: productor de espárrago en Virú

Cliente sintético `esparrago_viru-001`, desembolso el 15/04/2027, S/ 43,100 a 12 meses. Score de Consistencia: 100.

![Caso espárrago](figuras/caso_esparrago.png)

Explicación generada (primeros 4 periodos):

> Periodo 1 (2027-05-15): cuota de S/ 3,717.62. La utilidad neta esperada es S/ 4,648.96 y la etapa es transición. Amortiza S/ 2,591.67 de capital, lo que la capacidad de esta etapa permite. La relación cuota/utilidad es 0.80, por debajo del factor 0.85.
>
> Periodo 2 (2027-06-15): cuota de S/ 2,855.57. La utilidad neta esperada es S/ 3,570.95 y la etapa es valle. Amortiza S/ 1,761.61 de capital, lo que la capacidad de esta etapa permite. La relación cuota/utilidad es 0.80, por debajo del factor 0.85.
>
> Periodo 3 (2027-07-15): cuota de S/ 3,044.68. La utilidad neta esperada es S/ 3,807.44 y la etapa es valle. Amortiza S/ 2,032.46 de capital, lo que la capacidad de esta etapa permite. La relación cuota/utilidad es 0.80, por debajo del factor 0.85.
>
> Periodo 4 (2027-08-15): cuota de S/ 2,968.64. La utilidad neta esperada es S/ 3,712.34 y la etapa es valle. Amortiza S/ 1,977.14 de capital, lo que la capacidad de esta etapa permite. La relación cuota/utilidad es 0.80, por debajo del factor 0.85.

## Fuentes y procedencia

| Rubro | Fuente | Nivel geográfico usado | Detalle |
|---|---|---|---|
| Productor de espárrago | Producción agropecuaria (miles de toneladas) - Agrícola - Espárrago | nacional (La Libertad concentra la producción; no hay serie mensual regional en BCRPData) | https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN01792AM/json/2010-1/2025-12 |
| Transporte de carga agrícola | Producto bruto interno y demanda interna (índice 2007 = 100) - Agropecuario - Agrícola | nacional (índice agrícola) | https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN01756AM/json/2010-1/2025-12 |
| Bodega | Producto bruto interno y demanda interna (índice 2007 = 100) - Comercio | nacional (PBI comercio) | https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN01767AM/json/2010-1/2025-12 |
| Librería y útiles | Calendario comercial (supuesto) | calendario comercial (campaña escolar) | sd interanual supuesta 0.10 |
| Restaurante de playa | Calendario comercial (supuesto) | calendario comercial (verano, Semana Santa, Fiestas Patrias, Festival de la Primavera) | sd interanual supuesta 0.10 |

Se excluyeron del año típico los años atípicos [2017, 2020, 2021] (El Niño costero 2017 y pandemia).

## Limitaciones y hallazgos para el equipo

1. **El Niño no se ve en las series nacionales.** El residuo de feb-may de 2017 es de -8% a -1%: el agregado nacional diluye un choque regional. El escenario El Niño usa un choque supuesto de 15 % a 35 % por rubro. Para la final conviene la síntesis regional de La Libertad del BCRP o los datos de MIDAGRI por región.
2. **No hay serie mensual de arándano ni series de La Libertad en BCRPData.** El caso agrícola usa espárrago (La Libertad es el principal productor) a nivel nacional. Esto cambia Q18: el caso principal pasa a espárrago.
3. **Librería y restaurante usan el calendario comercial** porque el BCRP no publica esos rubros; su variabilidad interanual es un supuesto (0.10).
4. **El modelo conoce el nivel de ruido de los datos sintéticos**, porque ambos salen de las mismas constantes. Con datos reales la cobertura sería menor; el estrés y el factor del asesor cubren esa brecha.
5. **Calendario mensual.** El motor admite periodos de cualquier largo, pero el laboratorio solo prueba periodos mensuales. La propuesta de calendario desde el ciclo (Q13) queda pendiente.