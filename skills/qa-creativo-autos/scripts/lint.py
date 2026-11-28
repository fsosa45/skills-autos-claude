#!/usr/bin/env python3
"""Control de calidad determinista de lo que escribe la agencia.

  python3 -I lint.py hooks archivo.md [--evitar "Otra Agencia,Otra Más"]
  python3 -I lint.py guion archivo.md [--evitar ...] [--propio]
  python3 -I lint.py copy  archivo.md [--evitar ...] [--unidad "Toyota Hilux SRV 2019"] [--otras-unidades "Corolla XEi,Amarok V6"]

Comprueba las reglas del método Programa MC que se pueden medir.
--evitar: nombres que no pueden aparecer (otras agencias o clientes).
--unidad y --otras-unidades: para comprobar que la bienvenida de WhatsApp nombre esta unidad y no otra.
--propio: contenido de tu propia marca (ahí el CTA con palabra clave es solo un aviso).
No reemplaza la lectura: lo que no se puede medir (si un atributo es fuerte de verdad, si un dato es
cierto) lo revisa una persona o el agente de QA. Sale con código 1 si hay ERRORES.
Formatos esperados: references/formatos.md
"""
import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

PL_CAR = 60   # primera línea: caracteres recomendados
PL_PAL = 12   # primera línea: palabras recomendadas
PL_ERR = 80   # primera línea: error desde
TIT_CAR = 40  # título
TARJ_CAR = 25 # tarjeta de carrusel


