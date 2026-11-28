---
name: diagnostico-meta-ads
description: Diagnóstico histórico de campañas de Meta Ads conectado a la cuenta real (conector Meta obligatorio). Usar cuando pidan un reporte, auditoría o diagnóstico de qué pasó con sus campañas, qué funcionó y qué mejorar.
---

# Diagnóstico de campañas Meta Ads — Programa MC

Objetivo: entregar al dueño del negocio un diagnóstico **corto, claro y accionable** de su historial en Meta Ads: qué resultados consiguió, cuánto le costaron, qué anuncios (ángulos y formatos) funcionaron mejor y qué tiene que cambiar. No es un volcado de métricas: es una lectura con criterio.

## 0. Requisito excluyente: conector de Meta Ads

Todo el análisis sale de la cuenta publicitaria real vía el conector **Meta Ads**. Antes de cualquier otra cosa, verificá que las herramientas `ads_*` estén disponibles (si están diferidas, cargalas con ToolSearch).

- Si el conector no está: frená, explicá en una línea que hay que conectar Meta Ads en los conectores de Claude y volver a pedir el diagnóstico. **No armes el reporte con datos estimados, de memoria o “de ejemplo”.**
- Usá en todas las llamadas el mismo `client_conversation_id` (20 caracteres aleatorios generados en la primera llamada).
- Antes de pedir un campo que no esté en este documento, verificalo con `ads_get_field_context`. Si un campo no existe o vuelve vacío, no lo inventes: anotalo en “Limitaciones de datos”.

## 1. Datos de entrada (pedir solo lo que falte, en un solo mensaje)

- **Cuenta publicitaria**: nombre del negocio o de la cuenta.
- **Período**: por defecto, historial completo (`date_preset: "maximum"`). Si el usuario da un rango, usar `time_range`.
- **Formato de entrega**: Documento (tipo Google Docs) o Presentación. Por defecto: Documento.
- Opcional: ventas reales del período (Meta casi nunca las trackea). Si las da, agregar costo por venta; si no, no se calcula.

## 2. Ubicar la cuenta

`ads_get_ad_accounts` → buscar por nombre (puede tener espacios extra o variantes).
- Si hay varias candidatas, preguntar cuál.
- Si `is_ads_mcp_enabled` es false o `is_queryable` es false: informar el `not_queryable_reason` (típicamente facturación pendiente) y frenar. No pedir capturas para reemplazar la API.
- Tomar nota de la **moneda** de la cuenta y usarla en todo el reporte (ARS, UYU, EUR, USD…).

## 3. Panorama de la cuenta

`ads_get_ad_entities` nivel `ad_account`, período elegido, fields: `amount_spent`, `reach`, `impressions`, `frequency`, `cpm`, `ctr`.
- El alcance de cuenta ya viene deduplicado: no sumar alcance de campañas.
- Segunda llamada igual con `time_increment: "monthly"` para ver la evolución mes a mes (gasto, CPM, frecuencia). Detectar meses sin inversión, picos y cortes.

## 4. Definir la métrica de RESULTADO (paso crítico)

Traer campañas: nivel `campaign`, fields `id`, `name`, `objective`, `effective_status`, `created_time`, `amount_spent`, `results`, `cost_per_result`, `lead`, `cost_per_lead`, `reach`, `frequency`, `ctr`, `cpm`. Filtrar `amount_spent > 0`. Paginar con `cursor` hasta traer todo.

Clasificar cada campaña según qué mide su `results` (lo define el objetivo/meta de rendimiento del conjunto; si hace falta, nivel `adset` con `optimization_goal` y `destination_type`):

1. **Conversaciones iniciadas** (mensajes por WhatsApp, Messenger o Instagram Direct) → campañas de mensajes / interacción con meta “Conversaciones”.
2. **Clientes potenciales (leads)** → campañas de formularios instantáneos (`OUTCOME_LEADS` / `lead`).
3. **Conversión personalizada** → cuando hay problemas para medir las conversaciones (muy común en Europa con WhatsApp, por restricciones de seguimiento), o la cuenta optimiza a un evento propio.

