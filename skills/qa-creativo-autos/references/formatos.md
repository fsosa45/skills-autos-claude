# Formatos que lee el linter

Quien escribe hooks, guiones y copys los entrega en estos formatos para que `lint.py` los pueda leer. El linter se corre sobre un archivo con el bloque o sobre una página que lo contenga.

## Hooks (`lint.py hooks`)

Una línea por hook, con número, ángulo y texto entre comillas:

```
H1 · Financiación · "Con [entrega mínima] te llevás este Chevrolet Onix LTZ"
H2 · Producto · "Espacioso y cómodo para toda la familia"
H7 · Polémica · "Este auto es aburrido, y por eso lo compra tanta gente"
H10 · Localización · "Si sos de [zona] y buscás un auto cómodo, este Onix es para vos"
```

Ángulos reconocidos: Financiación (u Oportunidad o Diferencial), Producto, Polémica o Curiosidad, Localización. La tanda completa es de 11: 3 · 3 · 3 · 2.

## Guion final para el cliente (`lint.py guion`)

Solo lo hablado, entre comillas. El puente va **pegado al hook**, dentro de las mismas comillas. Las «Tomas» pueden quedar. Sin «Pantalla:», «Se ve», «Puente:», «Dice:» ni duración. Sin palabra clave en el CTA (salvo contenido de tu propia marca: `--propio`).

```
## Guion · Chevrolet Onix LTZ · Automotora Ejemplo
**Hook A (H2):** "Espacioso y cómodo para toda la familia. Y lo mejor es lo que cuesta mantenerlo."
**Desarrollo:** "…" · Tomas: recorrido por el interior
**Financiación:** "…" · Tomas: …
**CTA:** "Escribinos por WhatsApp y agendá tu visita." · Tomas: …
```

## Copy del anuncio (`lint.py copy`)

Encabezados `##` con estos nombres exactos. Las listas pueden ser numeradas o con guiones.

```
## Primera línea
1. 🚗 Onix 2023: fácil de estacionar y gasta poco
2. 💸 Llevátelo con tu usado, sin vueltas
3. 🔥 El auto chico que todos terminan queriendo
## Cuerpo
(2ª línea: nombre abreviado; 3ª: precio y facilidades; línea de datos; viñetas ✅; CTA y dirección)
## Títulos
- …
## Descripción
…
## Carrusel
- (un título por tarjeta, muy corto)
## Bienvenida
(mensaje de WhatsApp de esta unidad)
```

Marcadores permitidos mientras falte un dato: `[entrega mínima]`, `[zona]`, `[atributo]`, `[precio]`. Salen como INFO y el copy no se entrega como final hasta resolverlos.

## Lo que comprueba el linter

| Regla | Control |
|---|---|
| Copy·1 | 3 opciones de primera línea, de ángulos distintos |
| Copy·1b | cada una empieza con emoji, ≤ ~60 caracteres y ~10 palabras (error desde 80), sin «Mirá este…» ni pregunta larga, sin dato débil |
| Copy·2 | la financiación al 100 % no va al inicio |
| Copy·3 | CTA sin palabra clave: «Escribinos por WhatsApp y agendá tu visita» |
| Copy·5 | 3 o 4 títulos, ≤ ~40 caracteres |
| Copy·6 | tarjetas de carrusel muy cortas, sin «· ubicación» |
| Copy·7 | la bienvenida nombra la unidad y no el nombre de otra unidad de la misma agencia |
| Guiones·1 | tanda de 11 hooks (3 · 3 · 3 · 2) |
| Guiones·2 | la polémica no va por km, mantenciones ni único dueño |
| Guiones·3 | puertas, caja y motor chico no son atributo fuerte |
| Guiones·4 | los hooks de localización siguen «Si sos de [zona]…» |
| Guiones·6 | una cifra de entrega se confirma con lo que pasó la agencia |
| Guiones·7 | el guion dura entre ~15 y ~45 segundos hablados |
| Guiones·8 | el guion final es solo lo hablado: sin etiquetas ni duración |
| Otros nombres | no aparece ningún nombre de `--evitar` |

## Lo que el linter NO puede comprobar

Si un atributo es fuerte de verdad, si un dato del modelo es cierto, si la polémica es del modelo, si el precio es el correcto. Esas revisiones quedan en el modo TEXTO de `SKILL.md`.
