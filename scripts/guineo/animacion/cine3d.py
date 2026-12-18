#!/usr/bin/env python3
"""Guineo Animación Cine 3D con pulido de Remotion y efectos Lottie.

Arma el corto final a partir de una carpeta de historia (como final-1930/):
  1. dibuja el fondo 3D solo (sin textos) cuadro a cuadro y guarda dónde está cada objeto clave,
  2. dibuja los textos y botones aparte, sobre transparente,
  3. pasa el fondo por Remotion (composición AnimacionCine): colorimetría de cine, viñeta, grano,
     luces de cine (light leaks) en cada corte y efectos Lottie propios pegados a la pelota, la moneda, el trofeo...,
  4. monta los textos encima de todo (así ningún efecto tapa una palabra) y la mezcla de audio a -14 LUFS,
  5. saca también la versión liviana para el celular (720x1280, 10-15 MB).

Uso:
  python3 -I cine3d.py final-1930 --audio ../../../lotes/audio/final-1930-mezcla.m4a --salida corto.mp4
  opciones: --fx fx1930.json  --trabajadores 2  --hasta 8 (solo los primeros segundos, para probar)
           --tramo 0/8 (solo una parte del fondo, para repartirlo entre varias máquinas de GitHub)

Necesita: google-chrome (o CHROME=ruta), python playwright, node con scripts/guineo/remotion instalado (npm ci) y ffmpeg.
"""
import argparse
import asyncio
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REMOTION = AQUI.parent / "remotion"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
ARGS_CHROME = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
FPS = 30


def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd)[:300], flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def preparar_web(carpeta: Path, web: Path):
    """Raíz del servidor: archivos de la historia + three.js + fuente + logo."""
    for f in carpeta.iterdir():
        if f.is_file():
            shutil.copy(f, web / f.name)
    shutil.copy(REMOTION / "public" / "Anton.ttf", web / "Anton.ttf")
    logo = AQUI / "estilos" / "logo.png"
    if logo.exists() and not (web / "logo.png").exists():
        shutil.copy(logo, web / "logo.png")
    nm = AQUI / "estilos" / "node_modules"
    if (nm / "three").exists():
        (web / "node_modules").symlink_to(nm, target_is_directory=True)
    else:
        sh(["npm", "i", "--silent", "--no-audit", "--no-fund", "--prefix", web, "three@0.170.0"])


