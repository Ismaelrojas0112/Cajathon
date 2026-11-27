# Información del reto NEG-01 (Cajathon 2026)

Información extraída de la plataforma de equipos (`https://cajathon.cajatrujillo.com.pe/equipos/`) con la sesión del equipo **commit&profit**, el **2026-11-27** (madrugada, hora de Perú). El texto del reto y de las FAQ se copió tal como aparece en la plataforma.

Documentos relacionados: [concepto para el formulario](Concept%20Solution%20NEG-01%20—%20commit&profit.md) · [memoria](docs/memoria.md) · [glosario](GLOSSARY.md)

## Estado actual (lo urgente)

| Tema | Estado en la plataforma |
|---|---|
| **Cierre del Concept Solution** | **Viernes 27 de noviembre, 9:00 a. m. (hora de Perú).** El documento del concepto decía jueves 26 a las 11:59 p. m.; la fecha vigente es la de la plataforma. |
| Formulario | **Borrador, 1 de 11 obligatorios completos.** Desafío seleccionado: NEG-01. El **nombre de la solución está vacío (0/80)**. |
| Tickets de consultas | Cerraron el martes 24 de noviembre a las 6:00 p. m. El equipo no abrió ninguno. Se pueden seguir leyendo las respuestas de los owners. |
| Chat del equipo | Vacío. No aparece un chat con el owner de NEG-01 en la lista. |
| Equipo | Habilitado y completo (3 de 3); ya no se puede cambiar. El **área del desafío registrada es Comercial**, pero el formulario permite elegir NEG-01 y ya está elegido. |

## Ficha del desafío

- **Código:** NEG-01 · Carpeta Negocios
- **Owner:** Luis
- **Eje:** 4, Inclusión financiera y resiliencia
- **Título:** Plan de pagos adaptado al ciclo económico del negocio
- **Última actualización del expediente:** miércoles 25 de noviembre, 07:02 p. m.

### El reto (pregunta de innovación)

¿Cómo podríamos estimar el ciclo económico y la estacionalidad del negocio de cada cliente, a partir de su modelo de negocio, su sector, su zona geográfica y los factores externos que lo afectan, para proponer desde la admisión del crédito un plan de pagos cuyas cuotas y periodos se adapten a ese ciclo, sin superar su capacidad de pago en ninguna etapa y resguardando la sostenibilidad financiera de Caja Trujillo?

### Contexto / problemática

**El problema.** Los ingresos de muchos microempresarios no son constantes: dependen de la estacionalidad, los ciclos agrícolas, las campañas comerciales, el clima y la dinámica económica de su zona. Su periodicidad tampoco es necesariamente mensual, y dos negocios del mismo rubro pueden tener ciclos distintos. Cuando el cronograma no coincide con ese ciclo aparecen dificultades de liquidez, incluso en negocios económicamente viables.

**Cómo se hace hoy.**

- La evaluación crediticia estima un ingreso estándar único (un promedio de meses altos y bajos) y sobre él se define la cuota. No existe el concepto de ciclo económico ni se mide la volatilidad de los ingresos.
- El sistema core solo genera cronogramas de cuota fija con una periodicidad única (mensual, bimestral, semestral, etc.). Los cronogramas estacionales existentes también tienen cuotas homogéneas. Los periodos de gracia se otorgan con sustento (proximidad de campaña, periodo de abastecimiento, etc.).
- El Asesor de Negocios no cuenta con herramientas para cruzar información pública del sector y de la zona con la realidad de su cliente.

**Qué se busca.**

- Un modelo que estime el ciclo económico y la estacionalidad de cada negocio durante la vida del crédito, combinando variables internas (modelo de negocio, ventas, costos, gastos, carga familiar) y externas (sector, zona geográfica, actividad principal de la zona, clima, calendario comercial, factores socioeconómicos y políticos).
- Con esa estimación, el modelo construye un plan de pagos en el que cada cuota tiene su propio monto y su propio periodo: en las etapas de cima se amortiza el máximo capital posible; en las de valle se cubren primero seguros e intereses y, si alcanza, una parte del capital.

