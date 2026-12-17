"""Versión propia (caritas dibujadas con código) del meme "ciclo del hincha": rueda de 12 meses con frase al centro.
video(salida, dur, marcas=[(t, mes 0-11), ...], giro=False) -> mp4 1080x1920. Zona de la rueda: y 265-1165."""
import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
F = lambda n, s: ImageFont.truetype(f"{R}/scripts/guineo/fonts/{n}", s)
AM, K, C, RO = (255, 209, 0), (14, 15, 13), (250, 247, 238), (200, 30, 40)
MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
FRASES = ["TENEMOS UN|EQUIPAZO", "VAMOS A SER|CAMPEONES", "NOS ESTAMOS|ACOPLANDO", "ESTAMOS DANDO|CHANCE", "MUCHO EQUIPO|PARA EL DT",
          "LA PRÓXIMA ETAPA|ES TODO", "COMO EL|AVE FÉNIX", "VAMOS A LA|FINAL", "ESOS EQUIPITOS|SE CRECEN", "MATEMÁTICAMENTE|HAY CHANCE",
          "LES PESA LA|CAMISETA", "EL PRÓXIMO|AÑO SÍ"]
# boca (curva: + sonrisa, - triste; "o" abierta), cejas (+ arriba, - bravas), extra
CARAS = [(1.0, .5, ""), (1.3, .8, "risa"), (.1, .6, "sudor"), ("o", .8, ""), (-.5, -.7, ""), (-.3, .3, "sudor"), (.7, .5, ""),
         (1.2, .6, "risa"), (-.8, -1, "rojo"), (.2, .8, "calc"), (-1.2, .2, "lagrima"), (.9, .6, "")]


def cara(i, t=300):
    S = 2; n = t * S; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b, ce, x = CARAS[i]; g = n // 28
    d.ellipse([g, g, n - g, n - g], fill=(255, 150, 130) if x == "rojo" else (255, 224, 120), outline=K, width=g)
    for s in (-1, 1):
        cx = n / 2 + s * n * .17; cy = n * .42
        d.ellipse([cx - n * .085, cy - n * .11, cx + n * .085, cy + n * .11], fill="white", outline=K, width=g // 2)
        d.ellipse([cx - n * .035 + s * 2, cy - n * .03, cx + n * .04, cy + n * .06], fill=K)
        yi, yo = cy - n * .17 - ce * n * .03 * (1 if ce > 0 else -1), cy - n * .17 + (ce * n * .05 if ce < 0 else -n * .01)
        d.line([(cx - s * n * .08, yi), (cx + s * n * .09, yo)], fill=K, width=g)
    if b == "o":
        d.ellipse([n * .42, n * .6, n * .58, n * .8], fill=K)
    elif x == "risa":
        d.pieslice([n * .26, n * .42, n * .74, n * .86], 0, 180, fill=K); d.pieslice([n * .36, n * .68, n * .64, n * .86], 0, 180, fill=RO)
    else:
        p = [(n * (.3 + .4 * k / 20), n * .68 + b * n * .11 * (1 - ((k - 10) / 10) ** 2) - b * n * .03) for k in range(21)]
        d.line(p, fill=K, width=int(g * 1.2), joint="curve")
    if x in ("sudor", "lagrima"):
        cx, cy = (n * .84, n * .26) if x == "sudor" else (n * .31, n * .62)
        d.polygon([(cx, cy - n * .1), (cx - n * .05, cy), (cx + n * .05, cy)], fill=(80, 170, 240)); d.ellipse([cx - n * .052, cy - n * .04, cx + n * .052, cy + n * .06], fill=(80, 170, 240))
    if x == "calc":
        d.rounded_rectangle([n * .64, n * .6, n * .95, n * .98], 14, fill=(70, 74, 80), outline=K, width=g // 2)
        d.rectangle([n * .68, n * .64, n * .91, n * .72], fill=(170, 220, 170))
        for r in range(3):
            for c in range(3): d.rectangle([n * (.685 + c * .08), n * (.755 + r * .07), n * (.735 + c * .08), n * (.8 + r * .07)], fill=C)
    return im.resize((t, t), Image.LANCZOS)


ROSTROS = [cara(i) for i in range(12)]


def cuadro(mes, k, t, titulo="EL CICLO DEL HINCHA"):
    """mes activo, k 0-1 entrada del mes, t segundos"""
    im = Image.new("RGB", (1080, 1920), AM); d = ImageDraw.Draw(im)
    for a in range(0, 360, 20):  # rayos que giran
        q = math.radians(a + t * 9)
        d.polygon([(540, 730), (540 + 1700 * math.cos(q), 730 + 1700 * math.sin(q)), (540 + 1700 * math.cos(q + .17), 730 + 1700 * math.sin(q + .17))], fill=(255, 219, 60))
    d.rectangle([0, 1190, 1080, 1920], fill=K); d.rectangle([0, 1180, 1080, 1192], fill=RO)
    cx, cy, ra, rb = 540, 735, 428, 352
    d.ellipse([cx - ra, cy - rb, cx + ra, cy + rb], outline=K, width=10)
    q = math.radians(-90 + 30 * mes); pop = 1 + .35 * math.sin(math.pi * min(1, k * 1.4)) * (k < .72)
    for i in list(range(mes + 1, mes + 12)) + [mes]:
        i %= 12; a = math.radians(-90 + 30 * i); x, y = cx + ra * math.cos(a), cy + rb * math.sin(a); act = i == mes
        s = int((190 * pop) if act else 118); f = ROSTROS[i].resize((s, s), Image.BILINEAR)
        if not act:
            al = f.getchannel("A"); f = Image.blend(f.convert("RGB"), Image.new("RGB", f.size, (255, 236, 150)), .35); f.putalpha(al)
        x = min(max(x, s / 2 + 8), 1072 - s / 2)
        im.paste(f, (int(x - s / 2), int(y - s / 2)), f)
        if not act:
            d.text((x, y + 70), MESES[i], font=F("GeistMono-Bold.ttf", 26), fill=K, anchor="mm", stroke_width=5, stroke_fill=AM)
    e = 1 - (1 - min(1, k * 1.6)) ** 3
    d.rectangle([cx - 150, cy - 165, cx + 150, cy - 85], fill=K); d.text((cx, cy - 125), ["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"][mes], font=F("BigShoulders-Bold.ttf", 62), fill=AM, anchor="mm")
    for j, l in enumerate(FRASES[mes].split("|")):
        s = 96
        while d.textlength(l, font=F("BigShoulders-Bold.ttf", s)) > 560: s -= 3
        d.text((cx, cy - 15 + j * 92 + (1 - e) * 40), l, font=F("BigShoulders-Bold.ttf", s), fill=K, anchor="mm")
    return im


def video(salida, dur, marcas, fps=30):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
    for n in range(int(dur * fps)):
        t = n / fps; ini, mes = [m for m in marcas if m[0] <= t + 1e-6][-1]
        p.stdin.write(cuadro(mes, min(1, (t - ini) / .3), t).tobytes())
    p.stdin.close(); p.wait()
