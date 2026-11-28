#!/usr/bin/env python3
"""Cruza los reels de Instagram (Windsor) con las piezas del Tablero de contenido,
calcula las métricas y las compara contra la mediana de la cuenta y del rol del ángulo.

Uso:
  python3 calcular.py --media media.json --comentarios comentarios.json \
      --piezas DIR_piezas --angulos angulos.json [--versiones versiones.json] \
      [--duraciones duraciones.json] --hoy 2026-11-11 --salida DIR

media.json / comentarios.json: la respuesta de get_data de Windsor ({data:[...]}) o la lista sola.
DIR_piezas: carpeta con un JSON por pieza (ArtifactData list con out_dir), nombre = id.
angulos.json: el documento catalogo/angulos ({items:[...]}).
Salida:
  escrituras.json  -> lista de escrituras para ArtifactData batch (update de piezas y set de nuevas)
  stats.json       -> medianas, comparación por pieza y por ángulo/formato/rol (para escribir diagnósticos)
  duraciones.json  -> caché de duraciones (shortcode -> segundos)
"""
import argparse, json, os, re, statistics, subprocess, unicodedata, datetime
from concurrent.futures import ThreadPoolExecutor

YO = ''               # usuario de la cuenta (sin @); se pasa con --cuenta
MIN_DIAS = 7          # una pieza se compara recién desde el día 7
VENTANA = 20          # medianas sobre los últimos 20 reels con 7 días o más

def cargar(p):
    d = json.load(open(p, encoding='utf8'))
    return d['data'] if isinstance(d, dict) and 'data' in d else d

META = {'id': 'media_id', 'caption': 'media_caption', 'comments_count': 'media_comments_count',
        'like_count': 'media_like_count', 'media_url': 'media_url', 'permalink': 'media_permalink'}

def normalizar(m):
    """Acepta filas de Windsor (media_*) o del conector de Meta Ads (ads_get_ig_media: id, caption, permalink...).
    Con Meta no hay vistas, alcance ni retención: quedan vacías y el tablero muestra lo que haya."""
    if 'media_permalink' in m or 'permalink' not in m:
        return m
    n = {META.get(k, k): v for k, v in m.items()}
    n['media_id'] = str(n.get('media_id', ''))
    n['media_shortcode'] = sc_de_link(n.get('media_permalink'))
    n['fuente'] = 'meta'
    return n

def norm(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

def sc_de_link(link):
    m = re.search(r'/(?:reel|p)/([^/?#]+)', link or '')
    return m.group(1) if m else None

def cta_de_caption(cap):
    m = re.search(r'\bcoment[aá]\b\s*[«"“]?\s*([A-Za-zÁÉÍÓÚÑáéíóúñ0-9]+)', cap or '', re.I)
    return m.group(1).upper() if m else ''

def titulo_de_caption(cap):
    for l in (cap or '').splitlines():
        l = l.strip()
        if l:
            return (l[:110] + '…') if len(l) > 110 else l
    return 'Reel sin texto'

def duracion(url):
    # 1) Instagram la trae escondida en el link del video (parámetro efg, base64 con duration_s)
    try:
        import base64, urllib.parse
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url or '').query)
        e = q.get('efg', [''])[0]
        if e:
            d = json.loads(base64.b64decode(e + '=' * (-len(e) % 4)).decode('utf8', 'ignore'))
            if d.get('duration_s'):
                return float(d['duration_s'])
    except Exception:
        pass
    # 2) si no, la lee ffprobe (si está instalado)
    try:
        o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', url],
                           capture_output=True, text=True, timeout=60).stdout.strip()
        return round(float(o), 2)
    except Exception:
        return None

def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None