**Alcance.**

- Créditos nuevos (admisión, ampliación, recuperación de cliente) de cualquier producto y segmento, para clientes formales e informales, con o sin historial en la Caja o en el sistema financiero.
- El plan de pagos se define antes del desembolso y no se modifica después.
- Uso opcional: el mismo modelo podría proponer nuevos cronogramas en reprogramaciones o refinanciaciones, pero ese no es el objetivo del reto ni suma en la evaluación.
- Fuera de alcance: modificar créditos vigentes.

**Usuarios.** El Asesor de Negocios estima el ciclo y propone el crédito con su plan de pagos; el Asesor de Riesgos valida; el comité y los niveles de aprobación revisan, piden ajustes o aprueban.

### Resultado esperado

Un prototipo funcional, sin conexión a los sistemas de la Caja, que permita al Asesor de Negocios:

1. Estimar el ciclo económico y la estacionalidad del cliente durante la vida del crédito, combinando el patrón de su sector y zona con la información propia del negocio.
2. Generar el plan de pagos adaptado a ese ciclo, con montos y periodos por cuota, cumpliendo las reglas del producto.
3. Presentar al comité, de forma gráfica y explicable, el ciclo estimado, las cuotas propuestas, la relación Cuota/Utilidad Neta en cada etapa y los supuestos utilizados.
4. Comparar el plan adaptado con un plan de cuota fija en escenarios base y adversos, cuantificando beneficios y riesgos para el cliente y para la Caja.

**Se valorará:** la innovación y complejidad tecnológica del modelo predictivo; el sustento y la precisión de la estimación del ciclo; el ajuste del cronograma al ciclo; la adaptabilidad a distintos rubros, zonas y productos; y la cuantificación de beneficios y riesgos en escenarios de prueba.

### Datos e insumos

Etiquetas listadas: flujos de ingresos · estacionalidad del negocio · historial de pagos · condiciones crediticias · tasas y plazos · políticas de riesgo · datos sintéticos.

> Nota: los datos son referenciales y no implican un compromiso de entrega por parte de Caja Trujillo.

(La FAQ aclara que la Caja **no** entrega datos; ver la pregunta 8.)

### Riesgos

Las alternativas propuestas deberán respetar las políticas crediticias, las condiciones contractuales y la normativa aplicable, considerando la capacidad de pago del cliente y la sostenibilidad financiera de la institución. En particular, la propuesta debe identificar y mitigar:

- **Estimación optimista del ciclo:** el plan debe resistir escenarios adversos (caída de ventas, retraso de campañas, eventos climáticos como El Niño) y dejar holgura respecto al tope de Cuota/Utilidad Neta.
- **Concentración de capital:** evitar planes que acumulen la mayor parte del capital en pocas cuotas.
- **Encarecimiento del crédito:** por exceso de periodos de gracia o de solo interés.
- **Sobreendeudamiento:** respetar el factor y los límites propios de cada producto.
- **Dependencia del modelo:** la propuesta debe ser explicable y el asesor conserva su criterio, por ejemplo usar un factor menor al tope según lo que observa en campo.

### Complejidad tecnológica (enfoques posibles)

- La solución deberá incorporar capacidades tecnológicas avanzadas, como IA, agentes inteligentes, analítica predictiva, optimización o automatización avanzada, cuando aporten valor real al desafío.
- **Se espera como mínimo:**
  - (a) un modelo predictivo del ciclo económico que combine el patrón sectorial y zonal con la información del cliente;
  - (b) un motor que construya el plan de pagos bajo las restricciones del producto;
  - (c) la explicación de por qué cada cuota es alta o baja.
- No será suficiente implementar únicamente chatbots genéricos, dashboards, formularios o automatizaciones básicas.
- Se deberá demostrar desarrollo funcional, integración tecnológica y valor diferencial frente a soluciones convencionales.
- El prototipo debe funcionar de forma independiente, sin conexión al ecosistema de la Caja. Puede presentarse en web, app u otras aplicaciones alternativas.

