#!/usr/bin/env python3
"""Anuncios de Meta -> piezas del Tablero de contenido (sección Anuncios).

Uso:
  python3 anuncios.py --ads ads1.json [ads2.json ...] --piezas <dir piezas> --versiones versiones.json \
      --cuenta "Nombre de la cuenta" --hoy AAAA-MM-DD --salida <dir>

--ads: lo que devuelve el conector de Meta Ads (ads_get_ad_entities, level "ad", date_preset "maximum"),
       guardado tal cual (uno o varios archivos si hubo páginas).
Sale:
  escrituras.json  -> set de anuncios nuevos y update de métricas de los que ya están (con if_version)
  resumen.json     -> promedio por objetivo, conteo de veredictos, mejores y peores, y totales por campaña
La lectura (qué se probó, por qué funcionó) la escribe Claude encima: el script solo pone números y un
diagnóstico base que Claude mejora en los anuncios que importan.

Veredicto (mismos criterios que el tablero original):
  conversaciones (WhatsApp/Messenger/Instagram Direct), 20 o más: ganador si cuesta menos que el promedio,
      normal si menos de 1,5x, si no perdedor
  visitas al perfil, 100 o más: ganador < 0,8x promedio; normal < 1,5x; si no perdedor. 50 a 99: perdedor si >= 1,5x
  cualquier objetivo: perdedor si gastó como para 3 resultados promedio y trajo un tercio menos de lo esperado
  el resto: "sin datos" (muestra chica)
"""
import argparse, glob, json, os, re, unicodedata
from collections import Counter, defaultdict

OBJ = [  # (texto en el indicador de resultados, clave, nombre en el tablero, unidad)
    ('messaging_conversation_started', 'whatsapp', 'Conversaciones por WhatsApp', 'conversaciones'),
    ('profile_visit', 'perfil', 'Visitas al perfil', 'visitas al perfil'),
    ('lead', 'formulario', 'Formulario de Meta', 'formularios'),
    ('purchase', 'compra', 'Compras', 'compras'),
    ('link_click', 'trafico', 'Clics al sitio', 'clics'),
]


def num(x):
    if isinstance(x, dict):
        x = x.get('value')
    try:
        return float(str(x).replace('%', '').replace(',', '.'))
    except Exception:
        return 0.0


def cargar(paths):
    out = []
    for p in paths:
        for f in glob.glob(p):
            d = json.load(open(f, encoding='utf8'))
            if isinstance(d, dict):
                d = d.get('ad_entities', d.get('data', d))
            if isinstance(d, str):
                d = json.loads(d)
            out += d if isinstance(d, list) else []
    return out


def objetivo(a):
    ind = ((a.get('results') or {}).get('indicator') or '').lower()
    for k, clave, nombre, unidad in OBJ:
        if k in ind:
            return clave, nombre, unidad
    return 'otro', 'Otro objetivo', 'resultados'


def resultados(a):
    vals = (a.get('results') or {}).get('values') or []
    return int(sum(num(v.get('value')) for v in vals)) if vals else 0


def money(n, mon):
    s = f"{round(n):,}".replace(',', '.')
    return ('$' + s) if mon in ('ARS', 'CLP', 'UYU', 'MXN', 'COP', 'USD', '') else f"{s} {mon}"


