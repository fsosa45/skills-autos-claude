# Conectar los anuncios de Meta

Llena la sección **Anuncios**: cada anuncio con su inversión, resultados, costo por resultado, veredicto y diagnóstico, agrupados por campaña («lo que se probó»), más un informe con qué funcionó y qué no.

## Pasos
1. **Conector.** En Claude: Configuración › Conectores › «Meta» (Meta Ads) › Conectar. Entrá con el Facebook que tiene acceso a la cuenta publicitaria (en el Business Manager, como mínimo con permiso de análisis).
2. **Elegir la cuenta.** Cargá `ads_get_ad_accounts` con `ToolSearch` y listá las cuentas. Una agencia ve todas las de sus clientes: elegí la que corresponde a este tablero. Anotá el id (sin «act_»), el nombre y la moneda.
3. **Registro.** En `tableros.json`: `"meta": {"adAccountId": "<id>", "nombre": "<nombre>", "moneda": "<ARS, CLP, USD…>"}`.
4. **Tablero.** Actualizá `config/tablero` con `cuentaAds` (nombre) y `moneda` (en palabras: «pesos», «dólares»), y asegurate de que `secciones` incluya `"anuncios"`.
5. **Primera carga.** Seguí `corrida-anuncios.md` con todo el historial (`date_preset: "maximum"`).

## Qué mide y cómo decide
- El resultado sale del objetivo de cada anuncio: conversaciones por WhatsApp/Messenger/Direct, visitas al perfil, formularios, compras o clics.
- El **veredicto** compara el costo por resultado con el promedio de la cuenta para ese objetivo: «Mejor costo», «En el promedio», «Peor costo» o «Muestra chica» (detalle en `scripts/anuncios.py`).
- Si el negocio no carga ventas, el veredicto mide costo y no calidad. El tablero lo aclara.

## Reglas
- **Solo lectura.** Nunca pausar, activar, editar presupuestos ni crear anuncios desde esta skill, aunque el usuario lo pida al pasar: eso se hace en el Administrador de anuncios.
- Si la cuenta no tiene anuncios con gasto, decilo y dejá la sección vacía.