def r1(x, n=1):
    return None if x is None else round(x, n)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--media', required=True); ap.add_argument('--comentarios', default='')
    ap.add_argument('--piezas', required=True); ap.add_argument('--angulos', required=True)
    ap.add_argument('--versiones'); ap.add_argument('--duraciones'); ap.add_argument('--hoy', required=True)
    ap.add_argument('--salida', required=True)
    ap.add_argument('--cuenta', default='', help='usuario de Instagram de la cuenta, sin @ (sus comentarios no cuentan como pedidos)')
    ap.add_argument('--extra', help='JSON {shortcode: {campos}} para completar ángulo, formato, etc. (se escriben también)')
    a = ap.parse_args()
    global YO
    YO = a.cuenta.lstrip('@').strip().lower()
    hoy = datetime.date.fromisoformat(a.hoy)
    media = [m for m in map(normalizar, cargar(a.media)) if (m.get('media_product_type') or '').upper() in ('REELS', 'FEED', 'CLIPS') or m.get('media_type') in ('REELS', 'VIDEO')]
    coms = cargar(a.comentarios) if a.comentarios and os.path.exists(a.comentarios) else []
    angd = json.load(open(a.angulos, encoding='utf8'))
    angulos = {x['id']: x for x in (angd.get('items') if isinstance(angd, dict) else angd)}
    versiones = json.load(open(a.versiones)) if a.versiones and os.path.exists(a.versiones) else {}
    extra = json.load(open(a.extra, encoding='utf8')) if a.extra else {}
    durs = json.load(open(a.duraciones)) if a.duraciones and os.path.exists(a.duraciones) else {}

    piezas = {}
    for f in os.listdir(a.piezas):
        if f.endswith('.json'):
            piezas[f[:-5]] = json.load(open(os.path.join(a.piezas, f), encoding='utf8'))
    por_sc = {}
    for pid, p in piezas.items():
        sc = p.get('shortcode') or sc_de_link(p.get('link'))
        if sc and not p.get('duplicadoDe'):
            por_sc[sc] = pid

    # duraciones que falten
    falta = [m for m in media if m['media_shortcode'] not in durs and m.get('media_url')]
    for m in falta:
        pid = por_sc.get(m['media_shortcode'])
        if pid and piezas[pid].get('duracion'):
            durs[m['media_shortcode']] = piezas[pid]['duracion']
    falta = [m for m in falta if m['media_shortcode'] not in durs]
    with ThreadPoolExecutor(8) as ex:
        for m, d in zip(falta, ex.map(lambda m: duracion(m['media_url']), falta)):
            if d: durs[m['media_shortcode']] = d

    # comentarios: de terceros, primer nivel
    porm = {}
    for c in coms:
        if (c.get('comment_username') or '').lower() == YO or c.get('comment_parent_id'):
            continue
        porm.setdefault(c['media_shortcode'], []).append(c)

    escrituras, filas = [], []
    for m in media:
        sc = m['media_shortcode']
        fecha = m['timestamp'][:10]
        pid = por_sc.get(sc)
        p = dict(piezas.get(pid, {})) if pid else {}
        ex = extra.get(sc, {})
        if ex and p:
            obs = ex.get('obsAgregar')
            p.update({kk: vv for kk, vv in ex.items() if kk != 'obsAgregar'})
            if obs: p['observaciones'] = ((p.get('observaciones') or '') + '\n' + obs).strip()
        cta = (p.get('cta') or cta_de_caption(m.get('media_caption'))).upper()
        cs = porm.get(sc, [])
        leads = len({c['comment_username'] for c in cs if cta and norm(cta) in norm(c.get('comment_text'))})
        reales = len({c['comment_username'] for c in cs})
        vistas = m.get('media_views') or 0
        avg = (m.get('media_reel_avg_watch_time') or 0) / 1000
        dur = durs.get(sc)
        skip = m.get('media_reel_skip_rate')
        met = {
            'vistas': vistas, 'alcance': m.get('media_reach'), 'likes': m.get('media_like_count'),
            'comentarios': m.get('media_comments_count'), 'compartidos': m.get('media_shares'),
            'guardados': m.get('media_saved'), 'interacciones': m.get('media_reel_total_interactions'),
            'retencion3s': r1(None if skip is None else (1 - skip) * 100), 'vistaMedia': r1(avg),
            'duracion': r1(dur), 'retencion': r1(None if not dur else min(avg / dur * 100, 100)),
            'leads': leads, 'comentaristas': reales, 'medidoEn': a.hoy, 'fuenteMedicion': m.get('fuente') or 'windsor',
            'mediaId': m.get('media_id'), 'shortcode': sc, 'actualizado': a.hoy,
        }
        if m.get('fuente') == 'meta':
            # modo básico: Meta no da vistas ni retención; no se escriben ceros que no son reales
            for k in ('vistas', 'alcance', 'compartidos', 'guardados', 'interacciones', 'retencion3s', 'vistaMedia', 'retencion'):
                met.pop(k, None)
            if not coms:
                met.pop('leads', None); met.pop('comentaristas', None)
        if pid:
            w = {'op': 'update', 'collection': 'piezas', 'doc_id': pid, 'data': met}
            if pid in versiones: w['if_version'] = versiones[pid]
            if not p.get('link'): met['link'] = m.get('media_permalink')
            if p.get('estado') != 'Publicado': met['estado'] = 'Publicado'
            if not p.get('fecha'): met['fecha'] = fecha
            if not p.get('cta') and cta: met['cta'] = cta
            for kk in ex:
                if kk == 'obsAgregar': met['observaciones'] = p['observaciones']
                else: met[kk] = ex[kk]
            escrituras.append(w)
        else:
            pid = fecha + '-' + sc.lower().replace('-', '_')
            nuevo = dict(met, titulo=titulo_de_caption(m.get('media_caption')), canal=('carrusel' if (m.get('media_type') or '').upper() in ('CAROUSEL_ALBUM', 'IMAGE') else 'reel'), estado='Publicado',
                         fecha=fecha, link=m.get('media_permalink'), cta=cta, angulo='', formato='', intencion='',
                         hipotesis='', conclusion='', referencia='', pagina='', tipoYT='', creado=a.hoy,
                         historico=fecha < '2026-10-01',
                         observaciones='Cargada automáticamente desde Instagram (Windsor): falta ángulo y formato.')
            for kk, vv in ex.items():
                if kk == 'obsAgregar': nuevo['observaciones'] = (nuevo['observaciones'] + '\n' + vv).strip()
                else: nuevo[kk] = vv
            escrituras.append({'op': 'set', 'collection': 'piezas', 'doc_id': pid, 'data': nuevo})
            p = nuevo
        dias = (hoy - datetime.date.fromisoformat(fecha)).days
        ang = angulos.get(p.get('angulo') or '')
        filas.append(dict(met, id=pid, titulo=p.get('titulo'), fecha=fecha, dias=dias, cta=cta,
                          angulo=p.get('angulo') or '', formato=p.get('formato') or '',
                          rol=(ang or {}).get('funcion') or 'Sin ángulo', familia=(ang or {}).get('familia') or '',
                          historico=fecha < '2026-10-01', caption=(m.get('media_caption') or '')[:400]))

    # medianas
    maduras = sorted([f for f in filas if f['dias'] >= MIN_DIAS], key=lambda f: f['fecha'], reverse=True)[:VENTANA]
    def k(f, x):
        v = f.get(x)
        return v
    def tasas(f):
        v = f.get('vistas') or 0
        return {'leadsMil': ((f.get('leads') or 0) / v * 1000) if v and f.get('leads') is not None else None,
                'gcMil': (((f.get('guardados') or 0) + (f.get('compartidos') or 0)) / v * 1000) if v else None}
    for f in filas: f.update(tasas(f))
    claves = ['vistas', 'alcance', 'retencion3s', 'retencion', 'vistaMedia', 'leads', 'leadsMil', 'gcMil']
    base = {x: r1(med([f.get(x) for f in maduras]), 2) for x in claves}
    # los leads son escasos (la mediana suele dar 0): se usa el promedio
    for x in ('leads', 'leadsMil'):
        vs = [f.get(x) for f in maduras if f.get(x) is not None]
        base[x] = r1(sum(vs) / len(vs), 2) if vs else None
    roles = {}
    for rol in sorted({f['rol'] for f in filas}):
        g = [f for f in maduras if f['rol'] == rol]
        roles[rol] = {'n': len(g), **{x: r1(med([f.get(x) for f in g]), 2) for x in claves}}
        for x in ('leads', 'leadsMil'):
            vs = [f.get(x) for f in g if f.get(x) is not None]
            roles[rol][x] = r1(sum(vs) / len(vs), 2) if vs else None

    for f in filas:
        if f['dias'] < MIN_DIAS:
            f['veredictoSugerido'] = 'en curso'; continue
        vx = f.get('vistas') / base['vistas'] if base['vistas'] and f.get('vistas') is not None else None
        f['vistasX'] = r1(vx, 2)
        f['hookDif'] = r1(f.get('retencion3s') - base['retencion3s']) if f.get('retencion3s') is not None and base['retencion3s'] is not None else None
        f['retDif'] = r1(f.get('retencion') - base['retencion']) if f.get('retencion') is not None and base['retencion'] is not None else None
        lx = (f.get('leadsMil') / base['leadsMil']) if base['leadsMil'] and f.get('leadsMil') is not None else None
        f['leadsX'] = r1(lx, 2)
        # el rol del ángulo cambia qué se mira primero
        if f.get('vistas') is None and f.get('leads') is None:
            v = 'sin datos'   # modo básico (conector de Meta): sin vistas no hay veredicto
        elif f['rol'] == 'Conversión':
            if (f.get('leads') or 0) >= 3 and lx and lx >= 1.5: v = 'ganador'
            elif lx and lx >= 1: v = 'bien'
            elif f.get('leads') == 0 and (vx or 0) < 1: v = 'bajo'
            else: v = 'normal'
        else:
            if (vx or 0) >= 2: v = 'ganador'
            elif (vx or 0) >= 1.25 or (lx and lx >= 1.5 and f.get('leads') >= 3): v = 'bien'
            elif (vx or 0) < 0.8 and (f['hookDif'] or 0) < 0: v = 'bajo'
            else: v = 'normal'
        f['veredictoSugerido'] = v

    def agrupar(clave):
        out = {}
        for f in filas:
            if f['dias'] < MIN_DIAS or not f.get(clave): continue
            g = out.setdefault(f[clave], [])
            g.append(f)
        return {kk: {'n': len(g), 'vistas': med([x.get('vistas') for x in g]), 'retencion3s': r1(med([x.get('retencion3s') for x in g])),
                     'retencion': r1(med([x.get('retencion') for x in g])), 'leads': sum((x.get('leads') or 0) for x in g),
                     'leadsMil': r1(med([x.get('leadsMil') for x in g]), 2), 'piezas': [x['id'] for x in g]} for kk, g in out.items()}

    os.makedirs(a.salida, exist_ok=True)
    json.dump(escrituras, open(os.path.join(a.salida, 'escrituras.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump({'hoy': a.hoy, 'ventana': VENTANA, 'minDias': MIN_DIAS, 'nBase': len(maduras), 'base': base, 'roles': roles,
               'porAngulo': agrupar('angulo'), 'porFormato': agrupar('formato'), 'porRol': agrupar('rol'),
               'piezas': sorted(filas, key=lambda f: f['fecha'], reverse=True)},
              open(os.path.join(a.salida, 'stats.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(durs, open(os.path.join(a.salida, 'duraciones.json'), 'w'), indent=0)
    print(f"{len(filas)} reels · {sum(1 for w in escrituras if w['op']=='update')} piezas actualizadas · "
          f"{sum(1 for w in escrituras if w['op']=='set')} nuevas · base sobre {len(maduras)} reels")
    print('Medianas:', base)

if __name__ == '__main__':
    main()
