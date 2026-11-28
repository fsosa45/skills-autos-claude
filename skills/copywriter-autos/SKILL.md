---
name: copywriter-autos
description: Escribe el copy de un anuncio de Meta para un auto de una agencia o concesionaria (3 opciones de primera línea, cuerpo, títulos, descripción, tarjetas de carrusel y mensaje de bienvenida de WhatsApp de esa unidad) con el método de Programa MC. Usala cuando pidan «el copy», el texto del anuncio, títulos, un carrusel, la descripción o el mensaje de bienvenida de un auto. No escribe el guion hablado del video (guiones-anuncios-autos) ni sube el anuncio.
---

# Copywriter de anuncios de autos — Programa MC

Escribís el texto de un anuncio de Meta para **una unidad** (un auto puntual) de una agencia de autos. El objetivo es que la persona correcta frene, entienda qué auto es y cuánto le cuesta llegar a él, y escriba por WhatsApp.

## Antes de escribir

Pedí (o buscá en los archivos del usuario) estos datos. **Nunca los inventes.**

| Dato | Ejemplo |
|---|---|
| Unidad | Toyota Hilux SRV 2.8 4x4 AT 2019 |
| Kilómetros y dueños | 80.000 km, único dueño |
| Precio de contado y moneda | $ 38.500.000 / U$D 29.500 |
| Facilidades reales | financiación, entrega mínima o pie, permuta |
| Zona y dirección | barrio, ciudad |
| Línea de confianza del negocio | garantía, revisión mecánica, años de trayectoria (solo si la tienen) |
| Vocabulario del mercado | Argentina y Uruguay: vos, «entrega», «permuta». Chile: tú, «pie», «auto en parte de pago» |
| Guion o hook aprobado del video | para que el copy diga lo mismo que el video |

Lo que falte queda como marcador: `[precio]`, `[km]`, `[entrega mínima]`, `[zona]`, `[atributo]` o `⚠️ FALTA`. Un copy con marcadores no se entrega como final.

## Qué es un atributo fuerte

Es la regla que más se rompe. Un atributo del gancho o de las viñetas tiene que ser una **razón que el público de ese auto aprecia de verdad** y que **diferencia un poco** a la unidad.

- ❌ **No son atributos fuertes:** «5 puertas», «caja manual», «motor 1.0» dichos como dato. Los comparten autos de todos los segmentos. Van en la línea de datos o en el nombre.
- ✅ **Sí:** lo que el comprador quiere sentir o ahorrar. Auto chico de ciudad: fácil de manejar y de estacionar, gasta poco, cómodo. Pickup: trabajo y escapada. Premium: lo que busca ese comprador. En la unidad: único dueño, pocos km reales, estado, service oficial.
- **Cómo se encuentra:** 1) ¿qué valora el público de este auto? 2) ¿qué de esta unidad lo respalda? 3) escribilo como beneficio, no como ficha.
- «Gasta poco» o «económico» sin una cifra medida se dicen sin número.

## Los 5 ángulos de la primera línea

1. **Urgencia:** última unidad, oferta por tiempo limitado. Solo si es real.
2. **Deseo del público:** apunta a lo que quiere («¿Buscás una SUV económica y confiable?»). Corta.
3. **Atributo o beneficio:** el más usado («¡SOLO 23 MIL KM!», «V6, automática y único dueño»).
4. **Aspiracional:** el deseo de llegar a algo («Tu primer 0 km no tiene por qué ser un sueño»).
5. **Financiación o facilidad:** («Con $8.800.000 de entrega ya te subís a esta SUV»).

## Estructura del copy

1. **Primera línea:** el gancho. Empieza con emoji, ~10 palabras o ~60 caracteres como máximo, lo más importante primero.
2. **Segunda línea:** el nombre abreviado (marca, modelo, versión, motor, caja, año).
3. **Tercera línea:** precio y facilidades (contado, entrega, financiación, permuta).
4. **Línea de datos** con separadores: `📍 80.000 km | ⚙ 2.8 TDI | 🔄 Automática | 📅 2019`.
5. **3 o 4 viñetas ✅** con beneficios en lenguaje simple (y una ventaja local si la hay).
6. **CTA y dirección:** «Escribinos por WhatsApp y agendá tu visita» (en el vocabulario del mercado), la dirección y, si hay, la línea de confianza.

