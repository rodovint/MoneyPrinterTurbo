"""Guineo Animación: anima ilustraciones (plastilina) sobre la voz de Mui. Vertical 1080x1920, 25 fps.

Uso: python scripts/guineo/animacion/animar.py corto.json salida.mp4
corto.json:
{
 "voz": "lotes/audio/berna.m4a",
 "tramos": [[3.99, 10.07], [11.4, 16.74], ...],            tramos de la grabación, en orden (s)
 "silencios": {"46.93": 1.0},                              silencio extra a insertar DESPUÉS de ese segundo de la grabación
 "escenas": [ {"t": 3.99, "img": "ruta.png", "mov": "zoom_in|zoom_out|pan_izq|pan_der|sacudon", "lluvia": true,
               "texto": "BERNA · 1954", "marcador": ["HUN", 2, "BRA", 0], "efecto": "apagon|flash|camara_lenta|sangre",
               "titulo": "LA BATALLA DE BERNA", "sfx": ["trueno","silbato","golpe","redoble","sirena","zumbido","click","whoosh","patada"]} ],
 "subtitulos": [[3.99, 10.07, "En 1954…"], ...],          opcional (tiempos de la grabación)
 "color": "#F6C90E"
}
"""
import json, math, os, subprocess, sys, tempfile, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
FD = os.path.join(os.path.dirname(AQUI), "fonts")
W, H, FPS, SR = 1080, 1920, 25, 44100
ANTON = lambda n: ImageFont.truetype(os.path.join(FD, "Anton.ttf"), n)
NEG = lambda n: ImageFont.truetype(os.path.join(FD, "InterDisplay-Black.otf"), n)
MONO = lambda n: ImageFont.truetype(os.path.join(FD, "DejaVuSansMono-Bold.ttf"), n)
rng = np.random.default_rng(54)
VOZ_REDES = ("highpass=f=90,lowpass=f=11000,afftdn=nf=-28:tn=1,"
             "agate=threshold=0.025:ratio=2.5:attack=3:release=90,"
             "equalizer=f=250:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1.0:g=3,equalizer=f=7500:t=q:w=1.5:g=-2,"
             "acompressor=threshold=-22dB:ratio=4:attack=4:release=70:makeup=6,"
             "loudnorm=I=-15:TP=-1.5:LRA=5")


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def leer(ruta):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


# ---------- efectos de sonido sintetizados (sin derechos) ----------
def sfx(nombre):
    t = np.arange(int(SR * 1.6)) / SR
    n = lambda: rng.standard_normal(len(t)).astype(np.float32)
    if nombre == "trueno":
        s = np.convolve(n(), np.ones(400) / 400, "same") * np.exp(-t * 1.6) * 3.5
    elif nombre == "silbato":
        t = t[: int(SR * 0.9)]; s = np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 38 * t)) * t) * 0.35 * np.minimum(1, t * 30) * np.minimum(1, (0.9 - t) * 10)
    elif nombre == "golpe":
        t = t[: int(SR * 0.7)]; s = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 18)) * t) * np.exp(-t * 6) * 1.2
    elif nombre == "patada":
        t = t[: int(SR * 0.25)]; s = (np.sin(2 * np.pi * 140 * t) * 0.8 + rng.standard_normal(len(t)) * 0.4) * np.exp(-t * 28)
    elif nombre == "redoble":
        t = t[: int(SR * 1.4)]; s = rng.standard_normal(len(t)) * (0.5 + 0.5 * (np.sin(2 * np.pi * 22 * t) > 0)) * np.minimum(1, t / 1.2) * 0.35
    elif nombre == "sirena":
        s = np.sin(2 * np.pi * (650 + 250 * np.sin(2 * np.pi * 1.2 * t)) * t) * 0.18 * np.minimum(1, t * 4) * np.minimum(1, (1.6 - t) * 4)
    elif nombre == "zumbido":
        s = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.18 * (0.6 + 0.4 * (rng.random(len(t)) > 0.02))
    elif nombre == "click":
        t = t[: int(SR * 0.08)]; s = rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.9
    elif nombre == "patadas":
        s = sum(np.roll(np.pad(sfx("patada"), (0, len(t))), int(SR * k))[: len(t)] for k in (0.0, 0.35, 0.6, 1.0))
    else:  # whoosh
        t = t[: int(SR * 0.5)]; s = np.convolve(rng.standard_normal(len(t)), np.ones(30) / 30, "same") * np.sin(np.pi * t / 0.5) ** 2 * 0.9
    return np.asarray(s, np.float32)