## Preguntas frecuentes (10)

Todas las respondió **Luis**, el martes 24 de noviembre a las 04:38 p. m. Categorías: alcance del reto (3), resultado esperado (1), datos e insumos (2), riesgos (1), complejidad tecnológica (0) y técnico (3).

### 1. ¿El reto es para créditos nuevos o para modificar créditos vigentes? *(Alcance del reto)*

Para créditos nuevos. Esto incluye admisión, ampliación y recuperación de cliente. El plan de pagos se define antes del desembolso y queda fijo; un crédito vigente solo cambia si se reclasifica como reprogramado o refinanciado.

El modelo podría usarse de forma opcional para proponer nuevos cronogramas en esas operaciones, pero no es el objetivo del reto.

No se trata de «redistribuir» las cuotas de un cronograma fijo, sino de construir el plan desde el inicio a partir del ciclo estimado.

### 2. ¿Qué limitación existe hoy y por qué este es un reto? *(Alcance del reto)*

Hoy no es posible pactar cuotas distintas. La evaluación estima un ingreso estándar único (promedio de meses altos y bajos) y el sistema core solo genera cuotas fijas con una periodicidad única. Los cronogramas estacionales existentes también tienen cuotas homogéneas.

La limitación es del sistema core, no de la normativa.

El asesor no tiene herramientas para estimar el ciclo económico con información del sector y la zona. Eso es lo que debe resolver el prototipo.

### 3. ¿Quién usará la solución y en qué canal? *(Alcance del reto)*

El usuario principal es el Asesor de Negocios, que evalúa y propone la operación con su plan de pagos. El Asesor de Riesgos valida y el comité o nivel de aprobación revisa, pide ajustes o aprueba.

En campo los asesores usan aplicativos móviles y en oficina el sistema core.

El prototipo no se conecta a los sistemas de la Caja. Puede presentarse en web, app o WhatsApp, y puede usar un modelo de lenguaje externo vía API solo para la demo.

Los requisitos de seguridad para una implementación futura se verían con TI y Seguridad de la Información en etapas posteriores.

### 4. ¿Qué tan flexible puede ser el plan de pagos? *(Técnico)*

Tan flexible como lo justifique el ciclo estimado: cada cuota puede tener un monto y un periodo distintos.

- En las etapas de cima se amortiza el máximo capital posible después de cubrir seguros e intereses.
- En las etapas de valle se cubren primero seguros e intereses y, si alcanza, una parte del capital.
- Los periodos de gracia y de solo interés se permiten, pero con cautela, porque su exceso encarece el crédito.

### 5. ¿Qué límite de capacidad de pago debe respetar cada cuota? *(Riesgos)*

La relación Cuota ÷ Utilidad Neta no debe superar el factor del producto en ninguna etapa del ciclo. Se evalúa sobre la utilidad esperada de cada etapa, no sobre un promedio.

El factor es único por producto, configurable y siempre menor a 1. Ejemplos ilustrativos: 0.65 en un producto de inclusión y 0.85 en Pequeña Empresa.

La Utilidad Neta ya descuenta el gasto financiero (otras deudas). En persona natural o jurídica parcialmente formal también descuenta la carga familiar; en persona jurídica 100 % formal se toma de los estados financieros auditados.

Por buena práctica, el asesor no suele llevar la cuota al límite: puede aplicar un factor menor según el riesgo que observa en campo.

### 6. ¿Cómo se calculan los intereses, los seguros y el costo del crédito? *(Técnico)*

La TEA es única y no cambia en la vida del crédito. Se convierte a TED con base 360 y se aplica por los días exactos de cada periodo sobre el saldo de capital.

Seguros, calculados con interés simple por los días de cada periodo en base 360 días:

- desgravamen (opcional) sobre el saldo;
- multirriesgo o vivienda (opcionales y excluyentes; vivienda obligatorio en hipotecarios) sobre el valor asegurable.

El interés total puede ser distinto al de un plan de cuota fija; no hay límite para esa diferencia. Lo que varía es la TCEA, según la estructura del plan, el plazo y los seguros.

