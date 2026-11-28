# Corrida de Instagram

Para cada tablero del registro que tenga `instagram`. Trabajá en una carpeta temporal por tablero (por ejemplo `/tmp/tablero-ig/<slug>`). HOY = fecha local AAAA-MM-DD. SKILL = `~/.claude/skills/tablero-de-contenido`.

## 1. Leer el tablero
- `ArtifactData list` de `piezas` con `out_dir` (`<tmp>/db`; si hay `next_cursor`, seguí paginando). Armá `<tmp>/versiones.json` = `{id: version}` de cada pieza.
- `get` de `catalogo/angulos` con `out_dir`, y de `config/contexto` y `config/analisis`.

## 2. Traer Instagram (últimos 120 días)
**Si la fuente es Windsor** (`get_data`, `connector: "instagram"`, `accounts: [cuentaId]`, `date_from` = hoy − 120 días, `date_to` = hoy):
- Publicaciones: `media_id, timestamp, media_type, media_product_type, media_shortcode, media_permalink, media_caption, media_url, media_thumbnail_url, media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved, media_reel_avg_watch_time, media_reel_skip_rate, media_reel_total_watch_time, media_reel_total_interactions` → `<tmp>/media.json`.
- Comentarios: `media_shortcode, media_caption, comment_id, comment_parent_id, comment_text, comment_username, comment_timestamp` → `<tmp>/comentarios.json`.
- Con `media_url` el resultado es grande y Windsor lo guarda en un archivo: usá ese archivo. Si vuelve en línea, guardalo tal cual con Write.
- No pidas `media_reposts` (da error con Instagram Login).

**Si la fuente es Meta** (`ads_get_ig_media` con `ad_account_id`, `ig_account_id`, `limit: 25`, `filters` de fecha de los últimos 120 días): paginá con `next_cursor` hasta el final y guardá la lista completa (el contenido de `ig_media`) en `<tmp>/media.json`. No hay comentarios: no pases `--comentarios`.
Esta herramienta devuelve las publicaciones dentro de la respuesta (no en un archivo) y cada una trae un link largo. Después de cada página, guardá con Write solo `id, caption, comments_count, like_count, media_type, media_product_type, permalink, timestamp` y `media_url` (de ahí sale la duración), y seguí con la próxima página.

## 3. Calcular
```bash
python3 SKILL/scripts/instagram.py --media <tmp>/media.json [--comentarios <tmp>/comentarios.json] \
  --piezas <tmp>/db/piezas --angulos <tmp>/db/catalogo/angulos.json --versiones <tmp>/versiones.json \
  --hoy HOY --salida <tmp>/out --cuenta <usuario>
```
Sale `escrituras.json` (updates de métricas y `set` de publicaciones nuevas) y `stats.json` (medianas de la cuenta, por rol, ángulo y formato, y por pieza `vistasX`, `hookDif`, `retDif`, `leadsX`, `veredictoSugerido`).
- La duración del video se lee del link de Instagram; si no, con `ffprobe` (opcional).
- Una publicación ya cargada a mano se reconoce por su link (`link` con el código del reel).

## 4. Diagnósticos
Con `referencias/criterios-diagnostico.md`. Escribí `veredicto`, `diagnostico` (2 a 4 frases) y `diagnosticoFecha: HOY`, más `vistasX, hookDif, retDif, leadsX` de `stats.json`:
- Publicaciones que llegaron al **día 7** y no tienen diagnóstico.
- Publicaciones que pasaron el **día 28** y su diagnóstico es anterior a ese día (diagnóstico final).
- Las de menos de 7 días: `veredicto: "en curso"` con una línea, solo si no lo tienen.
- No reescribas un diagnóstico que el usuario editó (cambió el texto y la fecha no).
- Con fuente Meta (sin vistas): veredicto «sin datos» y un diagnóstico de una línea con me gusta y comentarios.

## 5. Informes (solo los lunes)
Colección `informes`, campo `area: "organico"`:
- **Semanal** `<HOY>-semanal`: `{titulo, desde, hasta, resumen (3 frases), numeros, funciono [], noFunciono [], recomendaciones [máx. 3]}`.
- **Mensual** el primer lunes del mes, `<HOY>-mensual` del mes anterior: además `angulos [{id, lectura}]`, `roles` (atracción contra conversión) y `faltan`. Sumá una línea a «Lo aprendido» de `config/contexto` (campo `aprendido`, lista) con lo más importante del mes.
- Cada recomendación es concreta y sale de los datos: qué repetir, qué dejar, qué probar.

## 6. Escribir
`ArtifactData batch` de hasta 50 escrituras, con `file_path` por entrada (escribí cada documento en un JSON). Usá el `if_version` de `versiones.json` en lo que ya existe. Si una entrada choca por versión (el usuario editó la pieza), releé esa pieza y reintentá solo las métricas.
En el mismo batch: `config/analisis` update `{ultimaLectura: HOY, ultimaLecturaError: ""}`.

Si Instagram falla: `config/analisis` update `{ultimaLecturaError: "<qué pasó> (HOY)"}` y no inventes nada.

## 7. Cerrar
Por tablero: publicaciones leídas, nuevas sumadas, diagnósticos escritos y, los lunes, el ganador y el más flojo de la semana con la recomendación principal.