def sa(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def es_emoji(c):
    return unicodedata.category(c) == "So" or ord(c) >= 0x1F000 or c in "✅⚠❗‼✔❌"


def sin_emoji_inicial(t):
    t = t.strip()
    i = 0
    while i < len(t) and (es_emoji(t[i]) or t[i] in " ️‍"):
        i += 1
    return t[i:], i > 0 and any(es_emoji(c) for c in t[:i])


def limpiar(t):
    return t.strip().strip('"“”«»').strip()


class Informe:
    def __init__(self):
        self.f = []

    def add(self, nivel, regla, msg, linea=None):
        self.f.append((nivel, regla, msg, linea))

    def imprimir(self, nombre):
        orden = {"ERROR": 0, "AVISO": 1, "INFO": 2}
        errs = sum(1 for x in self.f if x[0] == "ERROR")
        avs = sum(1 for x in self.f if x[0] == "AVISO")
        print(f"# Control de calidad: {nombre}\n")
        if not self.f:
            print("Sin hallazgos.")
        else:
            print("| Nivel | Regla | Qué | Línea |\n|---|---|---|---|")
            for n, r, m, l in sorted(self.f, key=lambda x: (orden[x[0]], x[3] or 0)):
                print(f"| {n} | {r} | {m} | {l or ''} |")
        print(f"\n**{errs} error(es), {avs} aviso(s).** "
              + ("Hay que corregir antes de entregar." if errs else "Sin errores bloqueantes; revisá los avisos."))
        return 1 if errs else 0


def chequeos_globales(inf, lineas, evitar):
    otros = {sa(n.strip()): n.strip() for n in (evitar or "").split(",") if len(n.strip()) >= 3}
    avisados = set()
    for i, l in enumerate(lineas, 1):
        ls = sa(l)
        for alias, quien in otros.items():
            if re.search(rf"\b{re.escape(alias)}\b", ls) and (i, quien) not in avisados:
                avisados.add((i, quien))
                inf.add("ERROR", "Otros nombres", f"nombra a {quien}; usá «otra agencia del rubro»", i)
    pend = sorted(set(re.findall(r"\[[^\]\n]{2,40}\]", "\n".join(lineas))))
    if pend:
        inf.add("INFO", "Datos", "pendientes entre corchetes: " + ", ".join(pend))
    if any("⚠️" in l for l in lineas):
        inf.add("INFO", "Datos", "hay ⚠️ FALTA: no se entrega como final hasta resolverlos")


# ------------------------------------------------------------------ hooks
CAT = [("fin", ("financ", "oportun", "diferencial")), ("prod", ("product",)),
       ("pol", ("polemic", "curios")), ("loc", ("localiz",))]
HOOK = re.compile(r"^\s*(?:[-*]\s*)?\**H(\d{1,2})\**\s*[·|:\-—–]\s*([^·|:\-—–\n]+?)\s*[·|:\-—–]\s*(.+)$")
DATO_DEBIL = re.compile(r"\b(5|cinco) puertas\b|\bmanual\b|\bmotor 1[.,]0\b|\b1[.,]0\b", re.I)
DATO_POL = re.compile(r"\bkm\b|kil[oó]metr|mantenci|[uú]nico due[nñ]o|primer due[nñ]o", re.I)
LOC = re.compile(r"\bsi (sos|vivis|vivís|eres|vives|estas|estás) (de|en)\b", re.I)


def lint_hooks(texto, evitar):
    inf, lineas = Informe(), texto.splitlines()
    hooks = []
    for n, l in enumerate(lineas, 1):
        m = HOOK.match(l)
        if m:
            cat = next((c for c, claves in CAT if any(k in sa(m.group(2)) for k in claves)), None)
            hooks.append((int(m.group(1)), cat, limpiar(m.group(3)), n, m.group(2).strip()))
    if not hooks:
        inf.add("ERROR", "Formato", "no encontré hooks. Formato: `H1 · Financiación · \"texto\"` (ver references/formatos.md)")
        return inf, lineas
    cuentas = {c: sum(1 for h in hooks if h[1] == c) for c in ("fin", "prod", "pol", "loc")}
    if len(hooks) != 11:
        inf.add("AVISO", "Guiones·1", f"son {len(hooks)} hooks y la tanda es de 11 (3 financiación, 3 producto, 3 polémica, 2 localización)")
    for c, esperado, nom in (("pol", 3, "polémica/curiosidad"), ("loc", 2, "localización")):
        if cuentas[c] != esperado:
            inf.add("AVISO", "Guiones·1", f"{cuentas[c]} de {nom}; la tanda lleva {esperado}")
    vistos = {}
    for num, cat, t, n, rot in hooks:
        if cat is None:
            inf.add("AVISO", "Formato", f"H{num}: no reconozco el ángulo «{rot}»", n)
        if len(t.split()) > 15:
            inf.add("AVISO", "Guiones·hooks", f"H{num}: {len(t.split())} palabras; el hook entra en 3 segundos (máx. ~15)", n)
        if cat == "pol" and DATO_POL.search(t):
            inf.add("AVISO", "Guiones·2", f"H{num}: la polémica va por algo del modelo, no por km, mantenciones o único dueño", n)
        if cat in ("prod", "fin") and DATO_DEBIL.search(t):
            inf.add("AVISO", "Guiones·3", f"H{num}: puertas, caja o motor chico no son atributo fuerte; usá la razón que el público aprecia", n)
        if cat == "loc" and not (LOC.search(t) or "[" in t):
            inf.add("AVISO", "Guiones·4", f"H{num}: la localización sigue «Si sos de [zona] y buscás un auto [atributos], este [modelo] es para vos»", n)
        if cat == "fin" and re.search(r"\d", t) and "[" not in t:
            inf.add("INFO", "Guiones·6", f"H{num}: trae una cifra de entrega; confirmá que la pasó el cliente (si no, queda [entrega mínima])", n)
        clave = sa(" ".join(t.split()[:4]))
        if clave in vistos:
            inf.add("AVISO", "Guiones·hooks", f"H{num} empieza igual que H{vistos[clave]}; los hooks de un ángulo deben ser distintos", n)
        vistos.setdefault(clave, num)
    chequeos_globales(inf, lineas, evitar)
    return inf, lineas


# ------------------------------------------------------------------ guion
ETIQUETAS = re.compile(r"^\s*[-*]?\s*\**\s*(pantalla|se ve|texto en pantalla|puente|dice)\s*\**\s*:", re.I)
DURACION = re.compile(r"\bduraci[oó]n\b|~?\s*\b\d+\s*(s|seg|segundos)\b", re.I)
CTA_CLAVE = re.compile(r"\b(?i:escrib\w*)\s+[A-ZÁÉÍÓÚÑ]{3,}\b")


def lint_guion(texto, evitar, propio=False):
    inf, lineas = Informe(), texto.splitlines()
    for n, l in enumerate(lineas, 1):
        if ETIQUETAS.match(l):
            inf.add("ERROR", "Guiones·8", "el guion final lleva solo lo hablado: sin «Pantalla:», «Se ve», «Puente:» ni «Dice:»", n)
        if DURACION.search(l):
            inf.add("ERROR", "Guiones·8", "el guion final no lleva duración", n)
        if CTA_CLAVE.search(l):
            inf.add("AVISO" if propio else "ERROR", "Copy·3",
                    "CTA con palabra clave; en anuncios de autos va «escribinos por WhatsApp y agendá tu visita»", n)
    hablado = re.findall(r"[\"“«]([^\"”»]{3,})[\"”»]", texto)
    palabras = sum(len(h.split()) for h in hablado) if hablado else len(texto.split())
    inf.add("INFO", "Guion", f"{palabras} palabras habladas, unos {palabras / 2.5:.0f} s a 2,5 palabras por segundo (objetivo 20-40 s)")
    if palabras / 2.5 > 45:
        inf.add("AVISO", "Guiones·7", "el guion supera ~45 s; recortá")
    elif palabras / 2.5 < 15:
        inf.add("AVISO", "Guiones·7", "el guion dura menos de ~15 s; objetivo 20-40 s (¿falta el desarrollo o la financiación?)")
    if any(es_emoji(c) for h in hablado for c in h):
        inf.add("AVISO", "Copy·emojis", "hay emojis dentro de lo hablado; el guion hablado no lleva")
    chequeos_globales(inf, lineas, evitar)
    return inf, lineas


# ------------------------------------------------------------------ copy
def secciones(texto):
    out, actual = {}, None
    for n, l in enumerate(texto.splitlines(), 1):
        m = re.match(r"^##+\s*(.+?)\s*$", l)
        if m:
            t = sa(m.group(1))
            actual = next((k for k in ("primera linea", "cuerpo", "titulos", "descripcion", "bienvenida", "carrusel") if t.startswith(k)), None)
            out.setdefault(actual, []) if actual else None
        elif actual:
            out[actual].append((n, l))
    return out


def items(lineas):
    res = []
    for n, l in lineas:
        m = re.match(r"^\s*(?:\d+[.)]|[-*])\s*(.+)$", l)
        if m:
            res.append((n, limpiar(m.group(1))))
    return res


def tokens_distintivos(nombre):
    return {sa(w) for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]{4,}", nombre) if not w.isdigit()}


def lint_copy(texto, evitar, unidad, otras_unidades):
    inf, lineas = Informe(), texto.splitlines()
    sec = secciones(texto)
    if "primera linea" not in sec:
        inf.add("ERROR", "Formato", "falta la sección «## Primera línea» (ver references/formatos.md)")
    pl = items(sec.get("primera linea", []))
    if sec.get("primera linea") is not None and len(pl) < 3:
        inf.add("ERROR", "Copy·1", f"hay {len(pl)} opciones de primera línea y siempre van 3 de ángulos distintos")
    vistos = {}
    for n, t in pl:
        resto, emoji = sin_emoji_inicial(t)
        if not emoji:
            inf.add("ERROR", "Copy·1b", "la primera línea tiene que empezar con emoji", n)
        formato_1d = "🚘" in resto and ("💵" in resto or "|" in resto)
        if formato_1d:
            # Formato de un párrafo: gancho + 🚘 modelo + 💵 precio | facilidades.
            # Lo que tiene que ser breve es el gancho (antes del 🚘); el resto es la identificación.
            resto = resto.split("🚘")[0].strip()
            if re.search(r"\bkm\b", resto, re.I) and "reales" in sa(resto):
                resto = re.sub(r"\bkm\b", "", resto, flags=re.I)  # «39.000 KM REALES»: km bajos como atributo (regla 1d)
        if len(resto) > PL_ERR:
            inf.add("ERROR", "Copy·1b", f"{len(resto)} caracteres; máx. ~{PL_CAR}", n)
        elif len(resto) > PL_CAR or len(resto.split()) > PL_PAL:
            inf.add("AVISO", "Copy·1b", f"{len(resto)} caracteres y {len(resto.split())} palabras; apuntá a ~60 y ~10", n)
        if re.match(r"(mira|mirá|oportunidad)\b", sa(resto)):
            inf.add("AVISO", "Copy·1b", "no empezar con «Mirá este…» ni «Oportunidad…»", n)
        if "?" in resto and len(resto) > 40:
            inf.add("AVISO", "Copy·1b", "pregunta larga en la primera línea", n)
        if re.search(r"100\s?%", resto) and "financ" in sa(resto):
            inf.add("AVISO", "Copy·2", "financiación al 100 % al inicio: va en el cuerpo si la tienen todos los autos", n)
        if DATO_DEBIL.search(resto) or re.search(r"\bkm\b", resto, re.I):
            inf.add("AVISO", "Copy·1b", "dato débil (km, puertas, caja, motor chico) en el gancho: va a la línea de datos", n)
        k = sa(" ".join(resto.split()[:3]))
        if k in vistos:
            inf.add("AVISO", "Copy·1", "empieza igual que otra opción; deben ser de ángulos distintos", n)
        vistos.setdefault(k, n)
    cuerpo = sec.get("cuerpo", [])
    if "cuerpo" not in sec:
        inf.add("AVISO", "Formato", "falta la sección «## Cuerpo»")
    txt_cuerpo = "\n".join(l for _, l in cuerpo)
    if cuerpo and "whatsapp" not in sa(txt_cuerpo):
        inf.add("AVISO", "Copy·3", "el CTA no menciona WhatsApp")
    for n, l in cuerpo:
        if CTA_CLAVE.search(l):
            inf.add("ERROR", "Copy·3", "CTA con palabra clave; va «escribinos por WhatsApp y agendá tu visita»", n)
    tit = items(sec.get("titulos", []))
    if "titulos" not in sec:
        inf.add("AVISO", "Copy·5", "faltan los títulos (3-4 opciones de tipo distinto)")
    elif not 3 <= len(tit) <= 4:
        inf.add("AVISO", "Copy·5", f"{len(tit)} títulos; van 3 o 4 de tipo distinto")
    for n, t in tit:
        if len(t) > TIT_CAR:
            inf.add("AVISO", "Copy·5", f"título de {len(t)} caracteres; máx. ~{TIT_CAR}", n)
    for n, t in items(sec.get("carrusel", [])):
        if "·" in t:
            inf.add("AVISO", "Copy·6", "tarjeta de carrusel con «· ubicación»: títulos mucho más cortos", n)
        if len(t) > TARJ_CAR:
            inf.add("AVISO", "Copy·6", f"tarjeta de {len(t)} caracteres; mucho más corta", n)
    bien = sec.get("bienvenida")
    if bien is not None and unidad:
        mios = tokens_distintivos(unidad)
        ajenos = set()
        for otra in (otras_unidades or "").split(","):
            ajenos |= tokens_distintivos(otra) - mios
        tb = sa("\n".join(l for _, l in bien))
        otros = sorted(t for t in ajenos if re.search(rf"\b{re.escape(t)}\b", tb))
        if otros:
            inf.add("ERROR", "Copy·7", "la bienvenida nombra otra unidad (" + ", ".join(otros) + "); heredó el nombre de otro vehículo")
        if mios and not any(re.search(rf"\b{re.escape(t)}\b", tb) for t in mios):
            inf.add("AVISO", "Copy·7", "la bienvenida no nombra la unidad")
    elif bien is not None:
        inf.add("INFO", "Copy·7", "pasá --unidad (y --otras-unidades) para comprobar que la bienvenida nombre la unidad correcta")
    chequeos_globales(inf, lineas, evitar)
    return inf, lineas


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tipo", choices=["hooks", "guion", "copy"])
    ap.add_argument("archivo")
    ap.add_argument("--evitar", help="nombres separados por coma que no pueden aparecer")
    ap.add_argument("--unidad", help="nombre de la unidad del copy")
    ap.add_argument("--otras-unidades", help="otras unidades de la misma agencia, separadas por coma")
    ap.add_argument("--propio", action="store_true", help="contenido de tu propia marca")
    a = ap.parse_args()
    texto = Path(a.archivo).read_text(encoding="utf-8")
    inf, _ = {"hooks": lambda: lint_hooks(texto, a.evitar), "guion": lambda: lint_guion(texto, a.evitar, a.propio),
              "copy": lambda: lint_copy(texto, a.evitar, a.unidad, a.otras_unidades)}[a.tipo]()
    sys.exit(inf.imprimir(Path(a.archivo).name))
