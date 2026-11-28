# Corrida del Radar de YouTube

Para cada tablero con `"radar": true`. HOY = fecha local. SKILL = `~/.claude/skills/tablero-de-contenido`. La clave: `~/.tablero-contenido/youtube-clave` (nunca la muestres ni la escribas en otro lado).

## 0. Contexto (antes de todo)
Leé `config/contexto` (la ficha: negocio, público, objetivo, nicho y nichos vecinos) y `catalogo/angulos` y `catalogo/formatos`. Toda elección y toda lectura se hace con esa vara: **el Radar no busca lo viral, busca lo que le sirve a este negocio**.

## 1. Estado
Con `out_dir`: `radar_canales` (los `estado: "vigilado"`), `config/radar_busquedas`, `radar_links` (`estado: "pendiente"`), `radar_feed` (pendientes, si se usa el feed) y `radar_refs` (todos los ids, para no repetir, y los que tienen voto o nota: 👍 = más como esta, 👎 = menos).

## 2. Motor
Armá `<tmp>/entrada.json`:
```json
{"canales": [{"id": "UC…", "nombre": "…", "nicho": "propio", "mediana": 1234, "medianaFecha": "…", "subs": 1000}],
 "busquedas": [{"q": "…", "idioma": "es", "nicho": "propio"}],
 "videos": [{"id": "VIDEOID", "fuente": "link", "nota": "…"}],
 "vistos": ["ids de radar_refs"]}
```
(para los links, sacá el id del video de la URL). Corré:
```bash
YOUTUBE_API_KEY="$(cat ~/.tablero-contenido/youtube-clave)" python3 SKILL/scripts/radar.py <tmp>/entrada.json <tmp>/salida.json
```
Devuelve candidatos atípicos (vistas ÷ mediana de los últimos 30 videos largos del canal) con datos y miniatura, medianas nuevas, canales nuevos, unidades usadas y errores. Si falta la clave o se terminó la cuota, registrá la corrida con el error y terminá.

**Filtro duro (no se afloja):** canales y búsquedas: 30 días o menos y 3× o más (5× en canales de menos de 10.000 suscriptores). Links del usuario: entran siempre. Shorts afuera (largos = más de 3 minutos).

## 3. Elegir
Links: todos. Después, como máximo 6 por día (o `config/tablero.radarMax`), no más de 2 del mismo canal. Subí lo parecido a los 👍, bajá lo parecido a los 👎. Afuera lo que no tiene puente al negocio aunque tenga mucho multiplicador (anotalo en la nota de la corrida). Un canal chico del nicho con 3× vale más que uno grande de otro tema con 10×.

## 4. Leer cada uno
Mirá la miniatura (guardá el campo `miniatura`, data URI, como .jpg y abrila con Read). Leé título, descripción y, si se puede, los primeros 30 segundos (`pip install -q yt-dlp` y `yt-dlp --skip-download --write-auto-subs --sub-langs "es.*,en.*" --sub-format vtt -o "<tmp>/subs/%(id)s" URL`). Si no hay transcripción: `gancho: "sin transcripción"`, sin inventar.
Completá:
- `tipoTitulo`: 1. Guía para empezar de cero · 2. Le arreglo el negocio a alguien · 3. Contrato de tiempo · 4. Experimento en primera persona · 5. Probé muchos y te digo cuáles sirven · 6. Número del resultado con su plazo · 7. De X a Y · 8. Cómo funciona por dentro · 9. Lista con extremos · 10. ¿Conviene ahora? · 11. Lo que no se ve · 12. Opinión que choca · 13. Cómo uso la IA · Nuevo.
- `patronMiniatura`: 1. Cara con emoción · 2. Pocas palabras gigantes · 3. Prueba en pantalla · 4. Antes y después · 5. Objeto grande con un dato · 6. Detalle señalado · 7. Frase entre comillas · 8. Plan dibujado · 9. Infografía · Nuevo.
- `formato` (del video): entrevista, tutorial en pantalla, las cuentas del negocio, experimento o desafío, reseña o recorrido, reacción o auditoría, una objeción por video, vlog, sketch u otro.
- `publico`: cuál de los tipos de cliente de la ficha.
- `textoMiniatura`, `gancho` (los primeros 30 s resumidos), `porQue` (2-3 frases de lectura apoyadas en un dato; prohibido «funciona porque es bueno»).
- `aplicar`: `{titulo: título de trabajo para este negocio, idea: una frase, angulo: "id · nombre" del catálogo (o "Nuevo: …"), formato: "id · nombre" de un formato del catálogo (o "Nuevo: …"), parte: qué se toma (hook, prueba, título, miniatura, estructura…)}`. Se mantiene la idea que ya funcionó; lo propio es el ángulo. En nichos vecinos, decí qué se lleva al rubro.

## 5. Cargar (batch)
- `radar_refs/{videoId}` = `{titulo, url, canal, canalId, subs, publicado, vistas, mediana, mult, duracion, idioma, fuente, busqueda, tipoTitulo, patronMiniatura, formato, publico, gancho, textoMiniatura, porQue, aplicar, encontrado: HOY, corrida, estado: "Nuevo", voto: 0, nota: "", tablero: ""}`.
- `radar_minis/{videoId}` = `{d: <data URI de la miniatura>}` (el tablero no puede cargar imágenes de YouTube).
- `radar_canales/{canalId}` nuevos que trajo el motor: `estado: "propuesto"` con `motivo`; a los vigilados, la mediana nueva.
- `radar_links` procesados → `estado: "hecho"` (o `"error"` con nota).
- `radar_corridas/{AAAAMMDD-HHMM-manual|auto}` = `{fecha: ISO, tipo, revisados, ganadores, unidades, errores, nota}`; `config/radar_estado` → `ultimaManual` (o `ultimaNube` si es automática) = ISO ahora.

## 6. Lunes
`radar_resumenes/{fecha}` = `{semana, texto}`: en 6-10 líneas, qué títulos, miniaturas y formatos se repitieron en la semana, qué votó con 👍 y 3 ideas concretas para esta semana.

## 7. Cerrar
3 líneas: videos revisados, referencias cargadas, errores. Nunca inventes vistas, medianas ni multiplicadores: salen del motor.
