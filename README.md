# Skills de Claude para agencias de autos

Skills de [Claude Code](https://claude.com/claude-code) en español para agencias de autos, concesionarias y multimarcas de Latinoamérica. Son las que se usan todos los días en Programa MC para vender autos con anuncios de Meta y contenido en redes: guiones de anuncios, diagnóstico de campañas, edición de video con código y un tablero de contenido.

No hay que saber programar. Instalás la skill, le hablás a Claude como a un compañero de trabajo y ella sigue el método.

## Qué hay

| Skill | Qué hace | Necesita |
|---|---|---|
| [`guiones-anuncios-autos`](skills/guiones-anuncios-autos/SKILL.md) | Escribe guiones de video para Meta Ads (Reels e historias) que traen consultas por WhatsApp: hooks por ángulo (financiación, producto, polémica, localización), desarrollo y llamado a la acción. | Nada más que Claude |
| [`copywriter-autos`](skills/copywriter-autos/SKILL.md) | Escribe el copy del anuncio de una unidad: 3 primeras líneas de ángulos distintos, cuerpo, títulos, descripción, carrusel y el mensaje de bienvenida de WhatsApp. | Nada más que Claude |
| [`qa-creativo-autos`](skills/qa-creativo-autos/SKILL.md) | Control de calidad antes de entregar: un linter revisa hooks, guiones y copys con las reglas del método, y otro script mide el video (formato, volumen, silencios). Devuelve APROBADO o CORREGIR. | Python 3; ffmpeg para los videos |
| [`analista-anuncios-autos`](skills/analista-anuncios-autos/SKILL.md) | Da el veredicto de cada anuncio (ganador, perdedor o sin datos suficientes), desarma anuncios de la competencia y saca los aprendizajes de la semana. Solo lee. | Conector de Meta Ads o una exportación de Ads Manager |
| [`diagnostico-meta-ads`](skills/diagnostico-meta-ads/SKILL.md) | Lee el historial real de una cuenta publicitaria y entrega un diagnóstico corto: qué resultados hubo, cuánto costaron, qué anuncios funcionaron y qué cambiar. | Conector de Meta Ads |
| [`editor-de-videos-mc`](skills/editor-de-videos-mc/SKILL.md) | Edita reels, anuncios de autos y videos hablando a cámara con código (Remotion, ffmpeg, whisper.cpp): subtítulos, ganchos de texto, música y estilo por marca. | Claude Code en la compu, Node y ffmpeg |
| [`tablero-de-contenido`](skills/tablero-de-contenido/SKILL.md) | Instala un tablero privado con ideas, contenido de Instagram, YouTube, anuncios de Meta y un radar de videos que rinden por encima de lo normal. Se actualiza solo. | Cuenta de Claude; Instagram, Meta Ads o la API de YouTube según lo que uses |

## Cómo instalar una skill

**En Claude Code (compu):** copiá la carpeta de la skill en `~/.claude/skills/`.

```bash
git clone https://github.com/fsosa45/skills-autos-claude.git
```

```bash
cp -R skills-autos-claude/skills/guiones-anuncios-autos ~/.claude/skills/
```

**En claude.ai:** comprimí la carpeta de la skill en un `.zip` y subila en *Configuración → Capacidades → Skills*.

Después pedile algo normal, por ejemplo: «Armame 5 hooks para una Toyota Hilux 2019 con 80.000 km, financiada».

## Cómo se conectan

1. `guiones-anuncios-autos` escribe los hooks y el guion del video.
2. `copywriter-autos` escribe el texto del anuncio con el mismo mensaje.
3. `editor-de-videos-mc` edita el video.
4. `qa-creativo-autos` revisa todo antes de que lo vea el cliente.
5. Con el anuncio al aire, `analista-anuncios-autos` dice qué funcionó, y eso vuelve al próximo guion.

`diagnostico-meta-ads` sirve para arrancar con una agencia nueva: lee lo que ya hizo antes de cambiar nada. `tablero-de-contenido` ordena las ideas y las métricas de todo el contenido.

## Principios

- **El método es referencia, no plantilla.** Las skills dicen qué tiene que pasar en un anuncio o en un video, no dictan las palabras.
- **Datos reales o nada.** Las skills no inventan ventas, precios ni métricas: si falta un dato, lo piden.
- **Español de Latinoamérica.** Escritas para cómo se habla y se vende autos en Argentina, Chile, Uruguay y el resto de la región.
- **Sin datos de clientes.** Ningún archivo de este repo tiene cuentas, teléfonos, contraseñas ni nombres de clientes reales.

## Lo que viene

- Plan de stock: qué unidades empujar primero en la pauta.
- Ejemplos completos de punta a punta con una agencia ficticia.

## Colaborar

Si trabajás con agencias de autos (o en otro rubro parecido) y algo te sirvió, te falló o lo mejoraste, abrí un *issue* o mandá un *pull request*. Mirá [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

[MIT](LICENSE). Podés usar, copiar y modificar estas skills, también con fines comerciales.

Hecho por Francisco Sosa ([@fransosa.mc](https://www.instagram.com/fransosa.mc/)) · Programa MC.
