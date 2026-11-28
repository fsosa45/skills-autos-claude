---
name: tablero-de-contenido
description: Instala, personaliza y mantiene al día el «Tablero de contenido» de Programa MC en la cuenta de Claude del usuario. Es un tablero privado con Ideas, Contenido corto (Instagram), YouTube, Anuncios de Meta y Radar de YouTube, que se conecta a Instagram, Meta Ads y la API de YouTube y se actualiza solo con tareas programadas. Usala cuando el usuario diga «instalá el tablero de contenido», «configurá mi tablero», «conectá mi Instagram / mis anuncios / el radar de YouTube», «sacá la sección de YouTube», «sumá un tablero para mi cliente X», «actualizá las métricas», «corré el radar», «analizá mis anuncios», «armame el informe de la semana o del mes», «anotá esta idea» o «sumalo al banco de ideas» (también cuando una idea de contenido o de anuncio surge en un chat sobre un cliente), o pregunte cómo viene su contenido. Sirve para un negocio (por ejemplo una agencia de autos) o para una agencia de marketing con varios clientes (un tablero por cliente).
---

# Tablero de contenido

Un tablero web privado, publicado como Artifact en la cuenta de Claude del usuario, con su propia base de datos. Claude lo llena y lo mantiene; el usuario lo mira, anota ideas y decide.

| Sección | Qué muestra | Necesita |
|---|---|---|
| **Ideas** (siempre) | Banco de ideas por ángulo, para reels, YouTube o anuncios | Nada |
| **Contenido corto** (siempre) | Calendario, piezas, análisis de cada reel (vistas, hook, retención, pedidos) e informes | Instagram (Windsor o Meta) |
| **YouTube** (opcional) | Videos largos de la idea al publicado, con hipótesis y aprendizajes | Nada (las métricas se cargan a mano o por Claude) |
| **Anuncios** (opcional) | Qué se probó en Meta Ads, qué funcionó, qué no, y referencias | Conector de Meta Ads |
| **Radar de YouTube** (opcional) | Videos de otros canales que rindieron muy por encima de lo normal, leídos para el negocio | Clave de la API de YouTube |

Las secciones opcionales se prenden o apagan desde el propio tablero (barra lateral › «Personalizar el tablero») o pidiéndoselo a Claude. Apagar una sección no borra nada.

## Antes de empezar: dónde corre
- **Claude de escritorio (Mac o Windows), pestaña «Code»**, con un plan pago. Ahí están las herramientas que usa esta skill: publicar Artifacts y escribir su base (`Artifact`, `ArtifactData`), tareas programadas y conectores.
- Si alguna herramienta aparece «diferida», cargala con `ToolSearch` (por ejemplo `select:ArtifactData`).
- Python 3 para los scripts (`python3`; en Windows puede ser `python`). Si no está, pedile al usuario que lo instale desde python.org.

## Archivos de esta skill
- `assets/tablero.html`: el tablero (no editar a mano: se personaliza con `config/tablero`).
- `assets/semilla/angulos.json` y `formatos.json`: catálogos de ejemplo que se adaptan al negocio.
- `scripts/instagram.py`: mide los reels y arma las escrituras. `scripts/anuncios.py`: lo mismo para anuncios de Meta. `scripts/radar.py`: motor del Radar (solo biblioteca estándar).
- `referencias/`: una guía por tarea (ver abajo). **Leé la que corresponde antes de hacer cada cosa.**

## Registro local
`~/.tablero-contenido/tableros.json` guarda la lista de tableros de esta compu (lo usan las tareas programadas):
```json
[{"id": "automotora-del-sur", "nombre": "Automotora del Sur", "tipo": "cliente", "alias": ["Del Sur", "Automotora del Sur"],
  "url": "https://claude.ai/artifact/…", "instagram": {"fuente": "windsor", "cuentaId": "1784…", "usuario": "automotoradelsur"},
  "meta": {"adAccountId": "123…", "nombre": "Automotora del Sur"}, "radar": false}]
```
- `id`: corto y sin espacios; se repite en `config/tablero.clienteId` del tablero para comprobar que se escribe en el correcto.
- `tipo`: `"propio"` (el negocio del usuario; hay uno solo) o `"cliente"`. `alias`: cómo nombra el usuario a ese negocio en un chat.
- `gestion` (opcional): si otra skill ya mantiene ese tablero, las corridas de esta lo saltean; igual sirve como destino de ideas.
- El tablero `propio` lista a los demás en su barra lateral («Tableros de clientes»), desde su documento `config/tableros`. Los tableros de clientes **no** tienen esa lista: así se pueden compartir con cada cliente sin mostrar los otros.

`~/.tablero-contenido/youtube-clave` guarda la clave de YouTube (permisos 600). **Las claves nunca van al tablero, a la ficha ni al chat.**

## Qué hacer según lo que pida

| Pedido | Guía |
|---|---|
| «Instalá / configurá el tablero», «sumá un tablero para mi cliente X» | `referencias/instalar.md` |
| «Sacá YouTube», «cambiá el nombre», «cambiá mis ángulos» | `referencias/personalizar.md` |
| «Conectá mi Instagram» (o el de un cliente) | `referencias/conectar-instagram.md` |
| «Conectá mis anuncios de Meta» | `referencias/conectar-meta-ads.md` |
| «Conectá el Radar de YouTube», «sumá este canal al radar» | `referencias/conectar-youtube.md` |
| «Que se actualice solo», «cambiá el horario» | `referencias/corridas-automaticas.md` |
| «Actualizá las métricas», «cómo vienen mis reels», «informe de la semana/mes» | `referencias/corrida-instagram.md` + `referencias/criterios-diagnostico.md` |
| «Analizá mis anuncios» | `referencias/corrida-anuncios.md` |
| «Corré el radar», «mirá este video» | `referencias/corrida-radar.md` |
| «Anotá esta idea», una idea que surge en un chat, una pieza que se está armando para un cliente | `referencias/sumar-idea.md` |
| Dudas sobre qué guarda cada colección | `referencias/modelo-de-datos.md` |

## Reglas
1. **Un tablero por cuenta de Instagram.** Una agencia con 5 clientes tiene 5 tableros (cada uno con su base); el registro los une.
2. **No inventar números.** Vistas, retención, costos y multiplicadores salen de los conectores y de los scripts. Si un dato no está, se dice.
3. **Separar dato de lectura.** El diagnóstico empieza por el número que decide y después da la causa observable.
4. **No pisar lo que cargó el usuario**: ángulo, formato, observaciones, conversaciones, ventas, hipótesis y conclusiones. Las corridas automáticas solo escriben métricas, piezas nuevas, diagnósticos e informes.
5. **Solo lectura** en Instagram y Meta: nunca publicar, comentar, mandar mensajes ni tocar campañas, presupuestos o anuncios.
6. Escribir en la base con `ArtifactData` `batch` (hasta 50 escrituras, `file_path` por entrada), con `if_version` en lo que ya existe.
7. Hablar claro, sin jerga técnica, en el idioma del usuario (por defecto español rioplatense).
8. **Ante la duda de a qué tablero va algo, preguntá.** Nunca cargues algo de un cliente en el tablero de otro; cada escritura se confirma con el nombre del tablero (`sumar-idea.md`).
9. Al terminar cada tarea, decir en 3-5 líneas qué quedó hecho y qué falta.
