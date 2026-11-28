# Modelo de datos del tablero

Todo vive en la base del Artifact (`ArtifactData`). El tablero lee en vivo: lo que se escribe aparece al instante.

## piezas/{id}
Una pieza = una idea, un reel, un carrusel, un video de YouTube o un anuncio.
- Comunes: `origen (chat|instagram|radar|meta)`, `titulo, canal (reel|carrusel|historia|youtube|short|anuncio), estado (Idea|Guion|Grabado|Editado|Programado|Publicado), fecha (AAAA-MM-DD), angulo (id), formato (id), gancho, intencion, tema, prioridad (Alta|Media|Baja), observaciones, link, cta (palabra clave), creado, actualizado`.
- Medición de Instagram (las escribe `instagram.py`): `vistas, alcance, likes, comentarios, compartidos, guardados, interacciones, retencion3s, vistaMedia, duracion, retencion, leads, comentaristas, medidoEn, fuenteMedicion, mediaId, shortcode`.
- Diagnóstico: `veredicto (ganador|bien|normal|bajo|en curso|sin datos), diagnostico, diagnosticoFecha, vistasX, hookDif, retDif, leadsX`.
- Del usuario (nunca las pisa una corrida): `conversaciones, agendas (ventas o agendas atribuidas), hipotesis, conclusion`.
- YouTube: además `hipotesis, metrica, resultado, conclusion`.
- Anuncios (`canal: "anuncio"`, las escribe `anuncios.py`): `objetivo, campana, conjuntos, metaIds, cuenta, moneda, inversion, impresiones, alcance, ctr, cpm, frecuencia, resultados, costoResultado, thruplay, vistaMedia, veredicto (ganador|normal|perdedor|sin datos), diagnostico, anguloAd, gancho, estadoMeta`.
- `duplicadoDe: <id>` oculta una copia sin borrarla.

## informes/{id}
`area: "organico"` (por defecto) o `"anuncios"`. Campos: `titulo, desde, hasta, resumen, numeros, funciono[], noFunciono[], recomendaciones[], angulos[{id, lectura}], roles, faltan[]`; los de anuncios suman `estadoPauta` y `pruebas{campaña: {que, conclusion}}`.

## catalogo
- `catalogo/angulos` `{fuente, items: [{id, nombre, familia, funcion, estado, nota}]}`
- `catalogo/formatos` `{fuente, activos, items: [{id, nombre, canal, trabajo, activo}]}`

## config
- `config/tablero`: clienteId, nombre, subtitulo, iniciales, secciones, cuentaAds, moneda, autoInstagram, autoRadar, autoAnuncios, radarMax.
- `config/contexto`: `texto` (la ficha del negocio), `aprendido[]`.
- `config/analisis`: `ultimaLectura, ultimaLecturaError`.
- `config/tableros` (solo en el tablero propio): `{items: [{nombre, url, sub}]}`, la lista «Tableros de clientes» de la barra lateral.
- `config/medicion`: notas de medición (opcional).
- Radar: `config/radar_busquedas {items}`, `config/radar_estado {ultimaNube, ultimaFeed, ultimaManual}`.

## semanas/{AAAA-MM-DD del lunes}
Plan de la semana del calendario: `{objetivo, notas}` (lo carga el usuario desde el tablero).

## Radar
`radar_refs/{videoId}`, `radar_minis/{videoId} {d}`, `radar_canales/{canalId}`, `radar_links/{auto}`, `radar_feed/{videoId}`, `radar_corridas/{id}`, `radar_resumenes/{lunes}`. Detalle de campos en `corrida-radar.md`.

## Anuncios de la competencia
`anuncios_refs/{id}` (ver `corrida-anuncios.md`).
