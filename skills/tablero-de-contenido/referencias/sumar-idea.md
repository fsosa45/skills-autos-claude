# Sumar una idea (o una pieza) desde cualquier chat

Cuando en una conversación aparece una idea de contenido o de anuncio —la pida el usuario («anotá esto», «sumalo al banco de ideas») o salga trabajando—, va al banco de ideas del tablero que corresponde. Lo difícil no es escribirla: es **elegir bien el tablero**. Esta guía evita que una idea de un cliente termine en el tablero de otro.

## 1. ¿De qué tablero es? (en este orden, y parás en el primero que decide)
Leé `~/.tablero-contenido/tableros.json`. Cada tablero tiene `id`, `nombre` y `alias` (las formas en que el usuario lo nombra).

1. **El mensaje nombra al cliente** (por su nombre, un alias, su usuario de Instagram o una unidad puntual que solo tiene él: modelo con año, precio o patente; un modelo suelto como «Hilux» **no** alcanza) → ese tablero.
2. **El chat es de un solo cliente**: todo lo que se trabajó en esta conversación es de ese cliente (sus archivos, su carpeta, sus anuncios) y no se habló de otro → ese tablero, **diciéndolo en la respuesta**.
3. **Es del propio negocio del usuario** (su marca, sus reels, su canal) → el tablero con `"tipo": "propio"`.
4. **Cualquier otra situación → preguntá antes de escribir.** Por ejemplo: se habló de dos clientes, la idea sirve para varios, el chat no tiene cliente claro, o el nombre no está en el registro. Preguntá con opciones (los nombres de los tableros más probables + «Otro»). Si la idea sirve para varios, ofrecé cargarla en cada uno.

Nunca adivines por parecido («habla de una Hilux, debe ser de…»). Una pregunta cuesta un segundo; una idea en el tablero equivocado se pierde o, peor, la ve otro cliente.

Si el cliente no tiene tablero: decilo y ofrecé crearlo (`instalar.md`). Mientras tanto, no la cargues en otro.

## 2. Comprobar antes de escribir
- `ArtifactData get` de `config/tablero` en la URL elegida y verificá que `clienteId` sea el `id` del registro (o, si no tiene `clienteId`, que `nombre` coincida). **Si no coincide, no escribas**: avisá que el registro y el tablero no concuerdan.
- Fijate en `piezas` si ya existe una idea casi igual (mismo título o misma unidad y ángulo). Si existe, actualizala en vez de duplicarla.

## 3. Escribir la idea
Una pieza nueva va con un `ArtifactData set` (sin `if_version`); varias juntas, en un `batch`. En `piezas/<id nuevo>` (por ejemplo `idea-<AAAAMMDD>-<palabra>`):
- `titulo` (una línea, concreta), `estado: "Idea"`, `canal` (`reel`, `carrusel`, `historia`, `youtube`, `short` o `anuncio`), `prioridad` (`Media` si no se dijo),
- `angulo` y `formato` (ids del catálogo de **ese** tablero; si uno encaja aunque sea a medias, usalo y anotá «propuesto por Claude: confirmar» en `observaciones`; si ninguno encaja, dejalo vacío y proponé uno nuevo ahí),
- `gancho` si lo hay, `observaciones` con la idea en 2-5 líneas y el contexto («Salió en el chat del 21/11 sobre el Cruze: …»),
- `origen: "chat"`, `creado` y `actualizado`: HOY.

## 4. Confirmar en la respuesta, siempre
Una línea: **«La sumé al banco de ideas de <Nombre>»** con el link del tablero (el link `…#ideas-banco` abre directo en el banco). Así, si el destino no era ese, el usuario lo ve en el momento. Si pide moverla: copiala al tablero correcto y borrala del otro (con su `if_version`).

## Las piezas que se trabajan (no solo ideas)
Lo mismo vale cuando se arma un guion, un reel o un anuncio para un cliente: la pieza se carga o se actualiza en **su** tablero en el mismo turno, con el mismo orden para decidir de quién es.