La TEA puede ser cualquiera para modelar, siempre que sea editable y no supere la tasa máxima del BCRP.

### 7. ¿Qué pasa si en un periodo la cuota no alcanza para cubrir seguros e intereses? *(Técnico)*

En cada periodo se calcula la deuda total: saldo de capital, interés del periodo y seguros del periodo. La cuota paga en este orden: seguros, interés y capital, y cualquiera de los tres puede pagarse parcialmente.

Lo que no se cubre queda pendiente en su mismo concepto: suma al saldo de deuda, pero no al saldo de capital.

En el periodo siguiente se pagan primero los conceptos pendientes y luego los del periodo.

### 8. ¿La Caja entregará datos para el prototipo? *(Datos e insumos)*

No. Por confidencialidad y normas de privacidad, la Caja no puede compartir ni clonar información de sus bases, aunque esté anonimizada.

Cada equipo puede construir sus propios perfiles y escenarios sintéticos: por rubro, sector, zona geográfica, actividad principal y otros factores que afecten el ciclo.

El modelo no debe basarse en el historial de pagos de una cartera: no es una buena fuente para estimar el ciclo económico de un negocio.

### 9. ¿Qué variables y fuentes deberían usarse para estimar el ciclo? *(Datos e insumos)*

Una combinación de factores internos y externos, sin depender del historial financiero del cliente.

- **Internos:** nivel de ventas, costos, gastos operativos y tributarios, evidencias de transacciones, modelo de negocio y carga familiar.
- **Externos:** sector, zona geográfica, actividad principal de la zona, ciclo del sector, estacionalidad, clima, competencia y factores políticos, comunitarios y socioeconómicos.
- **Fuentes públicas sugeridas:** INEI, BCRP, MIDAGRI, SENAMHI, SUNAT, SBS, Cámara de Comercio y calendarios comerciales.

La idea es modelar el patrón del sector y la zona y luego ajustarlo a la realidad de cada cliente, porque dos clientes con el mismo negocio pueden tener ciclos distintos.

### 10. ¿Qué se espera ver en el prototipo y cómo se evaluará? *(Resultado esperado)*

Un prototipo que ayude al Asesor de Negocios a estimar el ciclo económico del cliente y, en la misma herramienta, a proponer el plan de pagos adaptado a partir del monto, la TEA, los seguros y el plazo.

- Para el comité: el ciclo estimado en forma gráfica, las cuotas propuestas, la relación Cuota/Utilidad Neta por etapa y los supuestos utilizados.
- Para sustentar beneficios y riesgos: comparar el plan adaptado con uno de cuota fija en escenarios sintéticos, incluidos escenarios adversos.

Criterios: innovación tecnológica, precisión y sustento del modelo de ciclo, ajuste del cronograma al ciclo, adaptabilidad y beneficios esperados. No se medirá la mora de una cartera real, porque simular su maduración sería subjetivo.

## Concept Solution (pestaña Concepto de solución)

**Fecha límite:** viernes 27 de noviembre, 9:00 a. m. (hora de Perú). El formulario tiene 6 pasos y 11 campos obligatorios, más un paso final de "Revisar y enviar":

1. Identificación de la propuesta
2. Concepto de solución
3. Impacto esperado
4. Enfoque tecnológico
5. Alcance del prototipo
6. Datos e insumos

**Antes de comenzar, recuerden** (texto de la plataforma):

1. En esta etapa no necesitan presentar un prototipo funcional.
2. Pueden complementar su propuesta con flujos, diagramas, bocetos o prototipos visuales (opcional).
3. Pueden aprovechar soluciones o componentes funcionales previamente desarrollados, propios o de terceros.
4. Deberán identificar claramente qué construirán o adaptarán durante el hackathon.
5. Definan un alcance realista considerando el tiempo disponible.
6. Prioricen el uso de datos e insumos que puedan obtener o generar de manera autónoma.

**Evaluación:** alineación al desafío, impacto potencial, viabilidad técnica y factibilidad de construcción.

