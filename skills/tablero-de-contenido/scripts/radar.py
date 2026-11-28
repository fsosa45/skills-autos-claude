#!/usr/bin/env python3
"""Radar de YouTube — barrido y filtro de atípicos (solo biblioteca estándar).

Uso:
  YOUTUBE_API_KEY=... python3 radar.py entrada.json salida.json

entrada.json:
{
  "canales":   [{"id": "UC...", "nombre": "...", "mediana": 1234, "medianaFecha": "2026-11-11", "subs": 1000}],
  "busquedas": [{"q": "vender autos facebook ads", "idioma": "es", "nicho": "propio"}],
  "videos":    [{"id": "VIDEOID", "fuente": "feed" | "link", "nota": "..."}],
  "vistos":    ["VIDEOID", ...]          # ya cargados en el tablero: no se repiten
}

salida.json: candidatos (atípicos con datos y miniatura), medianas nuevas por canal,
canales nuevos que aparecieron con un atípico, cuántos videos se revisaron, unidades de
cuota usadas y errores. La lectura (por qué funcionó, cómo aplicarlo) la hace Claude.

Reglas del filtro (radar-youtube/SKILL.md):
  - atípico = vistas / mediana de los últimos 30 videos largos del canal
  - canales y búsquedas: videos de 30 días o menos, >= 3x (canales de < 10.000 suscriptores: >= 5x)
  - feed (opcional: videos de tu inicio de YouTube): sin límite de antigüedad
    (también entran videos viejos que funcionaron), >= 2x; canales chicos (< 10.000 suscriptores)
    >= 1,5x, y su mediana se calcula con 4 videos largos o más (no 8)
  - links que pega el usuario: entran siempre (se marca si es atípico)
  - Shorts afuera: se toman como largos los videos de más de 3 minutos
"""
import base64, datetime as dt, json, os, re, statistics, sys, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3/"
KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
HOY = dt.datetime.now(dt.timezone.utc)
UNIDADES = 0
ERRORES = []
COSTO = {"search": 100}


def api(recurso, **params):
    global UNIDADES
    params["key"] = KEY
    url = API + recurso + "?" + urllib.parse.urlencode(params)
    UNIDADES += COSTO.get(recurso, 1)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "ignore")[:300]
        ERRORES.append(f"{recurso} {e.code}: {cuerpo}")
        if e.code == 403 and "quota" in cuerpo.lower():
            raise SystemExit("Se terminó la cuota diaria de la API de YouTube")
        return {}
    except Exception as e:  # red caída, timeout
        ERRORES.append(f"{recurso}: {e}")
        return {}