def slug(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ads', nargs='+', required=True)
    ap.add_argument('--piezas', default='')
    ap.add_argument('--versiones', default='')
    ap.add_argument('--cuenta', default='')
    ap.add_argument('--hoy', required=True)
    ap.add_argument('--salida', required=True)
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    ads = [x for x in cargar(a.ads) if num(x.get('amount_spent')) > 0]
    piezas = {}
    if a.piezas and os.path.isdir(a.piezas):
        for f in glob.glob(os.path.join(a.piezas, '*.json')):
            d = json.load(open(f, encoding='utf8'))
            d = d.get('data', d)
            piezas[os.path.basename(f)[:-5]] = d
    por_meta = {}
    for pid, p in piezas.items():
        for i in (p.get('metaIds') or []):
            por_meta[str(i)] = pid
    versiones = json.load(open(a.versiones)) if a.versiones and os.path.exists(a.versiones) else {}

    filas = []
    for x in ads:
        clave, nombre, unidad = objetivo(x)
        imp = int(num(x.get('impressions')))
        filas.append(dict(
            id=str(x.get('id')), titulo=re.sub(r'^\s*[ÁA]ngulo\s+', '', x.get('name') or 'Anuncio sin nombre'),
            campana=x.get('campaign_name') or '', conjunto=x.get('adset_name') or '', fecha=(x.get('created_time') or '')[:10],
            estadoMeta=x.get('effective_status') or '', obj=clave, objetivo=nombre, unidad=unidad,
            moneda=(x.get('amount_spent') or {}).get('unit', '') if isinstance(x.get('amount_spent'), dict) else '',
            inv=num(x.get('amount_spent')), imp=imp, alcance=int(num(x.get('reach'))), ctr=num(x.get('ctr')),
            frec=num(x.get('frequency')), res=resultados(x), thru=num(x.get('video_thruplay_watched_actions')),
            vmedia=num(x.get('video_avg_time_watched_actions'))))

    prom = {}
    for o in {f['obj'] for f in filas}:
        g = [f for f in filas if f['obj'] == o]
        r = sum(f['res'] for f in g)
        prom[o] = (sum(f['inv'] for f in g) / r) if r else None

    escrituras, docs = [], []
    for f in filas:
        av, inv, res = prom.get(f['obj']), f['inv'], f['res']
        c = inv / res if res else None
        esperado = inv / av if av else 0
        if f['obj'] == 'whatsapp' and res >= 20:
            ver = 'ganador' if c < av else ('normal' if c < 1.5 * av else 'perdedor')
        elif f['obj'] == 'perfil' and res >= 100:
            ver = 'ganador' if c < 0.8 * av else ('normal' if c < 1.5 * av else 'perdedor')
        elif f['obj'] == 'perfil' and res >= 50:
            ver = 'perdedor' if c >= 1.5 * av else 'normal'
        elif f['obj'] not in ('whatsapp', 'perfil') and res >= 20 and av:
            ver = 'ganador' if c < 0.8 * av else ('normal' if c < 1.5 * av else 'perdedor')
        elif esperado >= 3 and res <= esperado / 1.5:
            ver = 'perdedor'
        else:
            ver = 'sin datos'
        m = f['moneda']
        x = (c / av) if (c and av) else None
        rel = ''
        if x:
            rel = 'en línea con el promedio' if abs(x - 1) < 0.03 else (
                f"{abs(round((1 - x) * 100))} % debajo del promedio" if x < 1 else f"{round((x - 1) * 100)} % arriba del promedio")
        rs = f"{res:,}".replace(',', '.')
        if ver == 'ganador':
            dg = f"{rs} {f['unidad']} a {money(c, m)} cada una, {rel} ({money(av, m)}). CTR {str(round(f['ctr'], 2)).replace('.', ',')} %."
        elif ver == 'normal':
            dg = f"{rs} {f['unidad']} a {money(c, m)}, {rel} ({money(av, m)}). Rindió, pero no se destacó."
        elif ver == 'perdedor':
            dg = f"Gastó {money(inv, m)} y trajo {rs} {f['unidad']}" + (f" a {money(c, m)} cada una, {str(round(x, 1)).replace('.', ',')} veces el promedio." if res and x else ".") + " No convenció."
        else:
            dg = f"Gastó {money(inv, m)} y trajo {rs} {f['unidad']}" + (f" a {money(c, m)} cada una" if res else '') + ": muestra chica para decidir."
        met = {'inversion': round(inv), 'impresiones': f['imp'], 'alcance': f['alcance'], 'ctr': round(f['ctr'], 2),
               'cpm': round(inv / f['imp'] * 1000) if f['imp'] else None, 'frecuencia': round(f['frec'], 2) if f['frec'] else None,
               'resultados': res, 'costoResultado': round(c) if c else None,
               'thruplay': round(100 * f['thru'] / f['imp'], 1) if f['imp'] else None,
               'vistaMedia': round(f['vmedia'], 1) if f['vmedia'] else None,
               'veredicto': ver, 'medidoEn': a.hoy, 'actualizado': a.hoy, 'estadoMeta': f['estadoMeta']}
        pid = por_meta.get(f['id'])
        if pid:
            p = piezas[pid]
            # el diagnóstico se renueva solo si no lo editó nadie (misma fecha de diagnóstico que la última medición)
            if not p.get('diagnostico') or p.get('diagnosticoFecha') == p.get('medidoEn'):
                met.update(diagnostico=dg, diagnosticoFecha=a.hoy)
            w = {'op': 'update', 'collection': 'piezas', 'doc_id': pid, 'data': met}
            if pid in versiones:
                w['if_version'] = versiones[pid]
            escrituras.append(w)
        else:
            pid = 'ad-' + f['id']
            doc = dict(met, titulo=f['titulo'], canal='anuncio', estado='Publicado', fecha=f['fecha'], objetivo=f['objetivo'],
                       campana=f['campana'], conjuntos=[f['conjunto']] if f['conjunto'] else [], metaIds=[f['id']],
                       cuenta=a.cuenta, moneda=m, diagnostico=dg, diagnosticoFecha=a.hoy, anguloAd='', gancho='',
                       fuenteMedicion='meta', creado=a.hoy)
            escrituras.append({'op': 'set', 'collection': 'piezas', 'doc_id': pid, 'data': doc})
        docs.append(dict(f, veredicto=ver, costo=c))

    por_camp = defaultdict(lambda: {'n': 0, 'inversion': 0, 'resultados': 0})
    for d in docs:
        pc = por_camp[d['campana']]
        pc['n'] += 1; pc['inversion'] += round(d['inv']); pc['resultados'] += d['res']
    ordenados = sorted([d for d in docs if d['costo']], key=lambda d: d['costo'])
    resumen = {
        'hoy': a.hoy, 'anuncios': len(docs), 'moneda': docs[0]['moneda'] if docs else '',
        'inversionTotal': round(sum(d['inv'] for d in docs)),
        'promedioPorObjetivo': {k: round(v) if v else None for k, v in prom.items()},
        'veredictos': Counter(d['veredicto'] for d in docs),
        'mejores': [{'titulo': d['titulo'], 'campana': d['campana'], 'costo': round(d['costo']), 'resultados': d['res']} for d in ordenados if d['veredicto'] == 'ganador'][:5],
        'peores': [{'titulo': d['titulo'], 'campana': d['campana'], 'inversion': round(d['inv']), 'resultados': d['res']} for d in docs if d['veredicto'] == 'perdedor'][:5],
        'campanas': por_camp,
    }
    json.dump(escrituras, open(os.path.join(a.salida, 'escrituras.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(resumen, open(os.path.join(a.salida, 'resumen.json'), 'w'), ensure_ascii=False, indent=1)
    print(f"{len(docs)} anuncios · {sum(1 for w in escrituras if w['op'] == 'set')} nuevos · "
          f"{sum(1 for w in escrituras if w['op'] == 'update')} actualizados · veredictos {dict(resumen['veredictos'])}")


if __name__ == '__main__':
    main()
