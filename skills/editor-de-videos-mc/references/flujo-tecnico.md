# Flujo técnico de la edición con código

Herramientas: **Node** (para Remotion), **ffmpeg** (cortes, audio, cuadros), **whisper.cpp**
(transcripción local con tiempo por palabra) y **Remotion** (`npx create-video@latest`), todo
gratis. Remotion es gratis para personas, empresas de hasta 3 empleados y organizaciones sin
fines de lucro; si la empresa del usuario es más grande, necesita licencia. Ante una duda de
Remotion, comprobalo en la documentación oficial (remotion.dev/docs) antes de inventar.

## Índice
1. Preparar el proyecto
2. Analizar una referencia
3. Transcribir
4. Cortar
5. Encuadrar
6. Textos, subtítulos y animaciones
7. Música y sonido
8. Revisar y renderizar
9. Trampas que ya pasaron

---

## 1. Preparar el proyecto
- Comprobá `node -v`, `ffmpeg -version` y whisper.cpp (`whisper-cli` + modelo `ggml-medium.bin`).
  Si falta algo, explicá cómo instalarlo en su sistema y esperá. Nunca pidas la contraseña:
  si un paso la necesita, que lo corra él.
- **Un proyecto por cliente** (o por marca), no uno por video: cada video nuevo es una
  carpeta/archivo más dentro del mismo proyecto, con su guion de tomas y textos. Así el
  diseño aprobado se reutiliza y solo cambian textos y tomas.
- No copies los crudos dentro del proyecto si son pesados: enlazalos. Los originales no se
  duplican ni se mueven si están en la carpeta de fuente del cliente.
- Mirá el espacio libre en disco antes de empezar (un render puede necesitar varios GB).

## 2. Analizar una referencia
```bash
# un cuadro por segundo, achicado (alcanza para leer los textos)
ffmpeg -i referencia.mp4 -vf "fps=1,scale=-2:540" cuadros/s%04d.jpg
# hoja de contacto: 24 cuadros en una imagen
ffmpeg -framerate 1 -pattern_type glob -i 'cuadros/s*.jpg' -vf "scale=-2:360,tile=8x3:padding=4" -frames:v 1 hoja-0.jpg
```
Transcribí la referencia igual que un crudo. Mirá los primeros 3 segundos, los cambios de plano
y cada texto en pantalla; de ahí sale la receta (tabla del SKILL.md). Guardá el análisis junto a
la referencia (ver `cerebro.md`).

## 3. Transcribir
- whisper.cpp en local, modelo medium, idioma del video, con tiempo por palabra.
- Corregí nombres propios, marcas y modismos («la mayoría», «Automotora Sur») y mostrá el texto.
- whisper **alarga las últimas palabras sobre el silencio**: si el final no cierra, transcribí
  solo ese tramo.
- whisper **completa palabras a medio decir y junta repeticiones** (escribe «se vieron» aunque
  se dijo «vieron… se vieron»): no alcanza con leer la transcripción para encontrar arranques
  en falso. En toda frase con una pausa interna, o que dura más de lo que su texto justifica,
  analizá el audio hasta cada mini-pausa (silencios de 30 ms) antes de cortar.
- Los tiempos de whisper se pueden correr hasta 1 s: para ubicar frases en voces en off,
  usá `silencedetect` de ffmpeg.

## 4. Cortar
- Silencios de más de 0,3 s fuera, dejando 0,1 s de aire. Tomas repetidas fuera (queda la mejor).
- **Nunca cortar dentro de una palabra.** Revisá los finales («estrategia» comida a la mitad es
  el error más visible).
- Sin dos formas seguidas de decir lo mismo: si dice la idea dos veces, queda una.
- Voz: filtro de graves, compresión suave, sacar ruido. Si hay tomas grabadas lejos del
  micrófono, emparejá el volumen trozo por trozo.
- Decí cuánto duraba el crudo y cuánto dura el corte.

## 5. Encuadrar
- 1080×1920 a 30 fps. Si se grabó en horizontal, recortá siguiendo la cara.
- Detectá los ojos cada 0,2 s (en Mac con Vision de Apple; en Windows/Linux con MediaPipe) y
  seguí la cara con movimiento suave. En planos lejanos, detectá el cuerpo.
- Zoom distinto en cada cambio de toma; en cortes seguidos dentro de la misma toma, mismo
  encuadre y un solo acercamiento lento.
- **Los MOV del iPhone pueden venir girados** (ffmpeg dice 3840×2160 pero son verticales):
  revisá la rotación antes de mirar fotogramas con una escala fija, o se ven aplastados.

## 6. Textos, subtítulos y animaciones
- Subtítulos con los tiempos de cada palabra: aparecen justo cuando se dicen. Nunca dejar una
  frase cortada entre pantallas.
- **Plan de animaciones antes de programarlas**: tabla frase → qué aparece → en qué palabra.
  Esperá el OK.
- Ninguna animación tapa la cara ni cae en las zonas de Instagram (arriba hasta 250 px, abajo
  desde 1500 px, derecha desde 920 px).
- Las piezas que se repiten (hook, caja de datos, pantalla final) se escriben una vez como
  componentes y se reutilizan en todos los videos de la marca.

## 7. Música y sonido
- Por defecto, música y efectos **generados con código** (sin bancos ni derechos): base a
  ~15-20 LU por debajo de la voz, entrada y salida suaves. Efectos sutiles, uno por animación.
- Si el usuario pasa temas propios, mezclalos debajo de la voz y sacá también una versión sin
  música.
- Ojo con lo «infantil»: acordes alegres con notas agudas tipo campanita y palmas suenan
  infantiles. Para algo adulto: más grave, menos melodía aguda.
- La mezcla final a −14 LUFS con tope de picos. Si la música es nueva para esa marca, que la
  escuche antes de cerrar.

## 8. Revisar y renderizar
- Antes de renderizar todo, sacá una **hoja de fotogramas** de cada momento clave (hook, cada
  animación, cada plano de apoyo, cierre) y mirala: cara libre, textos legibles, nada cortado,
  logos y carteles enteros.
- Renderizá con concurrencia moderada (`--concurrency=4`) para no quedarte sin memoria.
- **Después de cada render, borrá los temporales de Remotion** (`remotion-webpack-bundle-*` en
  la carpeta temporal): cada armado copia toda la carpeta `public/` y en una decena de pruebas
  llena el disco.
- En una corrección, renderizá y revisá solo los tramos que cambian.

## 9. Trampas que ya pasaron
- **HEVC (.mov del iPhone)**: el reproductor de Google Drive muchas veces no lo abre. Para
  compartir, convertí a MP4 H.264.
- **`OffthreadVideo` de Remotion oscurece un poco el video**: no mezcles tramos que pasaron por
  Remotion con tramos originales en el mismo video, se nota el salto de color. En videos
  largos donde solo cambian algunos tramos, renderizá en Remotion solo la capa transparente de
  textos y componela sobre el original con ffmpeg.
- **Concatenar mp4 directo** puede dar la duración doble: pasá por MPEG-TS o por el demuxer
  `concat` con archivos ya codificados igual.
- **Datos que no coinciden**: el odómetro de la toma vs. la ficha, el precio dicho vs. el
  escrito. Avisá en vez de elegir uno en silencio.
- **Marcas ajenas en el material**: pisos, carteles o marcos de patente de otra agencia en las
  tomas. Usá otra toma.
