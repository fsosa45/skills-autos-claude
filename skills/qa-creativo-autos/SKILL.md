---
name: qa-creativo-autos
description: Control de calidad de lo que una agencia de marketing le entrega a una agencia de autos antes de que salga: hooks, guiones, copys, títulos, mensajes de bienvenida de WhatsApp y videos de anuncios. Corre un linter con las reglas del método que se pueden medir, mide el video (formato, volumen, silencios, versión sin música), saca cuadros para revisar a ojo y compara los datos con la ficha de la unidad. Devuelve APROBADO o CORREGIR con la lista exacta; no corrige. Usala antes de mostrarle a un cliente cualquier guion, copy o video, o cuando pidan «revisá esto», «chequeá el copy» o «¿está listo para subir?». No analiza el rendimiento de anuncios publicados (analista-anuncios-autos).
---

# Control de calidad creativo — Programa MC

Quien escribe o edita no puede ser el único que revisa. Las mismas correcciones se repiten (primeras líneas largas, bienvenida con el nombre de otra unidad, CTA con palabra clave, guiones con «Pantalla:»). Esta skill convierte esas correcciones en controles que se corren siempre, y deja lo que no se puede medir a una revisión explícita.

**El control de calidad no corrige ni reescribe:** devuelve la lista y el autor corrige. Así se separa quien hace de quien controla.

## Archivos

| Archivo | Para qué |
|---|---|
| `scripts/lint.py` | Linter de textos: `hooks`, `guion` y `copy`. Solo usa Python 3, sin librerías extra. |
| `scripts/video_qa.py` | Control técnico de un video con ffmpeg: 9:16, audio, duración, volumen (LUFS), silencios largos, versión sin música y 4 cuadros para revisar a ojo. |
| `references/formatos.md` | El formato exacto en que tienen que venir hooks, guiones y copys para que el linter los lea. |

Se corren con `python3 -I <carpeta de la skill>/scripts/<script>.py` (agregá `--help` para ver las opciones).

## Modos

### TEXTO (hooks, guion, copy)

1. Si el texto no está en el formato de `references/formatos.md`, **no lo reescribas**: devolvelo al autor con ese pedido.
2. Corré el linter:
   - `lint.py hooks archivo.md`
   - `lint.py guion archivo.md`
   - `lint.py copy archivo.md --unidad "Toyota Hilux SRV 2019" --otras-unidades "Corolla XEi,Amarok V6"`
   - Agregá `--evitar "Agencia X,Agencia Y"` con los nombres de otras agencias o clientes que no pueden aparecer.
   - Con la bienvenida, pasá siempre `--unidad` y `--otras-unidades`: es lo que detecta que heredó el nombre de otro auto.
3. Revisá lo que el linter no puede medir y marcalo en el informe:
   - Que el **atributo fuerte** sea de verdad una razón que el público aprecia y que diferencia (no «5 puertas» ni «caja manual»).
   - Que los hooks de polémica vayan por algo **del modelo** y sean ciertos.
   - Que los **datos** (precio, año, km, entrega mínima) coincidan con la ficha de la unidad. Lo que no esté en la ficha tiene que estar como `[dato]` o `⚠️`.
   - Que se use el **vocabulario y la moneda** del mercado de la agencia.
   - Que lo dicho del modelo (equipamiento, fortalezas) tenga respaldo y no sea inventado.

### VIDEO

1. Corré `video_qa.py video.mp4 --cuadros <carpeta> --tipo anuncio`. Necesita `ffmpeg` y `ffprobe` instalados (o la variable `FFBIN` con su carpeta). Mirá los cuatro cuadros.
2. Revisión a ojo, en este orden:
   - Gancho de texto presente al inicio.
   - **La caja de datos coincide con la ficha** (modelo, año, km, precio).
   - **Carteles, teléfonos o logos de otras automotoras** en el material (carteles, felpudos, marcos de patente, ventanillas).
   - Subtítulos legibles, sin zoom digital excesivo.
   - Cierre con la pantalla final o el cierre del estilo de la agencia.
3. **La voz dice lo mismo que la ficha.** Si hay duda, transcribí el audio y compará cifras y condiciones.
4. Si la música es nueva, avisá para que alguien la escuche antes de cerrarlo.
5. Van **siempre dos versiones**: con música y sin música.

### VEREDICTO

1. Mostrá el informe: **APROBADO** (0 errores y todo lo manual revisado) o **CORREGIR** (lista de errores y avisos que importan, cada uno con la regla y dónde está).
2. Si el usuario guarda las piezas en archivos, agregá al final una sección `## QA` con fecha, veredicto y pendientes.

## Reglas

- Un hallazgo del linter es un **hecho sobre el texto**, no una opinión. Si el usuario decide ignorar un aviso, queda anotado y no se discute.
- **Ningún error pasa con «después lo vemos».** Los avisos sí pueden pasar si se dice cuáles.
- Lo de un cliente no sale hacia otro: el nombre de otra agencia es un error.
- Cuando aparece una regla nueva que se puede medir, se agrega a `references/formatos.md` y al linter.
