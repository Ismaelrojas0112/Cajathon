# Concept Solution NEG-01 — commit&profit

Nov 25, 2026 · @ismael

## Cómo usar este documento

No se sube un archivo: el Concept Solution se llena en el formulario de 6 pasos de la plataforma (pestaña Concepto de solución), con 11 campos obligatorios. Cierra el **jueves 26 de noviembre a las 11:59 p. m.** (hora de Perú).

Cada sección de abajo es un paso del formulario, con el texto listo para copiar en su campo. Todos los textos están dentro del límite de caracteres indicado entre paréntesis. Si editan, vuelvan a revisar el contador de la plataforma.

Se evalúa así: alineación al desafío 25 %, impacto potencial 30 %, viabilidad técnica 25 % y factibilidad de construcción 20 %.

## Paso 1 — Identificación de la propuesta

**Desafío seleccionado:** pestaña Negocios → **NEG-01 · Plan de pagos adaptado al ciclo económico del negocio**.

**Nombre de la solución** (máx. 80; 49 usados):

CicloPago: plan de pagos al ritmo de cada negocio

## Paso 2 — Concepto de solución

### ¿En qué consiste su solución y cómo aborda la problemática del desafío? (máx. 2000; 1876 caracteres)

CicloPago es una herramienta web para el Asesor de Negocios de Caja Trujillo que, desde la admisión del crédito, estima el ciclo económico y la estacionalidad del negocio del cliente y construye un plan de pagos en el que cada cuota tiene su propio monto y periodo, sin superar la capacidad de pago en ninguna etapa.

Hoy la evaluación usa un ingreso estándar único (promedio de meses altos y bajos) y el core solo genera cuotas fijas. Un agricultor, una librería o un restaurante de playa pagan lo mismo en su mes de cosecha o campaña que en su peor mes, y eso genera problemas de liquidez en negocios que sí son viables.

La solución responde a tres necesidades identificadas en la inmersión:

1. El asesor no tiene cómo cruzar información pública del sector y la zona con la realidad de su cliente. CicloPago construye un patrón estacional por rubro y zona con fuentes oficiales (INEI, BCRP, MIDAGRI, SENAMHI, SUNAT, calendario comercial) y lo ajusta con la información del negocio.
2. El comité necesita entender y confiar en el plan. Cada cuota viene explicada (por qué es alta o baja) y se muestra la relación Cuota/Utilidad Neta por etapa frente al factor del producto.
3. La Caja necesita proteger su cartera. El plan se somete a escenarios adversos (caída de ventas, campaña retrasada, El Niño) y se compara con la cuota fija.

Además, incorpora un Score de Consistencia que cruza lo declarado por el cliente con el patrón de su sector, sus compras y la evidencia de transacciones (comprobantes electrónicos, billeteras digitales). Así se reduce el riesgo de que un cliente exagere sus meses bajos para obtener cuotas menores.

Usuarios: Asesor de Negocios (propone), Asesor de Riesgos (valida) y comité o niveles de aprobación (revisan y aprueban). Alcance: créditos nuevos (admisión, ampliación y recuperación de cliente), formales e informales, con o sin historial.

### ¿Cómo funcionaría su solución? (máx. 2000; 1965 caracteres)