def segundos(d):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def mmss(s):
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def edad_dias(iso):
    return (HOY - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days


def videos(ids):
    """Detalle de hasta N videos (de a 50)."""
    out = {}
    ids = [i for i in dict.fromkeys(ids) if i]
    for i in range(0, len(ids), 50):
        r = api("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50)
        for it in r.get("items", []):
            sn, st, cd = it["snippet"], it.get("statistics", {}), it["contentDetails"]
            out[it["id"]] = {
                "id": it["id"],
                "titulo": sn["title"],
                "canal": sn["channelTitle"],
                "canalId": sn["channelId"],
                "publicadoISO": sn["publishedAt"],
                "publicado": sn["publishedAt"][:10],
                "vistas": int(st.get("viewCount", 0) or 0),
                "likes": int(st.get("likeCount", 0) or 0),
                "comentarios": int(st.get("commentCount", 0) or 0),
                "seg": segundos(cd.get("duration")),
                "vivo": sn.get("liveBroadcastContent", "none") != "none",
                "idioma": (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "")[:2],
                "descripcion": (sn.get("description") or "")[:1500],
                "tags": sn.get("tags", [])[:15],
            }
    return out


def info_canales(ids):
    out = {}
    ids = [i for i in dict.fromkeys(ids) if i]
    for i in range(0, len(ids), 50):
        r = api("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50)
        for it in r.get("items", []):
            out[it["id"]] = {
                "nombre": it["snippet"]["title"],
                "handle": it["snippet"].get("customUrl", ""),
                "subs": int(it["statistics"].get("subscriberCount", 0) or 0),
                "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"],
                "pais": it["snippet"].get("country", ""),
            }
    return out


def recientes(uploads):
    """Últimos videos largos del canal (hasta 30). Si el canal sube muchos Shorts,
    sigue hacia atrás hasta 4 páginas de 50."""
    largos, token = [], None
    for _ in range(4):
        params = dict(part="contentDetails", playlistId=uploads, maxResults=50)
        if token:
            params["pageToken"] = token
        r = api("playlistItems", **params)
        ids = [x["contentDetails"]["videoId"] for x in r.get("items", [])]
        vs = videos(ids)
        largos += [vs[i] for i in ids if i in vs and vs[i]["seg"] > 180 and not vs[i]["vivo"]]
        token = r.get("nextPageToken")
        if len(largos) >= 30 or not token:
            break
    return largos  # del más nuevo al más viejo


def mediana_de(largos, minimo=8):
    base = [v["vistas"] for v in largos[:30]]
    return statistics.median(base) if len(base) >= minimo else None


def miniatura(vid):
    for calidad in ("mqdefault", "hqdefault"):
        try:
            with urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{calidad}.jpg", timeout=20) as r:
                return "data:image/jpeg;base64," + base64.b64encode(r.read()).decode()
        except Exception:
            continue
    return ""


def main(entrada, salida):
    if not KEY:
        raise SystemExit("Falta la variable YOUTUBE_API_KEY")
    E = json.load(open(entrada))
    vistos = set(E.get("vistos", []))
    resueltos = []
    for c in E.get("canales", []):
        if not c.get("id") and c.get("handle"):  # canal cargado a mano con su @: 1 unidad
            r = api("channels", part="id", forHandle=c["handle"].lstrip("@"))
            if r.get("items"):
                c["id"] = r["items"][0]["id"]
                resueltos.append({"handle": c["handle"], "id": c["id"]})
            else:
                ERRORES.append(f"no encontré el canal {c['handle']}")
        elif not c.get("id") and c.get("nombre"):  # solo el nombre: búsqueda de canal, 100 unidades (una vez)
            r = api("search", part="snippet", q=c["nombre"], type="channel", maxResults=1)
            if r.get("items"):
                c["id"] = r["items"][0]["snippet"]["channelId"]
                resueltos.append({"nombre": c["nombre"], "id": c["id"], "encontrado": r["items"][0]["snippet"]["title"]})
            else:
                ERRORES.append(f"no encontré el canal {c['nombre']}")
    vigilados = {c["id"]: c for c in E.get("canales", []) if c.get("id")}
    medianas = {}      # canalId -> {mediana, subs, nombre, handle, n}
    cand = {}          # videoId -> candidato
    revisados = 0
    hoy_iso = HOY.date().isoformat()

    def guardar_mediana(cid, info, largos, minimo=8):
        m = mediana_de(largos, minimo)
        medianas[cid] = {"mediana": m, "subs": info.get("subs"), "nombre": info.get("nombre"),
                         "handle": info.get("handle"), "n": len(largos[:30]), "fecha": hoy_iso}
        return m

    def evaluar(v, fuente, busqueda="", nicho="propio", nota=""):
        cid = v["canalId"]
        m = medianas.get(cid, {}).get("mediana")
        subs = medianas.get(cid, {}).get("subs") or 0
        if not m or m <= 0:
            if fuente != "link":
                return
        mult = round(v["vistas"] / m, 1) if m else None
        edad = edad_dias(v["publicadoISO"])
        if fuente in ("canal", "busqueda", "vecino"):
            if edad > 30 or v["seg"] <= 180 or v["vivo"]:
                return
            umbral = 5 if subs < 10000 else 3
            if mult is None or mult < umbral:
                return
        elif fuente == "feed":
            # el feed: sin límite de antigüedad y más abierto con canales chicos
            if v["seg"] <= 180 or v["vivo"] or mult is None:
                return
            if mult < (1.5 if subs < 10000 else 2):
                return
        previo = cand.get(v["id"])
        if previo and previo["fuente"] in ("link", "feed"):
            return  # lo que viene del usuario manda sobre la fuente
        cand[v["id"]] = dict(v, mult=mult, mediana=m, subs=subs, fuente=fuente, busqueda=busqueda,
                             nicho=nicho, nota=nota, edadDias=edad, duracion=mmss(v["seg"]),
                             nMediana=medianas.get(cid, {}).get("n"), canalChico=bool(subs and subs < 10000),
                             antiguo=edad > 120,
                             url=f"https://www.youtube.com/watch?v={v['id']}",
                             atipico=bool(mult and mult >= 3))

    # 1) Canales vigilados: su mediana y sus videos nuevos salen de la misma lectura
    infos = info_canales(list(vigilados))
    for cid, info in infos.items():
        largos = recientes(info["uploads"])
        revisados += len(largos)
        guardar_mediana(cid, info, largos)
        for v in largos:
            if v["id"] not in vistos:
                evaluar(v, "vecino" if vigilados[cid].get("nicho") == "vecino" else "canal")

    # 2) Búsquedas del nicho y de nichos vecinos (100 unidades cada una)
    desde = (HOY - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    por_busqueda = {}
    for b in E.get("busquedas", []):
        r = api("search", part="snippet", q=b["q"], type="video", order="viewCount", maxResults=25,
                publishedAfter=desde, relevanceLanguage=b.get("idioma", "es"))
        ids = [it["id"]["videoId"] for it in r.get("items", []) if it.get("id", {}).get("videoId")]
        for i in ids:
            por_busqueda.setdefault(i, b)
    # 3) Feed y links: se miden igual
    extra = {x["id"]: x for x in E.get("videos", []) if x.get("id")}

    todos = [i for i in list(por_busqueda) + list(extra) if i not in vistos or i in extra]
    det = videos(todos)
    revisados += len(det)
    # medianas de los canales que faltan (solo para videos que podrían pasar)
    faltan = set()
    for i, v in det.items():
        if v["canalId"] in medianas:
            continue
        c = vigilados.get(v["canalId"]) or {}
        if c.get("mediana") and c.get("medianaFecha", "") >= (HOY - dt.timedelta(days=7)).date().isoformat():
            medianas[v["canalId"]] = {"mediana": c["mediana"], "subs": c.get("subs"), "nombre": c.get("nombre"), "n": 30, "fecha": c["medianaFecha"]}
            continue
        if i in extra or (v["vistas"] >= 1000 and v["seg"] > 180):
            faltan.add(v["canalId"])
    del_feed = {v["canalId"] for i, v in det.items() if i in extra and extra[i].get("fuente") == "feed"}
    infos2 = info_canales(list(faltan))
    for cid, info in infos2.items():
        largos = recientes(info["uploads"])
        guardar_mediana(cid, info, largos, 4 if cid in del_feed else 8)
    for i, v in det.items():
        if i in extra:
            evaluar(v, extra[i].get("fuente", "link"), nota=extra[i].get("nota", ""))
        elif i in por_busqueda:
            b = por_busqueda[i]
            evaluar(v, "vecino" if b.get("nicho") == "vecino" else "busqueda", busqueda=b["q"], nicho=b.get("nicho", "propio"))

    # 4) Miniaturas y canales nuevos
    nuevos = {}
    for c in cand.values():
        c["miniatura"] = miniatura(c["id"])
        if c["canalId"] not in vigilados and c["fuente"] != "link":
            mc = medianas.get(c["canalId"], {})
            nuevos[c["canalId"]] = {"id": c["canalId"], "nombre": c["canal"], "subs": mc.get("subs"),
                                    "mediana": mc.get("mediana"), "handle": mc.get("handle", ""),
                                    "motivo": f"«{c['titulo'][:70]}» hizo {c['mult']}x su mediana",
                                    "nicho": c.get("nicho", "propio")}

    prioridad = {"link": 0, "feed": 1}
    out = {"fecha": HOY.isoformat(),
           "candidatos": sorted(cand.values(), key=lambda x: (prioridad.get(x["fuente"], 2), -(x["mult"] or 0))),
           "medianas": medianas, "canalesNuevos": list(nuevos.values()), "resueltos": resueltos,
           "revisados": revisados,
           "unidades": UNIDADES, "errores": ERRORES}
    json.dump(out, open(salida, "w"), ensure_ascii=False, indent=1)
    print(f"revisados={revisados} candidatos={len(cand)} canales_nuevos={len(nuevos)} unidades={UNIDADES} errores={len(ERRORES)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
