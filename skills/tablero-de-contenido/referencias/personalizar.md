# Personalizar el tablero

Todo lo visual sale del documento `config/tablero`; el HTML no se toca. El usuario puede cambiarlo solo desde la barra lateral › **Personalizar el tablero**, o pedírtelo.

## Secciones
`config/tablero.secciones` es la lista de secciones visibles. Ideas y Contenido corto están siempre.
- Sacar YouTube: quitar `"youtube"`. También desaparecen los canales YouTube y Short de los formularios y del banco de ideas.
- Sacar el Radar: quitar `"radar"`. Si había una tarea programada del Radar, ofrecé pausarla.
- Sacar Anuncios: quitar `"anuncios"`. Ídem con la tarea de anuncios.
- Volver a sumarla: agregarla. Lo que estaba cargado vuelve a aparecer: ocultar no borra.

Escribí con `ArtifactData update` sobre `config/tablero` (leelo antes para tener su `version`).

## Nombre y marca
`nombre` (título de la barra lateral), `subtitulo` (debajo, normalmente el @), `iniciales` (hasta 3 letras del logo). En Anuncios: `cuentaAds` (nombre de la cuenta publicitaria) y `moneda` (por ejemplo «pesos»).

## Textos de «se actualiza solo»
`autoInstagram`, `autoRadar`, `autoAnuncios`: texto corto con el horario, por ejemplo «todos los días a las 9:30» o «los lunes». Se muestran al pie de la barra lateral. Actualizalos cada vez que crees o cambies una tarea programada.

## Ángulos y formatos
- `catalogo/angulos.items`: `{id, nombre, familia, funcion: "Atracción"|"Conversión", estado: "sin testear"|"funciona"|"no funciona", nota}`. El usuario cambia el estado desde «Ángulos y formatos». Para sumar o renombrar, reescribí `items` completo con `if_version`.
- `catalogo/formatos.items`: `{id, nombre, canal: reel|carrusel|historia|youtube|short|anuncio, trabajo, activo}`. `activo: true` lo marca con ★ como formato en uso.
- No cambies el `id` de un ángulo o formato que ya usan piezas: las piezas lo guardan.

## La ficha del negocio
`config/contexto.texto`. Si cambia algo del negocio (nueva sucursal, nuevo público, otro objetivo), actualizala: los diagnósticos y el Radar la leen siempre.

## Lo que no se personaliza
Colores y tipografía son fijos (hay modo claro y oscuro automático). Si el usuario pide cambiar el diseño, explicale que el tablero se actualiza con nuevas versiones del kit y que un cambio a mano se perdería.
