# Que el tablero se actualice solo

Se usan las **tareas programadas** de la app de Claude (pestaña Code › Tareas programadas). Corren mientras la app esté abierta; si la compu estaba apagada o la app cerrada, la tarea corre apenas se abre.

## Las tres tareas (una por tipo, cubren todos los tableros del registro)

| Tarea | Cuándo | Modelo | Qué hace |
|---|---|---|---|
| `tablero-instagram` | Todos los días 9:30 | sonnet · medium | Publicaciones nuevas, métricas, diagnósticos; informes los lunes |
| `tablero-anuncios` | Lunes 9:00 | sonnet · medium | Anuncios nuevos y sus métricas, veredictos e informe |
| `tablero-radar` | Todos los días 10:00 | sonnet · high | Busca y lee referencias de YouTube |

Creá solo las que corresponden a lo que conectó. Si hay varios tableros (agencia), **una sola tarea de cada tipo** recorre todos los del registro (salvo los que tienen `gestion`: a esos los mantiene otra skill).

## Cómo crearlas
Con `create_scheduled_task` (cargala con `ToolSearch` si está diferida). Ejemplo para Instagram:
- `taskId`: `tablero-instagram` · `title`: «Tablero: Instagram» · `cronExpression`: `30 9 * * *` (hora local)
- `description`: «Trae de Instagram las publicaciones y métricas de cada tablero, escribe diagnósticos y, los lunes, el informe»
- `prompt` (autocontenido; cada corrida arranca sin memoria):

```
Corrida automática del Tablero de contenido: INSTAGRAM.
Usá la skill tablero-de-contenido: leé ~/.claude/skills/tablero-de-contenido/SKILL.md y seguí
referencias/corrida-instagram.md y referencias/criterios-diagnostico.md al pie de la letra.
Tableros: ~/.tablero-contenido/tableros.json (todos los que tengan "instagram").
Herramientas diferidas: cargá ArtifactData y las de Windsor o Meta con ToolSearch.
Solo lectura de Instagram. No pises lo que cargó el usuario. Si algo falla en un tablero,
anotalo en su config/analisis (ultimaLecturaError) y seguí con el siguiente.
Cerrá con 3 líneas por tablero.
```
Para anuncios, lo mismo con `corrida-anuncios.md` («todos los que tengan "meta"»), cron `0 9 * * 1`. Para el Radar, con `corrida-radar.md` («todos los que tengan "radar": true»), cron `0 10 * * *`.

**Modelo más económico:** después de crear cada tarea, abrí `~/.claude/scheduled-tasks/<taskId>/SKILL.md` y agregá en el encabezado (entre los `---`), debajo de `description:`, las líneas `model: sonnet` y `effort: medium` (`high` para el Radar). Si más adelante cambiás el prompt con `update_scheduled_task`, revisá que esas líneas sigan.

**Avisá en el tablero:** actualizá `config/tablero` con `autoInstagram: "todos los días a las 9:30"`, `autoAnuncios: "los lunes"` y `autoRadar: "todos los días a las 10"`, según lo que creaste.

## Probarla
Corré cada tarea una vez a mano (`run_scheduled_task` o el botón «Ejecutar ahora» en la lista de tareas) y revisá en el tablero: Personalizar › Conexiones tiene que mostrar «Conectado» con la fecha de hoy.

## Opcional: que corra con la compu apagada (rutinas en la nube)
Para usuarios avanzados. Las rutinas en la nube (claude.ai/code › Rutinas) corren aunque la compu esté apagada, pero **no ven los archivos de la compu** (ni la skill, ni el registro, ni la clave). Para usarlas:
1. Subí al tablero las instrucciones y el script que necesita la rutina: `config/pedido_instagram {texto: <corrida-instagram.md + criterios-diagnostico.md, con la URL del tablero y la cuenta escritas>}` y `config/motor_instagram {codigo: <scripts/instagram.py>}` (ídem `_anuncios` y `_radar`).
2. Creá la rutina con el prompt: «Cargá ArtifactData con ToolSearch. Leé config/pedido_instagram del tablero <URL> y seguilo; el script está en config/motor_instagram (guardalo en /tmp y correlo con python3)».
3. Conectá a la rutina los conectores que usa (Windsor o Meta). Para el Radar, creá un entorno con la variable `YOUTUBE_API_KEY` (la clave va ahí, nunca en el tablero).
4. Cada vez que se actualice la skill, volvé a subir pedido y motor.
Si algo de esto no está disponible en su plan, quedate con las tareas programadas de la app.
