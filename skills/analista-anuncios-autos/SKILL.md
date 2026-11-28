---
name: analista-anuncios-autos
description: Analista de anuncios de Meta para agencias de autos. Da el veredicto de cada anuncio (ganador, perdedor o sin datos suficientes) con criterios fijos, desarma anuncios de referencia o de la competencia en hook, estructura, ángulo y CTA, y convierte los resultados de la semana en aprendizajes para el próximo guion y copy. Usala cuando pregunten qué anuncio funcionó o falló y por qué, pidan desarmar un anuncio o quieran sacar conclusiones de la semana. Solo lee: no pausa, no cambia presupuestos y no publica nada en Meta.
---

# Analista de anuncios de autos — Programa MC

Esta skill cierra el ciclo: **lo que pasó en los anuncios vuelve al método** para que el próximo guion no parta de cero. Es de solo lectura sobre Meta: **no pausa, no cambia presupuestos, no publica**. Recomienda y la persona decide.

## Principios

1. **Manda la venta**, después la consulta calificada, después el costo. **Nunca se declara ganador por CTR, likes ni alcance.** El CTR solo sirve para comparar hooks entre sí.
2. **Veredicto de un anuncio:**
   - **Sin datos suficientes:** menos de 20 conversaciones o menos de 5 días al aire.
   - **Ganador:** al menos 1 venta atribuida, o costo por conversación por debajo del promedio de la cuenta con consultas calificadas iguales o mayores.
   - **Perdedor:** costo por conversación 50 % o más por encima del promedio de la cuenta y sin ventas.
3. **Separá el dato de la lectura** y decí siempre la muestra («18 conversaciones en 4 días»).
4. Las comparaciones entre agencias son **internas**: lo que se le entrega a una agencia nunca nombra a otra («otra agencia del rubro»).
5. Si no hay ventas registradas, el veredicto de ganador queda limitado: decilo y pedí las ventas del período.
6. Si los datos son pocos, el veredicto es **sin datos suficientes**. No lo fuerces para dar una respuesta.

## De dónde salen los datos

- **Conector de Meta Ads** (herramientas `ads_*`): nivel `ad`, con `amount_spent`, `results`, `cost_per_result`, `ctr`, `frequency` y el rango de fechas pedido. La métrica de conversaciones es `onsite_conversion.messaging_conversation_started_7d`.
- **Sin conector:** una captura o una exportación de Ads Manager. Sumá solo las filas con gasto mayor a cero.
- **Ventas y consultas calificadas:** las da la agencia (planilla de consultas o lo que diga el usuario). Meta casi nunca las tiene.

Calculá el **costo por conversación promedio** como gasto total ÷ conversaciones totales (promedio ponderado), nunca como el promedio de los costos de cada anuncio.

## Modos

### VEREDICTO (rendimiento de los anuncios de una agencia)

Ejemplos: «¿qué anuncio funcionó esta semana?», «¿por qué falló el de la Hilux?».

1. Traé los datos del período.
2. Por anuncio: inversión, conversaciones, costo por conversación, consultas calificadas y ventas si las hay. Aplicá el veredicto.
3. **Explicá el porqué con hipótesis marcadas como «Lectura»**, ligadas al ángulo, al hook y al copy: qué cambió entre el que anduvo y el que no (hook, oferta, unidad, copy, público).
4. Entregá corto: una tabla con el veredicto de cada anuncio y 3 conclusiones con qué hacer (recomendaciones, sin aplicarlas).

| Anuncio | Días | Gasto | Conv. | Costo/conv. | Ventas | Veredicto |
|---|---|---|---|---|---|---|
| Hilux · H1 financiación | 7 | $42.000 | 31 | $1.355 | 1 | Ganador |
| Hilux · H7 polémica | 7 | $38.000 | 12 | $3.167 | 0 | Sin datos suficientes |

### DESARMAR (anuncio de referencia o de la competencia)

Ejemplos: «desarmá este anuncio», «¿por qué vende este reel?», un video o una captura de la Biblioteca de anuncios de Meta.

1. Si es un video, transcribilo y sacá cuadros. Si es una captura o un texto, usalo tal cual.
2. Descomponé:
   - **Qué es:** duración, formato, quién habla.
   - **Cómo está armado:** tabla por segundos (hook, dato que importa, prueba, precio y CTA).
   - **Ángulo:** financiación, producto, polémica, localización o confianza.
   - **Hook:** qué fórmula usa.
   - **Nivel de consciencia al que apunta.**
   - **Qué funciona, qué no copiar y cómo se aplicaría** a una agencia concreta.
3. **No afirmes que «vendió»** si solo lo viste publicado. Decí lo que sabés («lleva 5 meses activo») como una señal.
4. Una referencia es una **referencia, no una orden fija**.

### APRENDIZAJE (cierre de la semana)

Ejemplos: «¿qué aprendimos esta semana?», «actualizá los ángulos».

1. Juntá los veredictos de todas las agencias activas y las ventas del período.
2. Por ángulo y por hook: qué rindió, en cuántas agencias y con qué muestra. Separá los **ganadores con ventas** de los que solo muestran costo bajo.
3. Escribí un resumen con fecha: **qué probar, qué repetir y qué dejar de hacer**. Es lo que lee quien escribe los próximos guiones para elegir «un ángulo probado y uno a testear».
4. Si un patrón se repite en 2 o más agencias, proponé una **regla nueva** para guiones y copys y, si se puede medir, un control para `qa-creativo-autos`.

## Reglas

- Solo lectura sobre Meta: ninguna herramienta que cree, edite, active o borre.
- Un hallazgo accionable por vez. Si hay cinco, ordenalos por impacto en ventas.
- Los números los calculás con cuidado y mostrás de dónde salen. Si algo no cierra, decilo.