1. Entrada. El asesor registra rubro, zona (distrito/provincia), modelo de negocio, ventas, costos, gastos y carga familiar. Opcionalmente adjunta evidencias (comprobantes, movimientos de Yape/Plin, compras a proveedores), sea desde web o celular en campo.
2. Patrón sectorial-zonal. El sistema toma el índice estacional mensual del rubro y la zona, construido previamente con series públicas: producción sectorial y regional (INEI, BCRP), calendarios de siembra y cosecha y precios (MIDAGRI), clima histórico y alertas (SENAMHI/ENFEN) y fechas comerciales (campaña escolar, Día de la Madre, Fiestas Patrias, Navidad, fiestas locales).
3. Ajuste al cliente. Un modelo de pronóstico combina ese patrón (prior) con los datos del cliente y estima utilidad neta esperada por periodo durante la vida del crédito, con bandas de incertidumbre. El Score de Consistencia marca desviaciones injustificadas frente al sector y genera preguntas de verificación para la visita.
4. Motor de plan de pagos. Un optimizador con restricciones arma el cronograma: TEA única convertida a TED base 360 por días exactos; seguros con interés simple; orden de pago seguros, interés y capital; pendientes que pasan al periodo siguiente; Cuota/Utilidad Neta menor o igual al factor del producto en cada etapa (y un factor de holgura que el asesor puede bajar); límites a la concentración de capital y a periodos de gracia o solo interés. En cimas amortiza el máximo capital; en valles cubre primero seguros e intereses.
5. Estrés y comparación. Simula escenarios base y adversos y compara el plan adaptado con uno de cuota fija: meses en que se supera el factor, holgura mínima, interés total y TCEA.
6. Explicación y salida. Un agente LLM redacta, sobre los cálculos del motor (sin inventar cifras), por qué cada cuota es alta o baja y qué supuestos se usaron. El asesor ajusta y exporta una ficha para el Asesor de Riesgos y el comité, con gráficos del ciclo, las cuotas y los riesgos.

### ¿Qué diferencia su solución de otras alternativas existentes? (máx. 1000; 751 caracteres)

Hoy existen cronogramas de cuota fija o estacionales con cuotas homogéneas, y la estacionalidad depende del criterio del asesor. CicloPago se diferencia en cuatro puntos:

- Estima el ciclo con datos oficiales del sector y la zona y lo ajusta a cada cliente, porque dos negocios del mismo rubro pueden tener ciclos distintos.
- Cada cuota tiene monto y periodo propios, calculados por un optimizador que cumple las reglas del producto en todas las etapas, no solo en promedio.
- Es explicable: cada cuota tiene su justificación y el asesor mantiene el control.
- Se defiende del engaño: el Score de Consistencia contrasta lo declarado con el sector, las compras y las transacciones, y el plan se prueba en escenarios adversos antes de llegar al comité.

Material visual (opcional): pueden adjuntar el diagrama de flujo de los 6 pasos y un boceto de la pantalla del plan de pagos.

## Paso 3 — Impacto esperado

### ¿Qué impacto generaría su solución y cómo contribuiría al resultado esperado del desafío? (máx. 2000; 1710 caracteres)

Para el cliente: cuotas alineadas con sus ingresos reales, menos estrés de liquidez en meses bajos y menos necesidad de reprogramar o endeudarse con terceros (prestamistas informales) para pagar. Mejora su experiencia y su permanencia.

Para Caja Trujillo:

- Menor riesgo de incumplimiento en negocios estacionales: si la cuota nunca supera la capacidad de pago esperada de la etapa, se reducen los atrasos por desfase entre cuota e ingreso.
- Mayor colocación responsable: con cuotas fijas, la capacidad del mes más bajo limita el monto; con un plan adaptado, se puede atender la necesidad real del negocio sin superar el factor del producto.
- Diferenciación comercial frente a otras entidades, con una propuesta difícil de copiar en sectores como agro, comercio de campaña y turismo.
- Decisiones más rápidas y sustentadas: el comité recibe el ciclo, las cuotas, la relación Cuota/Utilidad Neta por etapa y el estrés en una sola ficha.

Cómo lo mediremos en el prototipo (no se mide mora real, según la FAQ): con 5 rubros demo y escenarios sintéticos (base, caída de ventas del 20 %, campaña retrasada un mes y evento tipo El Niño), compararemos plan adaptado frente a cuota fija en:

1. Número de periodos en que la cuota supera el factor del producto.
2. Holgura mínima de capacidad de pago.
3. Interés total y TCEA (costo adicional para el cliente).
4. Monto financiable bajo el mismo factor.