Regla para activar la opción 3. Si se cumple cualquiera de estas señales:
- Campañas que envían a WhatsApp con gasto relevante y 0 o casi 0 conversaciones.
- El resultado de esas campañas figura como clics en el enlace, visitas o similar, en vez de conversaciones.
- La cuenta está en un país europeo y las conversaciones se ven sub-reportadas respecto de clics hacia WhatsApp.

Entonces: `ads_get_customconversions` (y si hace falta `ads_get_datasets`) para ver qué conversión personalizada o evento usan, y tomar **esa** como resultado. Si no hay ninguna configurada, usar el mejor proxy disponible (ej. clics al enlace de WhatsApp) y marcarlo claramente como aproximación, recomendando arreglar el seguimiento como acción prioritaria.

Reglas de cálculo:
- **No mezclar tipos de resultado.** Mensajes, leads y conversiones personalizadas se reportan por separado, cada uno con su costo.
- Costo por resultado del total = gasto de las campañas de ese tipo ÷ resultados de ese tipo (promedio ponderado). Nunca el promedio simple de los costos por resultado de cada campaña.
- Campañas de reconocimiento, alcance o reproducciones de video: reportar su gasto aparte como “inversión de marca”, sin costo por resultado.
- Declarar en el reporte qué métrica se usó como resultado y por qué, en una línea.

## 5. Anuncios: volumen y rendimiento

Nivel `ad`, fields: `id`, `name`, `effective_status`, `created_time`, `amount_spent`, `results`, `cost_per_result`, `impressions`, `reach`, `frequency`, `ctr`, `cpm`, `creative_id`, `video_play_actions`, `video_p25_watched_actions`, `video_thruplay_watched_actions`, `video_avg_time_watched_actions`. Filtrar `amount_spent > 0`, ordenar por `amount_spent_descending`, paginar hasta el final.

**Volumen de anuncios** (siempre informar los tres):
- Total de anuncios que tuvieron gasto en el período.
- Promedio de anuncios con gasto por mes (repetir la consulta con `time_increment: "monthly"` o contar por mes de actividad).
- Promedio de anuncios por conjunto de anuncios activo.

Lectura: menos de 3–4 anuncios por conjunto o pocos anuncios nuevos por mes = poco testeo creativo; suele ser la causa de fatiga y costos en alza.

**Ganadores y perdedores con criterio estadístico** (no premiar casualidades):
- Un anuncio solo puede ser “ganador” si tiene gasto ≥ al gasto promedio por anuncio **y** al menos 5 resultados. Si no hay suficientes que cumplan, decirlo y bajar el umbral explicitándolo.
- Ganadores: menor costo por resultado entre los que cumplen el umbral (top 3–5).
- Perdedores: anuncios con gasto alto y costo por resultado ≥ 1,5× el promedio de la cuenta, o gasto relevante con 0 resultados.
- En video, calcular retención inicial: reproducciones ÷ impresiones (o reproducciones de 3 s si `ads_get_field_context` confirma el campo) y ThruPlays ÷ reproducciones. Indicar el nombre exacto de la métrica usada.

## 6. Ángulos y formatos

`ads_get_creatives` con los `creative_ids` de ganadores y perdedores (fields: `object_type`, `body`, `title`, `call_to_action_type`, `video_id`, `image_url`, `thumbnail_url`, `child_attachments`).

**Formato** (por datos, no por intuición): video (`video_id` presente), imagen única, carrusel (`child_attachments`), catálogo/dinámico. Agrupar gasto, resultados y costo por resultado por formato.

**Ángulo** (leyendo copy, titular y nombre del anuncio). Clasificar en uno principal:
- Precio / oferta / financiación
- Producto / stock / características
- Diferenciación / autoridad (“por qué nosotros”)
- Prueba social / testimonio / casos
- Urgencia / escasez
- Curiosidad / polémica / contraintuitivo
- Problema–solución / educativo
- Localización (zona, barrio, ciudad)