def lluvia_capa(k):
    """Capa de lluvia animada (RGBA)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(k % 25)
    for _ in range(170):
        x = r.integers(0, W); y = (r.integers(0, H) + k * 55) % H
        d.line([x, y, x - 8, y + 46], fill=(220, 230, 255, 120), width=2)
    return im


def cuadro(base, mov, q):
    """Paneo / zoom de la ilustración (base ya escalada a 1.18x)."""
    bw, bh = base.size
    z = {"zoom_in": 1 + 0.12 * q, "zoom_out": 1.12 - 0.12 * q}.get(mov, 1.06)
    cw, ch = int(W * 1.18 / z), int(H * 1.18 / z)
    cx = bw / 2 + {"pan_izq": (0.5 - q), "pan_der": (q - 0.5)}.get(mov, 0) * (bw - cw) * 0.9
    cy = bh / 2
    if mov == "sacudon":
        cx += math.sin(q * 90) * 14 * (1 - q); cy += math.cos(q * 70) * 10 * (1 - q)
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    return base.crop(box).resize((W, H), Image.BILINEAR)


_prof = {}


def frames_video(ruta, n):
    """Clip animado (imagen→video) ajustado a n cuadros: lo frena hasta 0,6x y, si aún falta, lo hace ida y vuelta."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
                               capture_output=True, text=True).stdout.strip() or 4)
    necesita = n / FPS
    vel = max(0.6, min(1.0, dur / necesita))
    filtro = f"[0:v]setpts=PTS/{vel:.3f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.6[v0]"
    if dur / vel < necesita:  # ida y vuelta
        filtro += ";[v0]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,loop=loop=-1:size=32767[v]"
    else:
        filtro += ";[v0]null[v]"
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", ruta, "-filter_complex", filtro, "-map", "[v]", "-frames:v", str(n),
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    ultimo = None
    for _ in range(n):
        b = pr.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            ultimo = Image.frombytes("RGB", (W, H), b)
        yield ultimo if ultimo is not None else Image.new("RGB", (W, H))
    pr.stdout.close(); pr.wait()


def frames_clip(ruta, n, desde=0.0, maximo=3.0):
    """Clip real que manda Mui (opción 3 de Guineo Rebobina): velocidad normal, máximo 3 s; después se congela."""
    m_ = min(n, int(maximo * FPS))
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(desde), "-i", ruta, "-t", str(maximo), "-vf",
                           f"fps={FPS},scale=1000:562:force_original_aspect_ratio=increase,crop=1000:562", "-frames:v", str(m_),
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    ultimo = None
    for k in range(n):
        if k < m_:
            b = pr.stdout.read(1000 * 562 * 3)
            if len(b) == 1000 * 562 * 3:
                ultimo = Image.frombytes("RGB", (1000, 562), b)
        yield ultimo if ultimo is not None else Image.new("RGB", (1000, 562))
    pr.stdout.close(); pr.wait()


