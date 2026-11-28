# Corrida de anuncios (Meta Ads)

Para cada tablero del registro con `meta`. HOY = fecha local. SKILL = `~/.claude/skills/tablero-de-contenido`. Solo lectura sobre Meta.

## 1. Leer el tablero
`ArtifactData list` de `piezas` con `out_dir` (`<tmp>/db`) y `versiones.json` = `{id: version}`. Leé también `config/contexto` y el último informe de anuncios (`informes` con `area: "anuncios"`).

## 2. Traer los anuncios
`ads_get_ad_entities` con la cuenta (`adAccountId`), nivel **anuncio** (`ad`), `date_preset: "maximum"` (todo el historial; en las corridas semanales alcanza con `last_90d` si la cuenta tiene mucho volumen), y estos campos: nombre, campaña, conjunto, fecha de creación, estado, `amount_spent`, `impressions`, `reach`, `frequency`, `cpm`, `ctr`, `results`, `cost_per_result`, `video_thruplay_watched_actions`, `video_avg_time_watched_actions`. Paginá hasta el final y guardá cada página tal cual en `<tmp>/ads-1.json`, `ads-2.json`…
(Leé el esquema de la herramienta para los nombres exactos de los parámetros.)

## 3. Calcular
```bash
python3 SKILL/scripts/anuncios.py --ads "<tmp>/ads-*.json" --piezas <tmp>/db/piezas --versiones <tmp>/versiones.json \
  --cuenta "<nombre de la cuenta>" --hoy HOY --salida <tmp>/out
```
Sale `escrituras.json` (anuncios nuevos como piezas `ad-<id>` con `canal: "anuncio"`, y updates de métricas de los que ya estaban) y `resumen.json` (promedio por objetivo, veredictos, mejores, peores y totales por campaña).

## 4. Lectura (lo que hace que sirva)
- **Ángulo y gancho**: para los anuncios nuevos con gasto relevante, completá `anguloAd` (el ángulo en palabras, o el id del catálogo si encaja) y `gancho` (la primera frase, si se puede ver en el nombre o en la vista previa `ads_get_ad_preview`). Si no se ve, dejalo vacío: no inventes.
- **Diagnóstico**: el script deja uno base con números. Reescribilo en los ganadores y perdedores con más gasto: primero el número que decide, después la causa observable (ángulo, público, formato, frecuencia, CTR) y qué hacer.
- **Informe** `informes/anuncios-<HOY>` con `area: "anuncios"`: `{titulo, resumen (3 frases), estadoPauta (si hay anuncios activos o no), numeros {inversion, resultados por objetivo, costo promedio}, funciono [], noFunciono [], recomendaciones [máx. 3], faltan [], pruebas {<nombre de campaña>: {que: "qué se probó", conclusion: "qué pasó"}}}`. `pruebas` llena la pestaña «Lo que se probó»: una entrada por campaña con gasto.
- Si no hay ventas cargadas, decilo: el veredicto mide costo, no calidad.

## 5. Escribir y cerrar
`ArtifactData batch` (≤ 50, `file_path`, `if_version`). En `config/tablero`, si cambió, `cuentaAds` y `moneda`. Cerrá con: anuncios leídos, nuevos, el mejor y el peor por costo, y la recomendación principal.

## Referencias de la competencia
La pestaña «Referencias» lee `anuncios_refs/{id}`: `{anunciante, url, tipo (competidor, referente, Link tuyo), promesa (qué promete), embudo (adónde lleva: WhatsApp, formulario, web), pautaActiva (cuántos anuncios activos tiene), lectura (qué hace bien o mal), paraVos (qué conviene llevarse a este negocio), relevado (fecha), estado, nota, agregado}`. El usuario puede pegar links desde el tablero (quedan `estado: "pendiente"`). Cuando los revises (por ejemplo con la Biblioteca de anuncios de Meta, `ads_library_search`), completá esos campos y pasá `estado` a `"revisada"`. Para arrancar, proponé 3 a 5 competidores o referentes del rubro de la ficha y relevalos.