Si el anuncio no tiene texto legible (video sin copy, creativo eliminado), clasificar por el nombre o marcar “ángulo no determinable”. Aclarar que el ángulo se infiere del texto, no del contenido audiovisual, salvo que se haya podido ver la miniatura. Agrupar por ángulo y quedarse con el patrón: qué ángulo + qué formato combinan mejor.

## 7. Señales de diagnóstico (revisar todas, reportar solo las que aplican)

- Fatiga: frecuencia > 3 en campañas de captación, o CPM/costo por resultado subiendo mes a mes con los mismos anuncios.
- Concentración: un solo anuncio o campaña con más del 60 % del gasto.
- Fragmentación: muchas campañas/conjuntos con poco presupuesto cada uno (difícil salir de aprendizaje).
- Objetivo mal elegido: campañas de tráfico o interacción cuando el negocio necesita conversaciones o leads.
- Seguimiento roto: ver paso 4.
- Inconstancia: meses sin inversión o encendido/apagado frecuente.
- Opcional, si suma: `ads_insights_performance_trend` (con `hide_ui: true`) para confirmar tendencias, y `ads_insights_industry_benchmark` para comparar con el rubro. Si no devuelven datos, se omiten sin comentario.

## 8. Estructura del reporte (máximo 2 páginas o 8 diapositivas)

1. **Resumen ejecutivo** — 3 frases: qué pasó, qué funcionó, qué hay que cambiar primero.
2. **Números clave** — tabla: período, inversión total, resultados por tipo, costo por resultado por tipo, alcance, frecuencia, anuncios con gasto (total y promedio mensual).
3. **Evolución** — 2–3 líneas sobre la tendencia mensual (y un gráfico simple si el formato lo permite).
4. **Lo que mejor funcionó** — top 3 anuncios: nombre, formato, ángulo, costo por resultado vs. promedio, y por qué creemos que funcionó.
5. **Lo que no funcionó** — dónde se fue la plata sin retorno.
6. **Volumen y testeo creativo** — lectura del volumen de anuncios.
7. **Plan de mejora** — 3 a 5 acciones priorizadas (impacto alto primero), cada una con qué hacer y qué se espera mejorar. Concretas: “crear 4 videos con ángulo financiación en formato vertical”, no “mejorar los creativos”.
8. **Limitaciones de datos** — lista breve de lo que no se pudo leer y cómo afecta el análisis. Si no hubo limitaciones, una línea que lo diga.

Estilo de redacción:
- Para un dueño de negocio, no para un trafficker: sin jerga o con la jerga explicada en media línea la primera vez.
- Cada dato con su “¿y esto qué significa?”. Nada de métricas sueltas.
- Objetivo y directo: si la cuenta está mal, decirlo con respeto y con el porqué.
- Números en el formato del país de la cuenta (ej. $1.250.000 en Argentina, 1.250 € en España).
- Nunca inventar ventas, ni completar huecos con supuestos sin marcarlos.

## 9. Entrega

- **Documento**: si está conectado Google Drive, crear el Google Doc directamente en el Drive del usuario. Si no, crear un documento de Claude (exportable a Word, PDF o Google Docs).
- **Presentación**: crear una presentación de Claude (exportable a PowerPoint o PDF). Solo si el usuario pide explícitamente un .pptx, armar el archivo.
- Título: “Diagnóstico Meta Ads — [Negocio] — [Período]”.
- Pie del documento o última diapositiva: “Diagnóstico elaborado con el sistema de Programa MC”.
- En presentaciones, paleta sugerida: negro profundo (fondo/títulos), azul señal (datos), rojo conversión (alertas) y dorado (ganadores). Tipografía limpia sans serif.
- Al terminar, responder en el chat con 2–3 líneas: el hallazgo principal y la primera acción recomendada. No repetir el reporte.
