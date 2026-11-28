# Cómo queda todo guardado en el cerebro

El cerebro es la carpeta de Obsidian donde Claude guarda lo que aprende del negocio (el del
módulo «Cerebro con Claude»: `CLAUDE.md` + `RAW/` + `wiki/`). Que la edición viva ahí es lo que
hace que Claude aprenda **para siempre**: un chat se termina, el cerebro no.

## 1. Encontrar el cerebro
Buscá, desde la carpeta de trabajo hacia arriba y en carpetas hermanas, un `CLAUDE.md` con una
carpeta `wiki/` al lado. Si lo encontrás, leé su `CLAUDE.md` y respetá sus reglas (nombres de
archivo, índice, registro): esas reglas mandan sobre las de esta guía.

**Si no hay cerebro**, no frenes la edición: guardá todo en una carpeta `estilos/` dentro del
proyecto de edición y sumá una línea al `CLAUDE.md` del proyecto («Los estilos de cada marca
están en `estilos/`; leelos antes de editar»). Al final, recomendale armar el cerebro para
tener todo en un solo lugar.

## 2. Qué se guarda y dónde

| Qué | Dónde | Cuándo |
|---|---|---|
| La referencia (el video) | `RAW/` → después de procesarla, `RAW/_procesado/AAAA-MM-DD ref <marca> <tema>.mp4` | Cuando la pasa |
| El análisis de la referencia | `RAW/_procesado/AAAA-MM-DD ref <marca> <tema> - analisis/` (cuadros, hoja, transcripción) | Al desarmarla |
| **El estilo de la marca** | Una página por marca: `wiki/clientes/<codigo>/<codigo>-estilo-de-videos.md` (cliente) o `wiki/mi-agencia/estilo-de-videos.md` (marca personal) | Con el OK de la receta, y cada vez que llega una regla nueva |
| Reglas que valen para todas las marcas | Página general de estilo del usuario (`wiki/mi-agencia/reglas-de-edicion.md`) | Cuando una corrección no depende de la marca |
| Cada video editado | Fila en la tabla «Videos hechos» de la página de estilo | Al entregar y al aprobarse |
| Dónde está el proyecto | En la página de estilo («Dónde está armado») | La primera vez |

Si el cerebro tiene `index.md` y `log.md`, sumá la página nueva al índice y una línea al
registro, como cualquier otra operación.

## 3. La página de estilo de una marca

```markdown
---
tipo: estilo
cliente: <codigo o mi-agencia>
estado: borrador | aprobado (fecha)
fuente: <referencia y pedido>
actualizado: AAAA-MM-DD
---

# <Marca> — cómo se editan sus videos

**Pedido del dueño:** la frase textual («simples, sin demasiados efectos, pero prolijos»).

## La referencia
Qué video es, dónde está el análisis, y la tabla de la receta (hook, subtítulos, datos,
imagen, sonido, cierre).

## La receta (lo que se aplica en cada video)
Formato, letra, colores (con código), hook, subtítulos, cajas, cámara, sonido, cierre.

## Reglas aprendidas (correcciones)
- AAAA-MM-DD — <regla>. **Por qué:** <lo que dijo, textual si se puede>.

## Lo que no va
Lo que se probó y no gustó (para no volver a proponerlo).

## Dónde está armado
Carpeta del proyecto, cómo se agrega un video nuevo, qué archivo cambia cada cosa.

## Videos hechos
| Fecha | Video | Duración | Estado (editado · aprobado · publicado) |

## Huecos
- ⚠️ Lo que falta confirmar (la tipografía que iba a pasar, el color exacto).
```

## 4. Cómo escribir una regla para que sirva
- **Con el porqué**: «Nada de zoom distinto en cortes seguidos de la misma toma, porque "queda
  poco orgánico" (2026-10-18)» sirve; «zoom: no» no sirve.
- **Con las palabras del usuario**, entre comillas, cuando las hay.
- **Separando lo de esta marca de lo general**: una regla de la marca personal (violeta,
  palabra por palabra) aplicada a un cliente puede ser justo lo que el cliente no quiere.
- **Lo pendiente marcado**: si probaste algo nuevo (una música, una letra) y todavía no dio su
  opinión, anotalo como pendiente para preguntar en el próximo video.

Al cerrar cada edición o corrección, decí en una línea qué quedó guardado y dónde.
