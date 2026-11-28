# Instalar un tablero

Sirve para el primer tablero y para cada tablero nuevo (por ejemplo, uno por cliente de una agencia). Tarda unos 15 minutos. Hacé los pasos en orden y no avances si uno falla.

## 1. La ficha del negocio (entrevista corta)
Preguntá de a pocas preguntas, con opciones cuando se pueda. Si es una agencia que instala el tablero de un cliente, las respuestas son **del cliente**.

1. Nombre del negocio y usuario de Instagram (sin @).
2. Qué vende, a quién, dónde (zona) y a qué precio aproximado.
3. Sus 2 o 3 tipos de cliente (por ejemplo: «primer auto, joven, quiere financiación», «familia que cambia por un SUV»).
4. Qué lo diferencia de la competencia (en sus palabras).
5. Qué tiene que lograr el contenido: mensajes por WhatsApp, visitas al local, ventas, seguidores.
6. La palabra que suele pedir en los comentarios («comentá AUTO»), si usa una.
7. Tono: cómo habla (formal, canchero, técnico) y qué no quiere decir nunca.
8. Qué secciones quiere: ¿tiene canal de YouTube? ¿Pauta en Meta? ¿Quiere el Radar para sacar ideas de otros canales?
9. Para el Radar (si lo quiere): su nicho, 2 o 3 nichos vecinos que le sirven, y 3 a 10 canales que admira.

Escribí la ficha como texto corrido de 15 a 30 líneas, con un título por bloque (Negocio · Público · Diferencial · Objetivo · Tono · Radar). Mostrásela y corregí lo que diga.

## 2. Publicar el tablero
- Copiá `assets/tablero.html` a una carpeta del usuario: `~/.tablero-contenido/<slug-del-negocio>/tablero.html`. Cambiá solo la línea `<title>Tablero de contenido</title>` por `<title>Tablero · <Nombre></title>`.
- Publicalo con la herramienta `Artifact` (acción publish) usando ese archivo, con:
  - `capabilities`: `{"db": {}, "user": {}}` (sin esto el tablero no puede guardar nada),
  - `icon`: `"board"`,
  - `description`: «Tablero de contenido de <Nombre>: ideas, reels, anuncios y referencias».
- Guardá la URL que devuelve. Es privada: solo la ve el dueño de la cuenta. Si una agencia quiere que su cliente lo vea, lo comparte desde el menú «Compartir» del tablero.

## 3. Cargar la base inicial (un solo `ArtifactData` batch)
| Documento | Contenido |
|---|---|
| `config/tablero` | `{clienteId (el id del registro), nombre, subtitulo: "@usuario", iniciales (2 letras), secciones: ["ideas","corto", …las opcionales que eligió: "radar","youtube","anuncios"], cuentaAds, moneda, autoInstagram: "", autoRadar: "", autoAnuncios: "", instalado: HOY}` |
| `config/contexto` | `{texto: <la ficha>, actualizado: HOY}` |
| `catalogo/angulos` | Los ángulos de `assets/semilla/angulos.json` **adaptados al negocio** (ver abajo) |
| `catalogo/formatos` | `assets/semilla/formatos.json`, quitando los de canales que no usa y ajustando nombres |
| `config/analisis` | `{ultimaLectura: ""}` |

**Ángulos:** reescribí cada nombre de la semilla con el negocio real (reemplazá los corchetes). Por ejemplo, para una agencia de autos: «P1 · El error que comete la mayoría al comprar su primer usado», «C2 · Unidad concreta con precio, km y financiación». Entre 10 y 16 ángulos. Mantené `id`, `familia` y `funcion` (Atracción o Conversión), y `estado: "sin testear"`. Mostrale la lista y ajustá lo que pida.

## 4. Registro local y lista de tableros
- Agregá el tablero a `~/.tablero-contenido/tableros.json` (crealo si no existe) con `id`, `nombre`, `tipo` (`propio` para el negocio del usuario, `cliente` para los demás), `alias` y `url`. Los datos de Instagram, Meta y Radar se completan al conectar cada uno.
- Si es un tablero de cliente y existe un tablero `propio`: sumalo a `config/tableros` del propio (`{items: [{nombre, url, sub}]}`, ordenados por nombre) para que aparezca en su barra lateral. Nunca pongas esa lista en un tablero de cliente.

## 5. Verificar
- `ArtifactData list` de `config` y de `catalogo`: tienen que estar los documentos del paso 3.
- Pedile al usuario que abra la URL. Tiene que ver su nombre en la barra lateral y solo las secciones que eligió.

## 6. Conectar y programar
Seguí, en este orden, solo lo que eligió:
1. `conectar-instagram.md` (siempre)
2. `conectar-meta-ads.md` (si quiere Anuncios)
3. `conectar-youtube.md` (si quiere el Radar)
4. `corridas-automaticas.md` (al final, para que todo se actualice solo)

Cerrá con: la URL del tablero, qué quedó conectado, a qué hora se actualiza cada cosa y qué falta.