def tv_vieja(clip_im, credito):
    """Clip horizontal dentro de un televisor viejo, sobre fondo oscuro, con el crédito debajo."""
    fr = Image.new("RGBA", (W, H), (16, 14, 18, 255)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle([20, 560, W - 20, 1260], 60, fill=(58, 44, 32, 255), outline=(25, 18, 12), width=10)
    d.rounded_rectangle([40, 579, W - 40, 1161], 40, fill=(0, 0, 0, 255))
    fr.paste(clip_im, (40, 589))
    for x in (W - 220, W - 140):
        d.ellipse([x, 1180, x + 56, 1236], fill=(30, 22, 16), outline=(120, 100, 70), width=4)
    if credito:
        d.text((W / 2, 1300), "Imágenes: " + credito, font=NEG(40), fill=(230, 230, 220), anchor="mm")
    return fr


def preparar_25d(base, ruta_depth):
    """Base (ya escalada a 1.18x) + mapa de profundidad del mismo encuadre (0 lejos, 1 cerca)."""
    d = Image.open(ruta_depth).convert("L").resize(base.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    D = np.asarray(d).astype(np.float32) / 255.0
    D = (D - D.min()) / max(1e-6, D.max() - D.min())
    return np.asarray(base), D


def cuadro_25d(arr, D, mov, q, t):
    """Cámara 2.5D: lo cercano se desplaza más que el fondo, con vaivén y 'hervor' de stop-motion (a 12 cuadros/s)."""
    bh, bw = D.shape
    tq = math.floor(t * 12.5) / 12.5  # animación "en dos" como la plastilina
    z = {"zoom_in": 1 + 0.10 * q, "zoom_out": 1.10 - 0.10 * q}.get(mov, 1.04)
    cw, ch = W * 1.18 / z / 1.18, H * 1.18 / z / 1.18
    ox = (bw - cw * 1.0) / 2 + {"pan_izq": (0.5 - q), "pan_der": (q - 0.5)}.get(mov, 0) * (bw - cw) * 0.8
    oy = (bh - ch) / 2
    ys = (np.arange(H, dtype=np.float32) * (ch / H) + oy)
    xs = (np.arange(W, dtype=np.float32) * (cw / W) + ox)
    X, Y = np.meshgrid(xs, ys)
    Dv = D[np.clip(Y.astype(np.int32), 0, bh - 1), np.clip(X.astype(np.int32), 0, bw - 1)]
    # paralaje: el desplazamiento de cámara mueve más lo cercano
    par = {"pan_izq": -1, "pan_der": 1}.get(mov, 0.6) * (q - 0.5) * 70
    X = X - Dv * par
    Y = Y - Dv * (q - 0.5) * 22
    # vaivén suave de los muñecos (solo lo cercano) + hervor de stop-motion
    r = np.random.default_rng(int(tq * 100))
    X = X + (Dv ** 2) * (5 * np.sin(2 * np.pi * (tq * 0.9 + Y / 420.0))) + r.normal(0, 0.6)
    Y = Y + (Dv ** 2) * (3 * np.sin(2 * np.pi * (tq * 0.7 + X / 520.0))) + r.normal(0, 0.6)
    if mov == "sacudon":
        X += math.sin(q * 90) * 14 * (1 - q); Y += math.cos(q * 70) * 10 * (1 - q)
    xi = np.clip(X.astype(np.int32), 0, bw - 1); yi = np.clip(Y.astype(np.int32), 0, bh - 1)
    return Image.fromarray(arr[yi, xi])


MESES = ["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"]
AMARILLO = (246, 201, 14)


def calendario_img(cal):
    """Portada de Guineo Rebobina (Mui 29/11): recorte de la portada de "El Guineo Vespertino" con la fecha.
    cal = {"mes": "NOVIEMBRE", "dia": 7, "anio": 2001, "ciudad": "Quito", "titular": "¿Se rompe la maldición?"}"""
    import datetime
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    mes = str(cal.get("mes", "")).upper(); dia = int(cal.get("dia", 1)); anio = int(cal.get("anio", 2000))
    try:
        sem = dias[datetime.date(anio, MESES.index(mes) + 1, dia).weekday()]
    except (ValueError, IndexError):
        sem = ""
    im = Image.new("RGBA", (W, H), (20, 18, 22, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(28, 26, 30), width=2)
    pw, ph = 860, 900
    pap = Image.new("RGBA", (pw, ph), (236, 228, 204, 255)); dp = ImageDraw.Draw(pap)
    t_ = "EL GUINEO VESPERTINO"; fz = 92
    while dp.textlength(t_, font=ANTON(fz)) > pw - 70:
        fz -= 4
    dp.text((pw / 2, 75), t_, font=ANTON(fz), fill=(20, 20, 20), anchor="mm")
    dp.line([(40, 135), (pw - 40, 135)], fill=(20, 20, 20), width=5)
    linea = ", ".join(x for x in [cal.get("ciudad", ""), f"{sem} {dia} de {mes.lower()} de {anio}".strip()] if x)
    dp.text((pw / 2, 170), linea[:1].upper() + linea[1:], font=NEG(34), fill=(60, 60, 60), anchor="mm")
    dp.line([(40, 205), (pw - 40, 205)], fill=(20, 20, 20), width=2)
    dp.text((pw / 2, 320), f"{dia} {mes[:3]}", font=ANTON(210), fill=(180, 25, 30), anchor="mm")
    dp.text((pw / 2, 500), str(anio), font=ANTON(180), fill=(20, 20, 20), anchor="mm")
    y_ = 640
    if cal.get("titular"):
        tx = str(cal["titular"]).upper(); fz = 64
        while dp.textlength(tx, font=ANTON(fz)) > pw - 90 and fz > 36:
            fz -= 4
        dp.text((pw / 2, y_), tx, font=ANTON(fz), fill=(20, 20, 20), anchor="mm"); y_ += 70
    for yy in range(y_, ph - 40, 28):
        dp.line([(60, yy), (pw - 60, yy)], fill=(150, 145, 130), width=9)
    pap = pap.rotate(4, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(pap, (W // 2 - pap.width // 2, 560))
    ImageDraw.Draw(im).text((W / 2, 480), "UN DÍA COMO HOY…", font=ANTON(96), fill=AMARILLO, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    return im.convert("RGB")


_RUIDO = [np.random.default_rng(i).normal(0, 9, (H, W)).astype(np.float32) for i in range(6)]


def vhs(arr, k, calido=True):
    """Look de cinta VHS: color cálido, canales corridos, grano, rayas y una línea que se arrastra."""
    if calido:
        g = arr.mean(2, keepdims=True); arr = arr * 0.65 + g * 0.35; arr *= np.array([1.07, 1.0, 0.88], np.float32)
    arr = np.stack([np.roll(arr[..., 0], 6, 1), arr[..., 1], np.roll(arr[..., 2], -6, 1)], 2)
    arr += _RUIDO[k % 6][..., None]
    arr[::4] *= 0.84
    y0 = int((k * 37) % (H - 40)); arr[y0:y0 + 14] = np.roll(arr[y0:y0 + 14], 25, 1)
    return arr


def jugada_capa(g, t, dur):
    sys.path.insert(0, os.path.dirname(AQUI))
    import jugadas
    B = lambda n: ImageFont.truetype(os.path.join(ROOT, "resource/fonts/BeVietnamPro-Bold.ttf"), n)
    return jugadas.capa({"tipo": "retro", **g}, t, dur, ANTON(56), B(30), ANTON(70))


ZOOMS = ((1.16, -0.25, -0.15), (1.09, 0.3, 0.1), (1.22, 0.1, -0.3), (1.12, -0.3, 0.25))
OTROS = ["glitch", "sacudon", "flash", "barrido", "luz", "vineta"]


def plan_auto(semilla, n=24):
    """Secuencia de cambios cada 2,5 s: zoom, otro recurso, zoom, otro... sin repetir el recurso anterior.
    La semilla sale del audio, así dos cortos distintos (o del mismo día) no repiten la misma combinación."""
    r = np.random.default_rng(semilla); plan, ult = [], None
    for k in range(n):
        if k % 2 == 0:
            plan.append(("zoom", int(r.integers(len(ZOOMS)))))
        else:
            op = [o for o in OTROS if o != ult]; ult = op[int(r.integers(len(op)))]; plan.append((ult, 0))
    return plan


def _reencuadre(fr, zz, ox, oy):
    cw, ch = W / zz, H / zz
    x0 = (W - cw) / 2 * (1 + ox); y0 = (H - ch) / 2 * (1 + oy)
    return fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)


def cambio_auto(fr, paso, dt, seg):
    """Aplica el recurso del tramo: dt = segundos desde que empezó el tramo de 2,5 s."""
    tipo, k = paso
    if tipo == "zoom":
        return _reencuadre(fr, *ZOOMS[k])
    if tipo == "glitch" and dt < 0.3:
        a = np.asarray(fr).copy()
        rr = np.random.default_rng(int(dt * 100) + seg)
        for _ in range(7):
            y = int(rr.integers(0, H - 80)); h = int(rr.integers(20, 90))
            a[y:y + h] = np.roll(a[y:y + h], int(rr.integers(-90, 90)), 1)
        a[..., 0] = np.roll(a[..., 0], 12, 1); a[..., 2] = np.roll(a[..., 2], -12, 1)
        return Image.fromarray(a)
    if tipo == "sacudon":
        fr = _reencuadre(fr, 1.06, 0, 0)
        if dt < 0.45:
            amp = 28 * (1 - dt / 0.45); fase = dt * 60
            fr = fr.transform((W, H), Image.AFFINE, (1, 0, amp * math.sin(fase), 0, 1, amp * math.cos(fase * 1.3)), Image.BILINEAR)
        return fr
    if tipo == "flash" and dt < 0.2:
        b = Image.new("RGBA", (W, H), (255, 255, 255, int(220 * (1 - dt / 0.2))))
        fr = fr.copy(); fr.alpha_composite(b); return fr
    if tipo == "barrido":
        fr = _reencuadre(fr, 1.1, 0.25 * (1 if seg % 2 else -1), 0)
        if dt < 0.25:
            off = int((1 - dt / 0.25) * 260) * (1 if seg % 2 else -1)
            fr = fr.transform((W, H), Image.AFFINE, (1, 0, off, 0, 1, 0), Image.BILINEAR).filter(ImageFilter.BoxBlur(8 * (1 - dt / 0.25)))
        return fr
    if tipo == "luz":  # destello cálido de luz que cruza
        x = int((dt / 2.5) * (W + 600)) - 300
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(capa)
        dl.polygon([(x - 140, 0), (x + 60, 0), (x + 260, H), (x + 60, H)], fill=(255, 210, 140, 70))
        fr = fr.copy(); fr.alpha_composite(capa.filter(ImageFilter.GaussianBlur(40))); return fr
    if tipo == "vineta":  # viñeta que se cierra y el centro se acerca un poco
        fr = _reencuadre(fr, 1.0 + 0.06 * min(1, dt / 2.5), 0, 0)
        if not hasattr(cambio_auto, "_vin"):
            yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
            cambio_auto._vin = (np.clip((dd - 0.55) / 0.6, 0, 1) * 200).astype(np.uint8)
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); capa.putalpha(Image.fromarray(cambio_auto._vin))
        fr = fr.copy(); fr.alpha_composite(capa); return fr
    return fr


# Grado de color para plastilina: más suave que el de Cine 3D (la textura ya tiene grano propio).
GRADO_PLASTILINA = {"exposure": 0.0, "contrast": 1.06, "saturation": 1.04, "vibrance": 0.1, "temperature": 0.05, "tint": 0.0,
                    "shadows": -0.04, "highlights": -0.05, "curva": 0.5, "vineta": 0.28, "grano": 0.025}


def guardar_pulido(arr, capa, idx, dir_f, dir_u):
    """Guarda el dibujo (sin textos) y la capa de textos de un cuadro; devuelve el cuadro con textos para el video normal."""
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(dir_f, f"f-{idx:05d}.jpg"), quality=93)
    if capa is None:
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    capa.save(os.path.join(dir_u, f"u-{idx:05d}.png"))
    c = np.asarray(capa).astype(np.float32)
    a = c[..., 3:4] / 255
    return arr * (1 - a) + c[..., :3] * a


def pulir(vid, tmp, n, cortes, fx, grado, dir_f, dir_u):
    """Pasa el dibujo por Remotion (scripts/guineo/remotion/render_animacion.mjs) y monta los textos encima.
    Si Remotion falla, sigue con el video normal (sin pulido) para no perder el corto."""
    rem = os.path.join(os.path.dirname(AQUI), "remotion")
    props = {"frames": n, "fps": FPS, "fondo": "fondo", "ext": "jpg", "cortes": cortes, "fx": fx,
             "grado": dict(GRADO_PLASTILINA, **(grado or {})), "leak": {"dur": 0.6, "opacidad": 0.55}, "sombraTitular": 0.2}
    pp = os.path.join(tmp, "pulido.json"); json.dump(props, open(pp, "w"))
    salida = os.path.join(tmp, "pulido.mp4")
    try:
        subprocess.check_call(["node", "render_animacion.mjs", pp, dir_f, salida], cwd=rem)
        final = os.path.join(tmp, "v-pulido.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", salida, "-framerate", str(FPS), "-i", os.path.join(dir_u, "u-%05d.png"),
                               "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "18", "-pix_fmt", "yuv420p", final])
        print("pulido Remotion ok", flush=True)
        return final
    except Exception as err:  # noqa: BLE001
        print(f"aviso: el pulido de Remotion falló ({err}); sale el corto sin pulido", flush=True)
        return vid


def main(cfg_path, out):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    acento = rgb(cfg.get("color", "#F6C90E"))
    ruta_voz = cfg["voz"] if os.path.isabs(cfg["voz"]) else os.path.join(ROOT, cfg["voz"])
    if cfg.get("procesar_voz", True):  # Mui 24/11: sin eco ni ruido, pareja y con fuerza como las voces de redes
        limpia = os.path.join(tempfile.mkdtemp(), "voz.wav")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", ruta_voz, "-af", VOZ_REDES, "-ar", str(SR), "-ac", "1", limpia])
        ruta_voz = limpia
    voz = leer(ruta_voz)
    extra = {float(k): v for k, v in cfg.get("silencios", {}).items()}
    # línea de tiempo: tramos con pausa corta + silencios extra
    tl, t = [], 0.4
    for a, b in cfg["tramos"]:
        tl.append((t, a, b)); t += (b - a) + 0.25
        for k, v in extra.items():
            if a <= k <= b + 0.3:
                t += v
    cierre = cfg.get("cierre")
    t_cierre = t + 0.6
    total = t + 1.2 + (cierre.get("dur", 1.0) if cierre else 0)

    def m(tg):
        for t0, a, b in tl:
            if a - 0.3 <= tg <= b + 0.3:
                return t0 + max(0.0, tg - a)
        for t0, a, b in tl:
            if a > tg:
                return t0
        return total
    # audio
    mix = np.zeros(int((total + 2) * SR), np.float32)
    for t0, a, b in tl:
        s = voz[int(a * SR):int(b * SR)].copy()
        f = int(0.03 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        k = int(t0 * SR); mix[k:k + len(s)] += s * 1.1
    escenas = sorted(cfg["escenas"], key=lambda e: e["t"])
    for e in escenas:
        for i, nombre in enumerate(e.get("sfx", [])):
            s = sfx(nombre) * 0.6
            k = int(max(0, m(e["t"]) - (0.15 if nombre == "whoosh" else 0)) * SR) + int(i * 0.05 * SR)
            mix[k:k + len(s)] += s[: max(0, len(mix) - k)]
    if cierre:
        z = sfx("golpe") * 0.6; k = int(t_cierre * SR); mix[k:k + len(z)] += z[: max(0, len(mix) - k)]
    # Mui 27/11: cero silencios muertos; toda pausa extra > 0,4 s se tapa con redoble (salvo apagón)
    if not any(e.get("efecto") == "apagon" for e in escenas):
        for k_, v_ in extra.items():
            if v_ > 0.4:
                z = sfx("redoble") * 0.5; kk_ = int((m(k_) + 0.05) * SR); mix[kk_:kk_ + len(z)] += z[: max(0, len(mix) - kk_)]
    if cfg.get("boton_suscribir", True) and cfg.get("subtitulos"):
        a_, b_ = cfg["subtitulos"][-1][:2]
        z = sfx("click") * 0.7; kk_ = int(max(m(a_), m(b_) - 3.0) * SR); mix[kk_:kk_ + len(z)] += z[: max(0, len(mix) - kk_)]
    # ambiente (Mui 25/11): "lluvia" solo en historias con lluvia; "hinchada" murmullo de estadio; "ninguno"
    amb = cfg.get("ambiente", "lluvia" if cfg.get("lluvia", True) else "ninguno")
    if amb == "lluvia":
        mix += np.convolve(rng.standard_normal(len(mix)), np.ones(6) / 6, "same").astype(np.float32) * 0.05
    elif amb == "hinchada":
        ru = np.convolve(rng.standard_normal(len(mix)), np.ones(60) / 60, "same").astype(np.float32)
        ola = 0.7 + 0.3 * np.sin(np.arange(len(mix)) / SR * 2 * np.pi * 0.13)
        mix += ru / (np.abs(ru).max() + 1e-6) * 0.06 * ola.astype(np.float32)
    mus = os.path.join(os.path.dirname(AQUI), "audio", "musica.mp3")
    if os.path.exists(mus):
        mu = leer(mus); mix += np.tile(mu, int(len(mix) / len(mu)) + 1)[: len(mix)] * 0.05
    # silencio absoluto (salvo voz) durante el apagón
    for e in escenas:
        if e.get("efecto") == "apagon":
            k0 = int((m(e["apagon_en"]) + 0.05) * SR); k1 = k0 + int(extra.get(e["apagon_en"], 1.0) * SR + 0.3 * SR)
            mix[k0:k1] *= 0.0
            z = sfx("click") * 0.8; mix[k0:k0 + len(z)] += z
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, "a.wav")
    with wave.open(wav, "wb") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR)
        w_.writeframes((np.clip(mix[: int(total * SR)], -1, 1) * 30000).astype(np.int16).tobytes())
    # video
    subs = [(m(a), m(b), txt) for a, b, txt in cfg.get("subtitulos", [])]
    karaoke = []
    for a, b, txt in subs:
        pal = txt.split(); trozos, cur = [], []
        for w_ in pal:
            cur.append(w_)
            if len(cur) >= 4 or w_[-1:] in ",.?!…:;" and len(cur) >= 2:
                trozos.append(" ".join(cur)); cur = []
        if cur:
            if trozos and len(cur) == 1: trozos[-1] += " " + cur[0]
            else: trozos.append(" ".join(cur))
        tot = sum(len(x) for x in trozos) or 1; t_ = a
        for x in trozos:
            dt_ = (b - a) * len(x) / tot; karaoke.append((t_, t_ + dt_, x)); t_ += dt_
    titulo_fijo = (cfg.get("titulo_fijo") or "").upper()
    import zlib
    plan_cortes = plan_auto(int(cfg.get("semilla_cortes", zlib.crc32((cfg.get("voz", "") + cfg_path).encode()))))
    rebobina = cfg.get("estilo") == "rebobina"  # Guineo Rebobina (efemérides): look VHS
    fecha_vhs = cfg.get("fecha_vhs", "")
    y_rb = 150 if rebobina else 0
    boton = None
    if cfg.get("boton_suscribir", True) and subs:
        boton = (max(subs[-1][0], subs[-1][1] - 3.0), (t_cierre if cierre else total))
    vid = os.path.join(tmp, "v.mp4")
    # 18/12 "pulido": true -> además del video normal guarda el dibujo y los textos por separado para pasarlos
    # por Remotion (color de cine, luces en los cortes, efectos Lottie) sin que nada tape los textos.
    pulido = bool(cfg.get("pulido"))
    dir_f, dir_u = os.path.join(tmp, "fondo"), os.path.join(tmp, "ui")
    if pulido:
        os.makedirs(dir_f, exist_ok=True); os.makedirs(dir_u, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    n_total = int(total * FPS)
    cortes = [m(e["t"]) if i else 0.0 for i, e in enumerate(escenas)]
    cache = {}
    fin_escenas = t_cierre if cierre else total
    for i, e in enumerate(escenas):
        f0, f1 = int(cortes[i] * FPS), int((cortes[i + 1] if i + 1 < len(escenas) else fin_escenas) * FPS)
        if e.get("calendario"):
            e.setdefault("img", "_cal_%d" % i)
            if e["img"] not in cache:
                cache[e["img"]] = calendario_img(e["calendario"]).resize((int(W * 1.18) + 2, int(H * 1.18) + 2), Image.LANCZOS)
        elif e.get("jugada"):
            e.setdefault("img", "_jug_%d" % i)
            if e["img"] not in cache:
                fondo_ = Image.new("RGB", (int(W * 1.18) + 2, int(H * 1.18) + 2), (14, 18, 14))
                cache[e["img"]] = fondo_
        if e["img"] not in cache:
            im = Image.open(e["img"] if os.path.isabs(e["img"]) else os.path.join(ROOT, e["img"])).convert("RGB")
            k = max(W * 1.18 / im.width, H * 1.18 / im.height)
            cache[e["img"]] = im.resize((int(im.width * k) + 2, int(im.height * k) + 2), Image.LANCZOS)
        base = cache[e["img"]]
        n = max(1, f1 - f0)
        t_ap = m(e["apagon_en"]) if e.get("efecto") == "apagon" else None
        vid_it = None
        clip_it = None
        if e.get("clip"):  # opción 3: clip real de Mui, nunca en el repo público (carpeta privado/)
            cr = e["clip"]["ruta"]; cr = cr if os.path.isabs(cr) else os.path.join(ROOT, cr)
            if os.path.exists(cr):
                clip_it = frames_clip(cr, n, float(e["clip"].get("desde", 0)), min(3.0, float(e["clip"].get("dur", 3.0))))
            else:
                print(f"aviso: falta el clip privado {cr}; se usa la imagen de la escena", flush=True)
        if e.get("video"):
            vr = e["video"] if os.path.isabs(e["video"]) else os.path.join(ROOT, e["video"])
            if os.path.exists(vr):
                vid_it = frames_video(vr, n)
        for kk in range(n):
            tg = (f0 + kk) / FPS; q = kk / n
            qq_ = q if e.get("efecto") != "camara_lenta" else q * 0.35
            dp = e.get("depth")
            if clip_it is not None:
                fr = tv_vieja(next(clip_it), e["clip"].get("credito", ""))
            elif e.get("jugada"):
                fr = Image.new("RGBA", (W, H), (14, 18, 14, 255))
                fr.alpha_composite(jugada_capa(e["jugada"], tg - cortes[i], n / FPS), (0, 560))
            elif vid_it is not None:
                fr = next(vid_it).convert("RGBA")
            elif dp:
                dp = dp if os.path.isabs(dp) else os.path.join(ROOT, dp)
                if (e["img"], dp) not in _prof:
                    _prof[(e["img"], dp)] = preparar_25d(base, dp)
                arr_, D_ = _prof[(e["img"], dp)]
                fr = cuadro_25d(arr_, D_, e.get("mov", "zoom_in"), qq_, tg).convert("RGBA")
            else:
                fr = cuadro(base, e.get("mov", "zoom_in"), qq_).convert("RGBA")
            if cfg.get("cortes_auto", True) and not e.get("jugada") and clip_it is None:
                # Mui 29/11: cada 2,5 s algo cambia, pero NUNCA dos zooms seguidos: se alternan con otros recursos
                ts_ = tg - cortes[i]; seg_ = int(ts_ / 2.5)
                if seg_ > 0:
                    fr = cambio_auto(fr, plan_cortes[(i * 7 + seg_) % len(plan_cortes)], ts_ - seg_ * 2.5, seg_)
            if e.get("lluvia", cfg.get("lluvia", True)):
                fr.alpha_composite(lluvia_capa(f0 + kk))
            rebob_fin = rebobina and i == len(escenas) - 1 and tg >= fin_escenas - 1.6
            if rebob_fin:  # Mui 29/11: cierre "rebobina" con la imagen apenas oscurecida
                fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
            capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)) if pulido else None
            d = ImageDraw.Draw(capa if pulido else fr)
            if rebob_fin:
                d.text((W / 2, int(H * 0.42)), "◀◀ REBOBINA", font=MONO(96), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
            if e.get("texto") and kk / FPS > (0 if i == 0 else 0.3):  # gancho desde el cuadro 0
                d.rectangle([0, 230 + y_rb, W, 360 + y_rb], fill=(0, 0, 0, 150))
                fz = 96
                while d.textlength(e["texto"], font=ANTON(fz)) > W - 80:
                    fz -= 6
                d.text((W / 2, 295 + y_rb), e["texto"], font=ANTON(fz), fill=acento, anchor="mm")
            if e.get("marcador"):
                a1, g1, a2, g2 = e["marcador"]
                vis = min(1, kk / FPS / 0.6)
                if e.get("marcador_pos") == "centro":  # tapa el tablero de la ilustración
                    d.rounded_rectangle([110, 560, W - 110, 1200], 40, fill=(70, 45, 25, 245), outline=(30, 18, 8), width=14)
                    d.text((W / 2 - 230, 700), a1, font=ANTON(110), fill=(250, 240, 220), anchor="mm")
                    d.text((W / 2 + 230, 700), a2, font=ANTON(110), fill=(250, 240, 220), anchor="mm")
                    d.text((W / 2 - 230, 960), str(int(round(g1 * vis))), font=ANTON(300), fill=acento, anchor="mm")
                    d.text((W / 2 + 230, 960), str(int(round(g2 * vis))), font=ANTON(300), fill=acento, anchor="mm")
                else:
                    d.rounded_rectangle([W / 2 - 330, 220, W / 2 + 330, 420], 30, fill=(70, 45, 25, 235), outline=(30, 18, 8), width=10)
                    d.text((W / 2 - 180, 320), a1, font=ANTON(90), fill=(250, 240, 220), anchor="mm")
                    d.text((W / 2 + 180, 320), a2, font=ANTON(90), fill=(250, 240, 220), anchor="mm")
                    d.text((W / 2, 320), f"{int(round(g1 * vis))}-{int(round(g2 * vis))}", font=ANTON(120), fill=acento, anchor="mm")
            if e.get("titulo") and tg >= m(e.get("titulo_en", e["t"])) and not rebob_fin:
                d.rectangle([0, H / 2 - 170, W, H / 2 + 170], fill=(0, 0, 0, 170))
                l1, l2 = (e["titulo"].split("|") + [""])[:2] if isinstance(e["titulo"], str) else ("LA BATALLA", "DE BERNA")
                for yy, tx, col in ((H / 2 - 60, l1, acento), (H / 2 + 80, l2, (250, 240, 220))):
                    fz = 150
                    while d.textlength(tx, font=ANTON(fz)) > W - 80:
                        fz -= 8
                    d.text((W / 2, yy), tx, font=ANTON(fz), fill=col, anchor="mm")
            for a, b, txt in karaoke:  # Mui 27/11: trozos cortos de 3-5 palabras, 1 línea, lejos de los botones de la app
                if a <= tg < b:
                    fz = 74
                    while d.textlength(txt, font=NEG(fz)) > W - 120 and fz > 40:
                        fz -= 4
                    d.text((W / 2, int(H * 0.6)), txt, font=NEG(fz), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            if titulo_fijo:  # promesa fija arriba todo el video
                fz_t = 76
                while d.textlength(titulo_fijo, font=ANTON(fz_t)) > W - 80 and fz_t > 44:
                    fz_t -= 4
                d.text((W / 2, 150 + y_rb * 1.07), titulo_fijo, font=ANTON(fz_t), fill=acento, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
            if boton and boton[0] <= tg < boton[1]:  # botón animado "Suscríbete" sobre la última frase
                q_ = min(1, (tg - boton[0]) / 0.3); pul = 1 + 0.05 * math.sin((tg - boton[0]) * 9)
                bw, bh = int(520 * q_ * pul), int(120 * q_ * pul)
                if bw > 20:
                    cy = int(H * 0.72)
                    d.rounded_rectangle([W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2], bh // 2, fill=(230, 33, 23, 245))
                    if q_ >= 1:
                        d.text((W / 2, cy), "SUSCRÍBETE", font=ANTON(66), fill=(255, 255, 255), anchor="mm")
            if rebobina:
                d.text((60, 70), "▶ PLAY", font=MONO(54), fill=(255, 255, 255)); d.ellipse([350, 82, 382, 114], fill=(230, 30, 30))
                d.rounded_rectangle([60, 170, 560, 250], 18, fill=(0, 0, 0, 200), outline=AMARILLO, width=4)
                d.text((310, 210), "GUINEO REBOBINA", font=ANTON(54), fill=AMARILLO, anchor="mm")
                if fecha_vhs:
                    d.text((W - 60, H - 300), fecha_vhs, font=MONO(46), fill=(255, 255, 255), anchor="rs")
                    d.text((60, H - 300), "SP  %d:%02d:%02d" % (0, int(tg) // 60, int(tg) % 60), font=MONO(40), fill=(220, 220, 220), anchor="ls")
            arr = np.asarray(fr.convert("RGB")).astype(np.float32)
            if rebobina:
                arr = vhs(arr, f0 + kk, calido=not (e.get("calendario") or e.get("jugada")))
            if e.get("efecto") == "flash" and kk < 5:
                arr += (255 - arr) * (1 - kk / 5)
            if t_ap is not None:
                dt = tg - t_ap
                hueco = extra.get(e["apagon_en"], 1.0) + 0.3
                if 0 <= dt < hueco:
                    parp = dt < 0.25 and int(dt * 30) % 2 == 0
                    arr = arr * (0.6 if parp else 0.0)
                elif dt >= hueco:
                    arr *= 0.75  # luz vuelve más tenue
                    if not hasattr(main, "_salp"):
                        sp = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sp)
                        for _ in range(40):
                            x, y, r = rng.integers(0, W), rng.integers(300, H - 300), rng.integers(10, 70)
                            ds.ellipse([x - r, y - r, x + r, y + r], fill=200)
                        main._salp = np.asarray(sp.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
                    a_ = main._salp * min(1, (dt - hueco) / 0.4)
                    arr = arr * (1 - a_) + np.array([150, 10, 15], np.float32) * a_
            if e.get("efecto") == "camara_lenta":
                g = arr.mean(2, keepdims=True); arr = arr * 0.55 + g * 0.45
            if not cierre and (f0 + kk) >= n_total - 12:  # fundido final
                arr *= max(0, (n_total - (f0 + kk)) / 12)
                if pulido:
                    capa.putalpha(capa.getchannel("A").point(lambda v, k_=max(0, (n_total - (f0 + kk)) / 12): int(v * k_)))
            if pulido:
                arr = guardar_pulido(arr, capa, f0 + kk, dir_f, dir_u)
            p.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    if cierre:  # placa final: escudo de Guineo + llamado
        logo = Image.open(os.path.join(os.path.dirname(AQUI), "logo-guineo.png")).convert("RGBA")
        f0 = int(fin_escenas * FPS)
        for kk in range(max(0, n_total - f0)):
            tt = kk / FPS
            im = Image.new("RGBA", (W, H), (12, 16, 12, 255)); d = ImageDraw.Draw(im)
            e_ = min(1, tt / 0.35); tam = int(520 * (0.7 + 0.3 * e_))
            lg = logo.resize((tam, tam), Image.LANCZOS)
            im.alpha_composite(lg, (W // 2 - tam // 2, int(H * 0.36) - tam // 2))
            if rebobina:
                d.text((W / 2, int(H * 0.14)), "◀◀ REBOBINA", font=MONO(84), fill=(255, 255, 255), anchor="mm")
            if tt > 0.4:
                f = ANTON(92); y = int(H * 0.62)
                for linea in cierre["texto"].upper().split("|"):
                    fz_c = 92  # 05/12: la línea larga ("UNA HISTORIA NUEVA CADA SEMANA") se salía de la pantalla
                    while d.textlength(linea.strip(), font=ANTON(fz_c)) > W - 90 and fz_c > 48:
                        fz_c -= 4
                    d.text((W / 2, y), linea.strip(), font=ANTON(fz_c), fill=acento, anchor="mm"); y += 112
                d.text((W / 2, y + 40), "@GUINEOCOMUNICACIONES", font=NEG(46), fill=(240, 240, 230), anchor="mm")
            arr = np.asarray(im.convert("RGB")).astype(np.float32)
            if kk < 6 and not pulido:  # con pulido el corte lleva luz de cine en vez de flash
                arr += (255 - arr) * (1 - kk / 6)
            if pulido:
                arr = guardar_pulido(arr, None, f0 + kk, dir_f, dir_u)
            p.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if pulido:
        cortes_p = [c for c in cortes[1:]] + ([fin_escenas] if cierre else [])
        fx = [dict(f, t=m(f["t"])) for f in cfg.get("fx", [])]
        vid = pulir(vid, tmp, n_total, cortes_p, fx, cfg.get("grado"), dir_f, dir_u)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5,pan=stereo|c0=c0|c1=c0", "-c:v", "copy",  # 31/12: dos canales (iPhone)
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print(f"listo {out} {total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