def servir(web: Path):
    class Callado(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Callado, directory=str(web)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


async def trabajador(pw, url, cuadros, salida: Path, modo: str, anclas: dict, n_total: int, t0: float):
    b = await pw.chromium.launch(executable_path=CHROME, args=ARGS_CHROME)
    pg = await b.new_page(viewport={"width": 1080, "height": 1920})
    pg.set_default_timeout(180000)  # algunas tomas del estadio tardan más de 30 s por cuadro sin GPU
    await pg.goto(url)
    await pg.wait_for_function("window.ready===true", timeout=180000)
    await pg.evaluate("document.fonts.ready")
    for k, i in enumerate(cuadros):
        await pg.evaluate(f"window.frame({i / FPS})")
        if modo == "fondo":
            (salida / f"f-{i:05d}.jpg").write_bytes(await pg.screenshot(type="jpeg", quality=93))
            anclas[i] = await pg.evaluate("window.anclas()")
        else:
            (salida / f"u-{i:05d}.png").write_bytes(await pg.screenshot(type="png", omit_background=True))
        if k % 100 == 0:
            print(f"{modo}: cuadro {i}/{n_total} ({time.time() - t0:.0f} s)", flush=True)
    await b.close()


async def dibujar(base, html, n, carpeta_out: Path, modo: str, trabajadores: int, cuadros=None):
    from playwright.async_api import async_playwright

    q = "capa=fondo" if modo == "fondo" else "capa=ui&flash=0"
    anclas: dict = {}
    t0 = time.time()
    async with async_playwright() as pw:
        cuadros = list(range(n)) if cuadros is None else cuadros
        partes = [cuadros[w::trabajadores] for w in range(trabajadores)]
        await asyncio.gather(*[trabajador(pw, f"{base}/{html}?{q}", p, carpeta_out, modo, anclas, n, t0) for p in partes])
    print(f"{modo}: {len(cuadros)} cuadros en {time.time() - t0:.0f} s", flush=True)
    return anclas


def resolver_fx(fx_lista, anclas, n):
    """Convierte 'sigue' en posiciones de pantalla usando lo que guardó el dibujo 3D."""
    out = []
    for c in fx_lista:
        c = dict(c)
        i0 = min(n - 1, max(0, round(c["t"] * FPS)))
        nombres = c.pop("sigue", None)
        seguir = c.pop("seguir", False)
        dx, dy = c.pop("dx", 0), c.pop("dy", 0)
        if c["t"] * FPS >= n:
            continue
        if nombres:
            elegido = next((nm for nm in nombres if nm in anclas.get(i0, {})), None)
            if elegido:
                x, y = anclas[i0][elegido]
                c["x"], c["y"] = x + dx, y + dy
                if seguir:
                    dur = c.get("dur", 1.0)
                    pista, ult = [], [c["x"], c["y"]]
                    for i in range(i0, min(n, i0 + round(dur * FPS) + 1)):
                        p = anclas.get(i, {}).get(elegido)
                        if p:
                            ult = [p[0] + dx, p[1] + dy]
                        pista.append(ult)
                    c["pista"] = pista
            else:
                print(f"aviso: {c['tipo']} en {c['t']} s no encontró {nombres}; queda en x,y", flush=True)
        out.append(c)
    return out


def loudnorm(audio: Path, dur: float, wav: Path):
    """Mezcla a -14 LUFS en dos pasadas, estéreo 48 kHz, del largo exacto del video."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    f = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
         f"aresample=48000,apad,atrim=0:{dur:.3f}")
    sh(["ffmpeg", "-v", "error", "-y", "-i", audio, "-af", f, "-ac", "2", wav])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--html")
    ap.add_argument("--guion")
    ap.add_argument("--fx")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--trabajadores", type=int, default=2)
    ap.add_argument("--hasta", type=float, default=0)
    ap.add_argument("--trabajo", help="carpeta para cuadros intermedios (se puede reusar)")
    ap.add_argument("--tramo", help="i/k: dibuja solo el fondo de los cuadros i, i+k, i+2k... y termina "
                    "(para repartir el dibujo entre varias máquinas; después se juntan en --trabajo)")
    a = ap.parse_args()

    carpeta = (AQUI / a.carpeta) if not Path(a.carpeta).is_absolute() else Path(a.carpeta)
    html = a.html or next(p.name for p in carpeta.glob("*.html"))
    guion = json.loads((carpeta / (a.guion or next(p.name for p in carpeta.glob("guion*.json")))).read_text())
    fxdef = json.loads((carpeta / (a.fx or next(p.name for p in carpeta.glob("fx*.json")))).read_text())
    dur = a.hasta or guion["total"]
    n = math.ceil(dur * FPS)
    salida = Path(a.salida).resolve()
    salida.parent.mkdir(parents=True, exist_ok=True)

    trabajo = Path(a.trabajo or tempfile.mkdtemp(prefix="cine3d-")).resolve()
    web, fondo, ui = trabajo / "web", trabajo / "fondo", trabajo / "ui"
    for d in (web, fondo, ui):
        d.mkdir(parents=True, exist_ok=True)
    if not (web / html).exists():
        preparar_web(carpeta, web)
    srv, base = servir(web)

    if a.tramo:
        i, k = (int(x) for x in a.tramo.split("/"))
        anclas = asyncio.run(dibujar(base, html, n, fondo, "fondo", a.trabajadores, list(range(i, n, k))))
        (trabajo / f"anclas-{i}.json").write_text(json.dumps({str(c): v for c, v in sorted(anclas.items())}))
        srv.shutdown()
        return

    anc_path = trabajo / "anclas.json"
    partes = sorted(trabajo.glob("anclas-*.json"))
    if not anc_path.exists() and partes:
        junto = {}
        for p in partes:
            junto.update(json.loads(p.read_text()))
        anc_path.write_text(json.dumps(junto))
    if len(list(fondo.glob("f-*.jpg"))) < n or not anc_path.exists():
        anclas = asyncio.run(dibujar(base, html, n, fondo, "fondo", a.trabajadores))
        anc_path.write_text(json.dumps({str(k): v for k, v in sorted(anclas.items())}))
    anclas = {int(k): v for k, v in json.loads(anc_path.read_text()).items()}
    if len(list(ui.glob("u-*.png"))) < n:
        asyncio.run(dibujar(base, html, n, ui, "ui", max(1, a.trabajadores)))
    srv.shutdown()

    cortes = [l["ini"] for l in guion["lineas"][1:] if l["ini"] < dur]
    props = {
        "frames": n,
        "fps": FPS,
        "fondo": "fondo",
        "ext": "jpg",
        "cortes": cortes,
        "fx": resolver_fx(fxdef["fx"], anclas, n),
        "grado": fxdef["grado"],
        "leak": fxdef.get("leak", {"dur": 0.7, "opacidad": 0.55}),
        "sombraTitular": fxdef.get("sombraTitular", 0.35),
    }
    (trabajo / "props.json").write_text(json.dumps(props))
    pulido = trabajo / "pulido.mp4"
    sh(["node", REMOTION / "render_animacion.mjs", trabajo / "props.json", fondo, pulido], cwd=REMOTION)

    wav = trabajo / "mezcla.wav"
    loudnorm(Path(a.audio).resolve(), n / FPS, wav)
    sh(["ffmpeg", "-v", "error", "-y", "-i", pulido, "-framerate", FPS, "-i", ui / "u-%05d.png", "-i", wav,
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M", "-bufsize", "24M", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", salida])

    # Versión liviana para el celular (regla 18/12: H.264 high, yuv420p, faststart, AAC, 10-15 MB).
    cel = salida.with_name(salida.stem + "-celular.mp4")
    log = trabajo / "pase"
    comun = ["-vf", "scale=720:1280", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-b:v", "2200k",
             "-passlogfile", log]
    sh(["ffmpeg", "-v", "error", "-y", "-i", salida, *comun, "-pass", "1", "-an", "-f", "mp4", "/dev/null"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", salida, *comun, "-pass", "2", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", cel])
    for p in (salida, cel):
        print(f"listo: {p} ({p.stat().st_size / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