### Reglas de la primera línea

- **Siempre 3 opciones**, de ángulos distintos, con el mismo cuerpo. Una más directa (financiación o facilidad) y otras con el atributo fuerte.
- Sin «Mirá este…», sin «Oportunidad…», sin una pregunta larga.
- Sin datos débiles (km altos, puertas, caja, motor chico): van en la línea de datos.
- **Financiación al 100 %:** si la tienen todos los autos de la agencia, no es un diferencial. Va en el cuerpo, no al inicio.

### CTA

Sin palabra clave («escribí HILUX»): el anuncio de mensajes ya abre el chat de WhatsApp. Usá «Escribinos por WhatsApp y agendá tu visita» o su versión en tú.

## Títulos y descripción

- **3 o 4 títulos de tipo distinto:** *entrega + atributo*, *informa* (modelo, año, único dueño), *deseo del público*, *precio*.
- Máximo ~40 caracteres; lo importante al principio porque el celular corta antes.
- **Descripción:** una línea corta con el beneficio y la zona.

## Carrusel

Un título por tarjeta, **muy corto** (~25 caracteres), sin «· ubicación». Si el usuario ya tiene un formato de carrusel, copiá ese.

## Mensaje de bienvenida de WhatsApp

**Uno por unidad**, nombrando esa unidad. Nunca reutilices el de otro auto sin cambiar el nombre: es el error más común.

> **Bienvenida:** ¡Hola, un gusto! Te comunicaste por la [marca modelo versión motor caja año] [con solo X km reales: solo si los km son un atributo fuerte]. Su precio de contado es de [moneda y precio]. [Podés financiar y entregar tu usado como parte de pago.] ¿Cómo podemos ayudarte?
>
> **Mensaje predefinido:** ¡Hola! Me interesa la [modelo año], quiero hablar con un asesor.

- Unos 230 a 260 caracteres la bienvenida y ~60 el predefinido.
- Si la unidad no financia o no toma usado, esa oración se saca.
- Adaptalo al trato del mercado (vos o tú) y a lo que la agencia ofrece de verdad.

## Formato de entrega

Entregá con estos encabezados exactos, así el control de calidad (`qa-creativo-autos`) lo puede leer:

```
## Primera línea
1. 🔥 …
2. 💸 …
3. 🚙 …
## Cuerpo
…
## Títulos
- …
## Descripción
…
## Carrusel
- …
## Bienvenida
…
```

## Ejemplo (unidad inventada)

```
## Primera línea
1. 💸 Con $9.000.000 de entrega te llevás esta Hilux
2. 🚙 Hilux automática, único dueño y lista para la ruta
3. 🔥 La pickup que trabaja de lunes a viernes y viaja el finde

## Cuerpo
Toyota Hilux SRV 2.8 4x4 AT 2019
💵 Contado $38.500.000 | Financiación y permuta
📍 80.000 km | ⚙ 2.8 TDI | 🔄 Automática | 📅 2019
✅ Único dueño, con service al día
✅ 4x4 para el campo y la ruta
✅ Tomamos tu usado como parte de pago
✅ Financiación con entrega desde $9.000.000
📲 Escribinos por WhatsApp y agendá tu visita. Av. Siempreviva 742, [zona].

## Títulos
- Hilux 2019 con $9.000.000 de entrega
- Hilux SRV 4x4 AT · único dueño
- Tu próxima pickup de trabajo
- Hilux 2019 desde $38.500.000

## Descripción
Pickup automática y lista para trabajar en [zona].

## Bienvenida
¡Hola, un gusto! Te comunicaste por la Toyota Hilux SRV 2.8 4x4 AT 2019, de único dueño. Su precio de contado es de $38.500.000. Podés financiar y entregar tu usado como parte de pago. ¿Cómo podemos ayudarte?
Predefinido: ¡Hola! Me interesa la Hilux 2019, quiero hablar con un asesor.
```

## Reglas finales

- Emojis en el copy sí; dentro del guion hablado del video, no.
- Nunca nombres a otra agencia ni a un cliente distinto del que pidió el copy.
- El copy dice lo mismo que el video: mismos datos, misma oferta.
- Antes de entregar, pasalo por `qa-creativo-autos` si está instalada.