Hipótesis a validar: en rubros con estacionalidad marcada, el plan adaptado elimina los periodos que superan el factor en el escenario base y los reduce en los adversos, con un costo financiero adicional moderado y transparente. Los valores exactos se reportarán en la demostración con los supuestos explícitos.

## Paso 4 — Enfoque tecnológico

### ¿Cuál será el enfoque tecnológico de su solución? (máx. 2000; 1817 caracteres)

Arquitectura web de tres capas, que funciona sin conexión a los sistemas de la Caja:

1. Datos y patrones (Python, pandas, statsmodels): ETL de series públicas del INEI, BCRP (BCRPData), MIDAGRI, SENAMHI y SUNAT y del calendario comercial. Con descomposición estacional (STL) se generan índices mensuales por rubro y zona en PostgreSQL/Supabase. Generador propio de perfiles sintéticos de clientes por rubro y zona.
2. Motor de cálculo (Python, FastAPI):

- Modelo de ciclo: pronóstico bayesiano jerárquico (prior sectorial-zonal ajustado con datos del cliente) con bandas de incertidumbre; alternativa: Prophet o LightGBM según los datos disponibles.
- Optimizador del plan: programación lineal entera mixta con OR-Tools o PuLP (licencias Apache 2.0 y MIT). Variables: capital, interés y seguros por periodo. Restricciones: factor Cuota/Utilidad Neta por etapa, orden de imputación, gracia y concentración de capital. Objetivo: minimizar el costo para el cliente manteniendo holgura.
- Simulador de escenarios adversos y Score de Consistencia (reglas más detección de anomalías frente al sector).

3. Experiencia y explicación: frontend React con gráficos (Recharts) responsive para uso en campo. Agente LLM vía API (Claude o GPT, solo para la demo, como permite la FAQ) con tool calling sobre el motor: explica cada cuota, redacta la ficha del comité y responde preguntas del asesor. No genera cifras: solo interpreta resultados calculados.

Por qué es adecuado: los cálculos financieros son deterministas y auditables (motor más optimizador), la incertidumbre se trata de forma explícita (modelo probabilístico) y la IA generativa se usa donde aporta valor (explicación), no para decidir. Todas las librerías son de código abierto; las APIs de LLM se usan bajo sus términos comerciales y solo con datos sintéticos.

### ¿Cuál será el punto de partida para construir su solución?

Marcar **Desarrollo desde cero**. Usarán solo librerías y servicios de mercado (Python, OR-Tools, React, Supabase, API de LLM); según el formulario, eso no cuenta como desarrollo preexistente.

### ¿Identifican alguna limitación o riesgo técnico relevante? (opcional; máx. 800; 724 caracteres)

1. Disponibilidad y granularidad de datos públicos: algunas series son regionales, trimestrales o en PDF/Excel. Mitigación: preconstruir índices para 5 rubros demo antes del evento y usar la región como respaldo cuando no hay distrito.
2. Incertidumbre del ciclo: con datos sintéticos el modelo puede parecer más preciso de lo que es. Mitigación: bandas de incertidumbre, estrés obligatorio y factor de holgura.
3. Factibilidad del optimizador: con restricciones muy estrictas puede no haber solución. Mitigación: degradar automáticamente hacia un plan más cercano a cuota fija y explicar por qué.
4. Alucinación del LLM: el agente solo lee resultados del motor vía herramientas y se valida que las cifras citadas coincidan.

## Paso 5 — Alcance del prototipo

### ¿Qué construirán durante el hackathon? (máx. 2000; 1318 caracteres)

Funcionalidad crítica (debe quedar operativa): a partir del rubro, la zona y los datos del negocio, estimar el ciclo del cliente y generar el plan de pagos adaptado que cumple las reglas del producto, con comparación frente a cuota fija.

Componentes a construir en las jornadas:

1. Base de índices estacionales para 5 rubros demo de La Libertad (por ejemplo: agricultor de cultivo de exportación, bodega, librería, restaurante y transporte), a partir de fuentes públicas.
2. Modelo de ciclo que ajusta el patrón al cliente, con bandas de incertidumbre.
3. Motor de plan de pagos: TEA a TED base 360, seguros, orden de imputación, pendientes, factor Cuota/Utilidad Neta por etapa, gracia y límites de concentración, con parámetros editables (monto, TEA, plazo, seguros, factor).
4. Simulador de escenarios (base y 3 adversos) y comparador con cuota fija.
5. Score de Consistencia básico (reglas compras-ventas, gasto familiar-utilidad y desviación frente al sector).
6. Agente explicador más la ficha para el comité con gráficos.
7. Interfaz web responsive para el asesor.

Priorización: 1 a 4 son imprescindibles; 5 y 6 se completan en el segundo día. Repartición: Joseph (modelo, motor y agente), Ismael (interfaz, integración y datos públicos) y Alexandra (casos de negocio, reglas de producto, validación y pitch).

### ¿Qué resultado funcional esperan demostrar al finalizar el hackathon? (máx. 1500; 1012 caracteres)

Caso de uso: una productora de La Libertad con ingresos concentrados en la cosecha solicita S/ 15,000 a 12 meses.

1. El asesor registra rubro, zona y datos del negocio; CicloPago muestra el ciclo estimado (cima en cosecha, valle entre campañas) y las fuentes usadas.
2. Genera el plan adaptado: cuotas altas en la cima y solo seguros e interés, o poco capital, en el valle, con Cuota/Utilidad Neta por debajo del factor en todos los periodos.
3. Lo compara con la cuota fija: en cuántos meses la cuota fija supera el factor, cuál es el interés total y la TCEA de cada opción.
4. Aplica un escenario El Niño y una campaña retrasada, y muestra la holgura restante.
5. Si el cliente exagera su valle, el Score de Consistencia lo marca.
6. El agente explica cada cuota y exporta la ficha del comité.

Verificación: pruebas automatizadas del motor contra cálculos manuales en Excel (intereses, seguros, imputación y factor), ejecución en los 5 rubros y tabla de resultados por escenario como evidencia de validación.

### ¿Qué funcionalidades o capacidades quedarán fuera del alcance del prototipo? (máx. 800; 623 caracteres)

- Integración con el sistema core, las apps móviles de campo y los flujos de aprobación de la Caja.
- Uso de datos reales de clientes y calibración del modelo con resultados históricos de la cartera.
- Cobertura de todos los rubros y distritos: el prototipo cubre 5 rubros demo.
- Reprogramaciones y refinanciaciones (uso opcional según la FAQ).
- Lectura automática de documentos (OCR de comprobantes o estados de cuenta) y conexión a APIs de SUNAT o billeteras digitales: en el prototipo se simulan.
- Requisitos de seguridad, despliegue productivo y modelo LLM propio, que se verían con TI y Seguridad de la Información.

## Paso 6 — Datos e insumos

Marcar **Requerimiento deseable de datos e insumos** (no indispensable). Si la plataforma abre un campo de detalle, usar este texto:

Insumos deseables, sin datos de clientes:

- Parámetros referenciales de 2 o 3 productos: factor Cuota/Utilidad Neta, rangos de TEA, plazos y montos, y tarifas referenciales de seguros de desgravamen y multirriesgo.
- Reglas actuales para otorgar periodos de gracia y cronogramas estacionales.
- Rubros y zonas con mayor estacionalidad en la cartera, según el criterio del equipo de negocios.
- Un ejemplo ficticio o anonimizado de cómo se presenta hoy una propuesta al comité, para alinear el formato de la ficha.

Sources: expediente y FAQ de NEG-01, formulario Concept Solution y [bases del Cajathon 2026](https://cajathon.cajatrujillo.com.pe/bases/).
