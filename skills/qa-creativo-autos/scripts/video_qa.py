#!/usr/bin/env python3
"""Control técnico de un video de anuncio con ffmpeg.

  python3 -I video_qa.py video.mp4 [--cuadros carpeta] [--tipo anuncio|reel]

Mide lo que se puede medir: formato 9:16, audio, duración, volumen, silencios largos y si existe la versión
sin música. Lo que NO mide (texto del gancho, datos de la caja, carteles de otras automotoras, que la voz diga
el mismo precio que la ficha) se revisa mirando los cuadros que genera con --cuadros y leyendo la transcripción.
Sale con código 1 si hay ERRORES.
Usa ffmpeg y ffprobe del sistema. Para usar otra carpeta (por ejemplo, el compositor de Remotion), definí FFBIN.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

_FF = shutil.which("ffprobe")
BIN = Path(os.environ.get("FFBIN") or (Path(_FF).parent if _FF else "/usr/local/bin"))
LUFS_OBJETIVO, LUFS_TOL = -14.0, 1.5


def correr(args, **kw):
    env = dict(os.environ, DYLD_LIBRARY_PATH=str(BIN))
    return subprocess.run([str(BIN / args[0])] + args[1:], capture_output=True, text=True, env=env, **kw)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--cuadros", help="carpeta donde guardar 4 cuadros para revisar a ojo")
    ap.add_argument("--tipo", choices=["anuncio", "reel"], default="anuncio")
    a = ap.parse_args()
    v = Path(a.video)
    if not v.exists():
        sys.exit(f"No existe {v}")
    if not (BIN / "ffprobe").exists():
        sys.exit(f"No encuentro ffprobe en {BIN} (instalá ffmpeg o definí la variable FFBIN).")

    hall = []

    def add(n, regla, m):
        hall.append((n, regla, m))

    p = correr(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate",
                "-of", "json", str(v)])
    info = json.loads(p.stdout or "{}")
    vid = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    aud = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    mb = float(info.get("format", {}).get("size", 0) or 0) / 1e6
    if not vid:
        add("ERROR", "Formato", "no tiene pista de video")
    else:
        w, h = vid["width"], vid["height"]
        if w * 16 != h * 9:
            add("ERROR", "Formato", f"{w}x{h} no es vertical 9:16")
        elif (w, h) != (1080, 1920):
            add("AVISO", "Formato", f"{w}x{h}; el estándar es 1080x1920")
    if not aud:
        add("ERROR", "Audio", "no tiene pista de audio")
    if a.tipo == "anuncio" and dur:
        if dur > 45:
            add("AVISO", "Duración", f"{dur:.0f} s; los anuncios apuntan a 20-40 s")
        elif dur < 12:
            add("AVISO", "Duración", f"{dur:.0f} s; muy corto para un anuncio de unidad")

    lufs = None
    if aud:
        r = correr(["ffmpeg", "-hide_banner", "-nostats", "-i", str(v), "-vn", "-af",
                    f"loudnorm=I={LUFS_OBJETIVO}:TP=-1.5:LRA=11:print_format=json", "-c:a", "pcm_s16le", "-f", "null", "-"])
        m = re.search(r"\{.*?\}", r.stderr, re.S)
        if m:
            d = json.loads(m.group(0))
            lufs, tp = float(d["input_i"]), float(d["input_tp"])
            if abs(lufs - LUFS_OBJETIVO) > LUFS_TOL:
                add("AVISO", "Audio", f"volumen integrado {lufs:.1f} LUFS; la entrega va a {LUFS_OBJETIVO:.0f} LUFS (la regla habla de la voz; con música el integrado puede variar)")
            if tp > -1.0:
                add("AVISO", "Audio", f"pico real {tp:.1f} dBTP; puede saturar")
        s = correr(["ffmpeg", "-hide_banner", "-nostats", "-i", str(v), "-vn", "-af", "silencedetect=noise=-35dB:d=0.3",
                    "-c:a", "pcm_s16le", "-f", "null", "-"])
        sil = re.findall(r"silence_start: ([\d.]+)", s.stderr)
        if sil:
            add("AVISO", "Cortes", f"{len(sil)} silencio(s) de más de 0,3 s (desde {', '.join(f'{float(x):.1f}s' for x in sil[:6])}); la regla deja 0,1 s")

    cerca = [v.parent / "sin musica" / v.name, v.parent.parent / "sin musica" / v.name]
    hermanos = [f for f in v.parent.glob("*.mp4") if re.search(r"sin ?m[uú]sica", f.name, re.I) and f != v]
    if not re.search(r"sin ?m[uú]sica", str(v), re.I) and not any(c.exists() for c in cerca) and not hermanos:
        add("AVISO", "Entrega", "no encuentro la versión sin música (carpeta `finales/sin musica/` o archivo con «sin musica»); van siempre dos versiones")
    if mb > 150:
        add("AVISO", "Archivo", f"{mb:.0f} MB; pesado para subir")

    cuadros = []
    if a.cuadros and dur:
        out = Path(a.cuadros)
        out.mkdir(parents=True, exist_ok=True)
        for f in (0.08, 0.35, 0.65, 0.95):
            dest = out / f"{v.stem}_{int(f * 100):02d}.jpg"
            correr(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * f:.2f}", "-i", str(v), "-frames:v", "1", "-q:v", "5", str(dest)])
            if dest.exists():
                cuadros.append(dest)

    print(f"# Control técnico: {v.name}\n")
    print(f"{dur:.1f} s · {mb:.1f} MB" + (f" · {vid['width']}x{vid['height']}" if vid else "") + (f" · {lufs:.1f} LUFS" if lufs is not None else "") + "\n")
    if hall:
        print("| Nivel | Regla | Qué |\n|---|---|---|")
        for n, r, m in sorted(hall, key=lambda x: {"ERROR": 0, "AVISO": 1}[x[0]]):
            print(f"| {n} | {r} | {m} |")
    else:
        print("Sin hallazgos técnicos.")
    if cuadros:
        print("\nCuadros para revisar a ojo (gancho, caja de datos, carteles de otras automotoras, subtítulos):")
        for c in cuadros:
            print(f"- {c}")
    print("\nFalta revisar a mano: texto del gancho, caja de datos contra la ficha, la voz dice el mismo precio que la ficha, "
          "material sin carteles de otras automotoras, música aprobada.")
    sys.exit(1 if any(n == "ERROR" for n, _, _ in hall) else 0)


if __name__ == "__main__":
    main()
