# CicloPago

Planes de pago para créditos nuevos a negocios de Caja Trujillo cuyas cuotas siguen el ciclo económico del negocio, sin superar su capacidad de pago en ningún periodo.

## Actores

**Asesor de Negocios**:
Quien evalúa al cliente, estima el ciclo y propone el crédito con su plan de pagos. Es el usuario principal.
_Avoid_: analista, ejecutivo, usuario

**Asesor de Riesgos**:
Quien valida la propuesta del Asesor de Negocios.
_Avoid_: analista de riesgos

**Comité**:
La instancia (comité o nivel de aprobación) que revisa la propuesta, pide ajustes o la aprueba.
_Avoid_: aprobador

## Ciclo del negocio

**Ciclo económico**:
El patrón de subidas y bajadas de la Utilidad Neta de un negocio a lo largo del tiempo. Combina el patrón de su sector y zona con la realidad propia del negocio.
_Avoid_: estacionalidad (es solo una parte del ciclo), flujo

**Patrón sectorial-zonal**:
El ciclo típico de un rubro en una zona geográfica, construido con fuentes públicas. Es el punto de partida que se ajusta a cada cliente.
_Avoid_: índice del sector, benchmark

**Etapa**:
Una agrupación de periodos consecutivos según el ciclo: cima, valle o transición. Sirve para explicar y graficar el plan.
_Avoid_: temporada

**Cima**:
Etapa de Utilidad Neta alta, en la que se amortiza el máximo capital posible después de cubrir seguros e intereses.
_Avoid_: temporada alta, pico

**Valle**:
Etapa de Utilidad Neta baja, en la que se cubren primero seguros e intereses y, si alcanza, una parte del capital.
_Avoid_: temporada baja

**Escenario adverso**:
Una alteración plausible del ciclo estimado (caída de ventas, campaña retrasada, evento climático como El Niño) con la que se pone a prueba un plan.
_Avoid_: estrés (como sustantivo suelto), caso pesimista

## Plan de pagos

**Plan de pagos**:
El cronograma completo de un crédito: la lista de periodos con su cuota y el desglose en seguros, interés y capital. Se define antes del desembolso y no cambia después.
_Avoid_: cronograma (como sinónimo suelto), calendario

**Plan adaptado**:
Plan de pagos cuyas cuotas y periodos siguen el ciclo económico del negocio. Es lo que produce CicloPago.
_Avoid_: plan estacional (en la Caja eso ya significa cuotas homogéneas), plan flexible

**Plan de cuota fija**:
Plan de pagos de referencia con la misma cuota y una única periodicidad, como el que genera hoy el core. Sirve como base de comparación del plan adaptado.
_Avoid_: plan tradicional, plan estándar

**Calendario de pagos**:
Las fechas de pago de un plan, que definen sus periodos.
_Avoid_: cronograma

**Periodo**:
El intervalo entre dos fechas de pago consecutivas. Los periodos pueden tener largos distintos, y cada uno tiene exactamente una cuota.
_Avoid_: mes, etapa

**Cuota**:
El monto pagado en un periodo, que se imputa a seguros, interés y capital.
_Avoid_: pago, letra

**Periodo de gracia**:
Un periodo cuya cuota no amortiza capital. Se permite con cautela, porque su exceso encarece el crédito.
_Avoid_: periodo muerto

**Concentración de capital**:
La proporción del capital que un plan amortiza en pocas cuotas. Su exceso es un riesgo que el plan debe limitar.

## Cálculo del crédito

**Producto**:
Un producto de crédito de la Caja, con su factor, sus rangos de TEA, plazo y monto, y sus seguros.
_Avoid_: tipo de crédito

**TEA**:
Tasa efectiva anual del crédito. Es única durante toda la vida del crédito, editable, y no puede superar la tasa máxima del BCRP.

**TED**:
Tasa efectiva diaria, obtenida de la TEA con base 360. Se aplica por los días exactos de cada periodo sobre el saldo de capital.

**TCEA**:
Tasa de costo efectivo anual del crédito, incluidos los seguros. Varía según la estructura del plan, el plazo y los seguros.

**Seguro de desgravamen**:
Seguro opcional, calculado con interés simple por los días del periodo (base 360) sobre el saldo.

**Seguro multirriesgo / de vivienda**:
Seguros excluyentes entre sí, calculados con interés simple por los días del periodo (base 360) sobre el valor asegurable. El de vivienda es obligatorio en hipotecarios.

**Saldo de capital**:
El capital que falta amortizar. Es la base sobre la que se calculan el interés y el desgravamen.
_Avoid_: deuda, saldo (a secas)

**Deuda total**:
En un periodo, la suma del saldo de capital, el interés del periodo, los seguros del periodo y los pendientes.
_Avoid_: saldo

**Orden de imputación**:
El orden en que se aplica una cuota: primero los pendientes y después, dentro de cada grupo, seguros, interés y capital. Cualquiera de los tres puede pagarse parcialmente.
_Avoid_: prelación

**Pendiente**:
Lo que una cuota no llegó a cubrir de un concepto (seguro, interés o capital). Se mantiene en su mismo concepto, suma a la deuda total pero no al saldo de capital, y se paga primero en el periodo siguiente.
_Avoid_: mora, arrastre, capitalización

## Capacidad de pago

**Utilidad Neta**:
Lo que el negocio genera en un periodo después de descontar el gasto financiero de otras deudas y, en personas naturales o jurídicas parcialmente formales, la carga familiar. En personas jurídicas 100 % formales se toma de los estados financieros auditados.
_Avoid_: excedente, ganancia, ingreso, utilidad (a secas)

**Factor**:
El máximo de la relación Cuota/Utilidad Neta que permite un producto. Es único por producto, configurable y siempre menor que 1 (por ejemplo 0.65 en inclusión y 0.85 en Pequeña Empresa). Se evalúa sobre la Utilidad Neta esperada de cada periodo, nunca sobre un promedio.
_Avoid_: ratio, tope, límite de endeudamiento

**Factor del asesor**:
Un factor menor que el del producto, que el asesor aplica según el riesgo que observa en campo.
_Avoid_: factor de holgura, colchón

**Holgura**:
En un periodo, la distancia entre la relación Cuota/Utilidad Neta del plan y el factor. La holgura mínima de un plan es la menor de todos sus periodos.
