# Laboratorio de CicloPago

Pipeline local en Python que pone a prueba las cuatro piezas de CicloPago con datos públicos reales y clientes sintéticos, y termina en un reporte de calidad con un veredicto por hipótesis.

**Resultado actual:** [reporte/reporte_calidad.md](reporte/reporte_calidad.md)

## Cómo correrlo

```bash
cd lab
pip install -r requirements.txt
python -m pytest          # 15 pruebas: motor contra cálculos manuales e invariantes, optimizador
python run_lab.py         # ~15 s; offline si data/cache tiene las series
```

`run_lab.py` escribe `reporte/reporte_calidad.md`, `reporte/resultados.json` y las figuras de `reporte/figuras/`.

## Piezas

| Módulo | Qué hace |
|---|---|
| `fuentes.py` | Descarga series de la API BCRPData una sola vez, con caché y procedencia en `data/cache/`. |
| `patrones.py` | Patrón sectorial-zonal: STL sobre el logaritmo de la serie → índice estacional mensual y variabilidad interanual. Sin serie del rubro, usa el calendario comercial como supuesto declarado. |
| `sinteticos.py` | Clientes sintéticos: patrón real × desviación propia + ruido, con el ciclo verdadero guardado y mentiras sembradas (valle exagerado, ventas infladas, margen inflado). |
| `ciclo.py` | Modelo bayesiano jerárquico conjugado: sector → desviación del cliente (τ por Bayes empírico) → declaraciones y evidencia. Pronostica la UN con bandas. |
| `motor.py` | Motor financiero determinista: TEA → TED base 360 por días exactos, seguros con interés simple, orden de imputación, pendientes sin capitalizar, cuota fija y TCEA. |
| `optimizador.py` | Plan adaptado con MILP (scipy/HiGHS): factor por periodo, concentración de capital y periodos de gracia. Maximiza la holgura mínima y luego minimiza el costo. Si no hay plan, responde "no factible" con diagnóstico. |
| `escenarios.py` | Base, caída de ventas de 20 %, campaña retrasada un mes y El Niño (choque supuesto por rubro). |
| `discrepancias.py` | Score de Consistencia: forma frente al sector, nivel frente a la evidencia y margen frente al rubro, con preguntas de verificación. |
| `agente.py` | Explicación de cada cuota a partir de los hechos del motor y validador que bloquea cifras que no salen del motor. Usa Claude si hay `ANTHROPIC_API_KEY`. |

## Reglas del laboratorio

- Solo datos públicos y clientes sintéticos; ningún dato real de clientes.
- Los umbrales de las hipótesis están en `run_lab.py` (`UMBRALES`), se fijaron antes de correr y no se ajustan después. Lo que no se pre-registró se marca como exploratorio.
- Semilla fija (2026) para reproducir el reporte.