**Paso 1, en la plataforma:** "Elijan uno solo: el concepto se evalúa frente al problema central de ese desafío." NEG-01 ya está seleccionado; falta el nombre de la solución (máx. 80 caracteres).

## Comunicados (19, ninguno marcado como leído)

Todos los desafíos están activados en las preferencias de avisos. Conteo por desafío: COM-02 1, NEG-01 11, NEG-02 10, NEG-03 11, RIE-01 5, RIE-02 4, RIE-03 5. 14 de los 19 son avisos de FAQ.

| Fecha | Desafío | Comunicado |
|---|---|---|
| Mié 25 nov, 07:02 p. m. | NEG-01 | Información publicada: Plan de pagos adaptado al ciclo económico del negocio |
| Mié 25 nov, 07:02 p. m. | RIE-01 | Información publicada: Inteligencia Predictiva de Riesgo Climático y Crediticio para Microfinanzas |
| Mié 25 nov, 04:32 p. m. | Riesgos | FAQ: ¿Caja Trujillo proporcionará bases de datos para el desarrollo de la solución? |
| Mié 25 nov, 04:32 p. m. | Riesgos | FAQ: ¿Qué indicador permite identificar que un cliente presenta deterioro crediticio? |
| Mié 25 nov, 04:32 p. m. | Riesgos | FAQ: ¿Caja Trujillo implementa medidas de apoyo para clientes afectados por eventos FEN? |
| Mié 25 nov, 04:32 p. m. | Riesgos | FAQ: ¿Se cuenta con algún indicador histórico de pérdidas asociado al FEN 2017? |
| Mar 24 nov, 04:38 p. m. | Negocios | Las 10 FAQ de NEG-01 (copiadas arriba) |
| Vie 20 nov, 12:33 p. m. | COM-02 | Información publicada: Incentivos que impulsan un desempeño integral |
| Vie 20 nov, 12:32 p. m. | RIE-03 | Información publicada: Anticipar el deterioro de pago antes del atraso |
| Vie 20 nov, 12:32 p. m. | NEG-03 | Información publicada: Continuidad del vínculo cuando cambia el analista |

Las FAQ de Riesgos sobre El Niño (FEN) y la de pérdidas del FEN 2017 pertenecen a RIE-01, pero pueden servir para calibrar el escenario adverso tipo El Niño de NEG-01. No se leyeron sus respuestas.

## Los otros desafíos (contexto)

| Código | Título | FAQ |
|---|---|---|
| COM-01 | Encontrar oportunidades donde otros no ven clientes | — |
| COM-02 | Incentivos que impulsan un desempeño integral | — |
| **NEG-01** | **Plan de pagos adaptado al ciclo económico del negocio** | **10** |
| NEG-02 | Open Finance: competir en un ecosistema financiero abierto | 5 |
| NEG-03 | Continuidad del vínculo cuando cambia el analista | — |
| RIE-01 | Inteligencia Predictiva de Riesgo Climático y Crediticio para Microfinanzas | sí (no contadas) |
| RIE-02 | (no se abrió) | — |
| RIE-03 | Anticipar el deterioro de pago antes del atraso | — |

## Contraste con nuestro concepto

El [concepto del formulario](Concept%20Solution%20NEG-01%20—%20commit&profit.md) ya cubre los tres mínimos (a), (b) y (c), las reglas de cálculo de las FAQ 5 a 7 y los cinco riesgos. Diferencias encontradas al compararlo con la plataforma:

- **Fecha:** el documento dice jueves 26 a las 11:59 p. m.; la plataforma dice **viernes 27 a las 9:00 a. m.**
- **Fuentes:** la FAQ 9 sugiere además **SBS y Cámara de Comercio**, que el concepto no menciona.
- **Canal:** la FAQ 3 admite también **WhatsApp** como canal de presentación.
- **Historial de pagos:** el expediente lo lista como insumo, pero la FAQ 8 dice que el modelo no debe basarse en él. El concepto ya lo respeta.
