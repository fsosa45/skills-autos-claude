# Conectar el Radar de YouTube

El Radar revisa canales y búsquedas de YouTube y trae los videos que tuvieron **3 veces o más las vistas normales de su canal**, con una lectura de por qué funcionaron y cómo llevarlo al negocio. Usa la API oficial de YouTube con una clave gratuita del usuario.

## 1. Sacar la clave de la API (gratis, 10 minutos)
Guiá al usuario paso a paso; no hace falta tarjeta.
1. Entrar a **console.cloud.google.com** con una cuenta de Google.
2. Arriba, en el selector de proyectos › **Nuevo proyecto** › nombre «Radar YouTube» › Crear. Seleccionarlo.
3. Menú › **APIs y servicios › Biblioteca** › buscar «**YouTube Data API v3**» › **Habilitar**.
4. Menú › **APIs y servicios › Credenciales** › **Crear credenciales › Clave de API**. Copiar la clave.
5. Recomendado: en la clave, **Restringir clave › Restricciones de API › YouTube Data API v3** › Guardar.

La cuota gratis es de 10.000 unidades por día; una corrida del Radar usa unas 2.500.

## 2. Guardar la clave (nunca en el tablero ni en el chat que se guarda)
Pedile que pegue la clave **solo una vez** y guardala así, sin repetirla en tus respuestas:
```bash
mkdir -p ~/.tablero-contenido && printf '%s' 'LA_CLAVE' > ~/.tablero-contenido/youtube-clave && chmod 600 ~/.tablero-contenido/youtube-clave
```
Si prefiere no pegarla en el chat, que corra ese comando él mismo en la Terminal.

Probala:
```bash
curl -s "https://www.googleapis.com/youtube/v3/videos?part=id&id=dQw4w9WgXcQ&key=$(cat ~/.tablero-contenido/youtube-clave)" | head -c 200
```
Tiene que devolver un JSON con `"items"`. Si dice `API key not valid` o `has not been used`, falta habilitar la API (paso 3) o hay que esperar unos minutos.

## 3. Cargar canales y búsquedas
Con la ficha (`config/contexto`, bloque Radar) armá y escribí en el tablero:
- `config/radar_busquedas`: `{items: [{q: "frase de búsqueda", idioma: "es", nicho: "propio"|"vecino"}]}`. Entre 6 y 12 búsquedas: la mitad del nicho propio («cómo vender autos usados», «agencia de autos marketing») y la mitad de nichos vecinos que le sirven («ventas por WhatsApp», «Meta Ads para negocios locales»). Mezclá español e inglés si el usuario entiende inglés: en inglés hay más ideas validadas.
- `radar_canales/{canalId}`: los canales que admira, con `{nombre, handle, url, nicho: "propio"|"vecino"|"referente", estado: "vigilado", agregado: HOY}`. Para sacar el `canalId` de un @handle: `https://www.googleapis.com/youtube/v3/channels?part=id,snippet,statistics&forHandle=@handle&key=…`.
- `config/radar_estado`: `{ultimaManual: ""}`.

Registro local: `"radar": true`. En `config/tablero`, que `secciones` incluya `"radar"`.

## 4. Primera corrida
Seguí `corrida-radar.md`. Revisá con el usuario las primeras referencias: sus 👍 y 👎 en el tablero le enseñan al Radar qué le sirve.

## Sumar un canal o un video después
- «Sumá este canal al radar»: escribí `radar_canales/{id}` con `estado: "vigilado"`.
- «Mirá este video»: el usuario lo pega en Radar › Fuentes › «Pegá un link» (queda en `radar_links`) o te lo pasa; se lee en la próxima corrida aunque no sea atípico.

## Opcional: el inicio (feed) de YouTube del usuario
El inicio de YouTube suele traer las mejores referencias de nicho, pero leerlo requiere el navegador con la sesión del usuario (Claude en Chrome o el navegador de la app). Si el usuario lo quiere: en cada corrida, abrí youtube.com, juntá los ids de los videos largos del inicio y pasalos al motor como `videos` con `fuente: "feed"` (entra con 2× o más, sin límite de antigüedad). Si no hay navegador disponible, seguí sin el feed.
