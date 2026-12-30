"""Ventana TV estilo Guineo para escenas con clip (30/12/2026). Sirve para cualquier reel.
clip(salida, dur, tomas, borde, acento, placa=None, cred=None)
  tomas = [(archivo, segundo, cx, cy, zoom_ini, zoom_fin, velocidad, peso)]  cx,cy = centro 0-1; zoom 1 = cuadro completo
  placa = (TÍTULO, subtítulo) -> ventana 640 + placa; sin placa -> ventana alta de 862.
vertical(imagen, salida, cx, cy, alto, y) = foto/cuadro a 1080x1920 con la cara a la altura y, fondo desenfocado de la misma foto."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar as g
W, H, F = 1080, 1920, 30
E = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))


def medidas(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    return tuple(int(x) for x in r.strip().split("\n")[0].split(",")[:2])


def cuadros(src, a, dur):
    w, h = medidas(src)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(dur + .2), "-i", src, "-vf", "fps=50", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)


def recorte(fr, cx, cy, z, vw, vh):
    im = Image.fromarray(fr); sw, sh = im.size
    w = min(sw, sh * vw / vh) / z; h = w * vh / vw
    x = min(max(cx * sw - w / 2, 0), sw - w); y = min(max(cy * sh - h / 2, 0), sh - h)
    return im.resize((vw, vh), Image.LANCZOS, box=(x, y, x + w, y + h))


def clip(salida, dur, tomas, borde, acento, placa=None, cred=None, oscuro=(12, 14, 20)):
    WY, WH = 258, (640 if placa else 862)
    pesos = [t[7] if len(t) > 7 else 1 for t in tomas]; tot = sum(pesos)
    cortes = [0]
    for p in pesos: cortes.append(cortes[-1] + dur * p / tot)
    datos, fondos = [], []
    for k, t in enumerate(tomas):
        A = cuadros(t[0], t[1], (cortes[k + 1] - cortes[k] + .5) * t[6]); datos.append(A)
        b = recorte(A[0], .5, .5, 1, 90, 160).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
        fondos.append(Image.blend(ImageEnhance.Brightness(b).enhance(.75), Image.new("RGB", (W, H), borde), .55))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
    N = int(round((dur + .25) * F))
    for i in range(N):
        t = i / F; k = max(j for j in range(len(tomas)) if t >= cortes[j] - 1e-6); T = tomas[k]
        u = t - cortes[k]; q = min(1, u / (cortes[k + 1] - cortes[k])); A = datos[k]
        v = recorte(A[min(len(A) - 1, int(u * T[6] * 50))], T[2], T[3], T[4] + (T[5] - T[4]) * E(q), W - 12, WH)
        fl = max(0, .75 - u * 7) if k else 0
        if fl > 0: v = Image.blend(v, Image.new("RGB", v.size, (255, 255, 255)), fl)
        im = fondos[k].copy(); d = ImageDraw.Draw(im); d.rectangle([0, WY - 6, W, WY + WH + 5], fill=acento); im.paste(v, (6, WY))
        cr = cred[k] if isinstance(cred, (list, tuple)) else cred
        if cr:
            f = g.B(22); d.rounded_rectangle([W - 44 - d.textlength(cr, font=f), WY + WH - 46, W - 14, WY + WH - 10], 10, fill=(0, 0, 0)); d.text((W - 29, WY + WH - 28), cr, font=f, fill=(255, 255, 255), anchor="rm")
        if placa:
            e = E((t - .08) / .3); y = int((1 - e) * 60)
            if e > 0:
                d.rounded_rectangle([60, 930 + y, 1020, 1120 + y], 26, fill=oscuro, outline=acento, width=5)
                s = 84
                while d.textlength(placa[0], font=g.BIGS(s)) > 880: s -= 4
                d.text((540, 988 + y), placa[0], font=g.BIGS(s), fill=(255, 255, 255), anchor="mm")
                s = 44
                while d.textlength(placa[1], font=g.BIGS(s)) > 880: s -= 2
                d.text((540, 1070 + y), placa[1], font=g.BIGS(s), fill=acento, anchor="mm")
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()


def cuadro(src, t):
    return Image.fromarray(cuadros(src, t, .1)[0])


def vertical(im, salida, cx, cy, alto, y=1085, brillo=.6):
    im = im.convert("RGB"); s = alto / im.height; a = im.resize((int(im.width * s), alto), Image.LANCZOS)
    k = max(W / im.width, H / im.height); b = im.resize((int(im.width * k) + 2, int(im.height * k) + 2)); l, o = (b.width - W) // 2, (b.height - H) // 2
    b = ImageEnhance.Brightness(b.crop((l, o, l + W, o + H)).filter(ImageFilter.GaussianBlur(38))).enhance(brillo)
    x = min(0, max(W - a.width, int(W / 2 - cx * a.width))) if a.width >= W else (W - a.width) // 2
    b.paste(a, (x, int(y - cy * alto)));
    if salida: b.save(salida)
    return b


def lleno(salida, dur, tomas):
    """Clip a pantalla completa 9:16 (para fondo de cifras). Mismas tomas que clip()."""
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
    D = [cuadros(t[0], t[1], (dur / len(tomas) + .6) * t[6]) for t in tomas]; N = int(round((dur + .25) * F)); c = dur / len(tomas)
    for i in range(N):
        k = min(len(tomas) - 1, int(i / F / c)); T = tomas[k]; u = i / F - k * c
        v = recorte(D[k][min(len(D[k]) - 1, int(u * T[6] * 50))], T[2], T[3], T[4] + (T[5] - T[4]) * E(u / c), W, H)
        fl = max(0, .7 - u * 7) if k else 0
        p.stdin.write((Image.blend(v, Image.new("RGB", v.size, (255, 255, 255)), fl) if fl else v).tobytes())
    p.stdin.close(); p.wait()


def lista(salida, dur, toma, nombres, tiempos, borde, acento, titulo, oscuro=(12, 14, 20)):
    """Enumeracion: los nombres caen de a uno desde arriba (Mui), cada uno en su segundo, sobre el clip en ventana baja."""
    A = cuadros(toma[0], toma[1], dur * toma[6] + .5); n = len(nombres); alto = min(150, 780 // n)
    base = [Image.blend(recorte(A[0], toma[2], toma[3], toma[4], W, H).filter(ImageFilter.GaussianBlur(7)), Image.new("RGB", (W, H), borde), .45)]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
    for i in range(int(round((dur + .25) * F))):
        t = i / F; z = toma[4] * (1 + .12 * t / dur)
        im = recorte(A[min(len(A) - 1, int(t * toma[6] * 50))], toma[2], toma[3], z, W, H).filter(ImageFilter.GaussianBlur(5)); im = Image.blend(im, Image.new("RGB", (W, H), borde), .45)
        d = ImageDraw.Draw(im); s = 64
        while d.textlength(titulo, font=g.BIGS(s)) > 940: s -= 2
        d.text((540, 300), titulo, font=g.BIGS(s), fill=acento, anchor="mm", stroke_width=4, stroke_fill=oscuro)
        for k, nom in enumerate(nombres):
            u = (t - tiempos[k] + .12) / .3
            if u <= 0: continue
            y1 = 350 + k * alto; y = y1 - (1 - min(1, u) ** 2) * 700 if u < 1 else y1 - 14 * np.exp(-(u - 1) * 3) * abs(np.sin((u - 1) * 5))
            if y < 180: continue
            f = g.BIGS(int(alto * .62)); d.rounded_rectangle([110, y, 970, y + alto - 16], 20, fill=oscuro, outline=acento, width=4)
            d.text((160, y + alto / 2 - 8), nom, font=f, fill=(255, 255, 255), anchor="lm")
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
