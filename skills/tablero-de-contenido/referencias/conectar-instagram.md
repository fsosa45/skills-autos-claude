# Conectar Instagram

Con esto el tablero sabe qué se publicó (las publicaciones nuevas entran solas) y trae las métricas de cada reel.

## Requisito
La cuenta de Instagram tiene que ser **profesional** (Empresa o Creador). Se cambia en Instagram › Configuración › Tipo de cuenta. Sin eso, ningún conector da métricas.

## Dos caminos: elegí con el usuario

| | **Windsor.ai (completo, recomendado)** | **Conector de Meta (básico)** |
|---|---|---|
| Publicaciones nuevas | Sí | Sí |
| Me gusta y cantidad de comentarios | Sí | Sí |
| Vistas, alcance, compartidos, guardados | Sí | No |
| Hook rate (quién pasa los 3 s) y retención | Sí | No |
| Quién comentó la palabra clave | Sí | No |
| Veredicto y diagnóstico de cada reel | Sí | Solo «sin datos» |
| Costo | Windsor tiene prueba gratis y planes pagos (ver windsor.ai) | Incluido |

Si el usuario no está seguro, empezá por Meta (básico) y pasá a Windsor cuando quiera el análisis completo. Se puede cambiar cuando quiera: el tablero no pierde nada.

## Camino A: Windsor.ai
1. **Agregar el conector en Claude.** En Claude: Configuración › Conectores › buscar «Windsor.ai» › Conectar. Inicia sesión o crea la cuenta de Windsor (gratis para empezar).
2. **Conectar Instagram dentro de Windsor.** En windsor.ai › Connectors › Instagram › Add account. Hay dos formas de entrar:
   - **Instagram Login**: entra con el usuario y contraseña de la cuenta de Instagram. Es lo más simple para un negocio con una sola cuenta.
   - **Facebook Login**: entra con el Facebook que administra la página vinculada. Es lo práctico para una **agencia**: aparecen todas las cuentas de Instagram de las páginas que administra en el Business Manager (los clientes tienen que haberle dado acceso a su página y a su Instagram).
   Marcá las cuentas que querés medir.
3. **Probar desde Claude.** Cargá las herramientas de Windsor con `ToolSearch` («windsor get_data»). Con `get_connectors` (o `get_options` del conector `instagram`) buscá el id de la cuenta (número largo que empieza con 1784…).
4. Pedí una muestra: `get_data`, `connector: "instagram"`, la cuenta, últimos 30 días, campos `media_id, timestamp, media_permalink, media_views`. Si vuelve con filas, está conectado.
   - Con Instagram Login **no pidas** `media_reposts`: da error.
5. Guardá en el registro (`tableros.json`): `"instagram": {"fuente": "windsor", "cuentaId": "<id>", "usuario": "<usuario sin @>"}`.

## Camino B: conector de Meta (básico)
1. En Claude: Configuración › Conectores › «Meta» (Meta Ads) › Conectar, con el Facebook que administra la cuenta publicitaria y la página.
2. Cargá `ads_get_ad_accounts` y `ads_get_ig_accounts` con `ToolSearch`. Con la cuenta publicitaria, `ads_get_ig_accounts` lista los Instagram vinculados con su id. Una agencia ve los de todos los clientes que le dieron acceso.
3. Probá `ads_get_ig_media` con el `ad_account_id`, el `ig_account_id` y `limit: 5`. Si vuelven publicaciones, está conectado.
4. Registro: `"instagram": {"fuente": "meta", "cuentaId": "<ig id>", "adAccountId": "<cuenta publicitaria>", "usuario": "<usuario>"}`.

## Después de conectar
1. Hacé la primera corrida a mano siguiendo `corrida-instagram.md`. Entran los últimos 120 días de publicaciones.
2. Las publicaciones nuevas entran con «falta ángulo y formato». Ofrecé ordenarlas juntos: proponé ángulo y formato para cada una (marcados como propuesta) y que el usuario confirme.
3. Programá la corrida diaria (`corridas-automaticas.md`).

## Problemas frecuentes
- **No aparece la cuenta**: no es profesional, o el Facebook usado no administra la página vinculada a ese Instagram.
- **Windsor devuelve vacío**: la cuenta no está marcada dentro de Windsor, o el rango de fechas no tiene publicaciones.
- **Error de permisos en Meta**: volver a conectar el conector de Meta y aceptar todos los permisos de Instagram.
- **Vence el acceso** (cada tanto Meta pide volver a entrar): reconectar en Windsor o en el conector. La corrida deja anotado el error en el tablero (Personalizar › Conexiones).
