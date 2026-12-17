"""Tableros verticales 1080x1920 (estilo Trópico Tipográfico) para escenas sin "grafico".
Zona segura: y 280-1120 (arriba va la marca, abajo el subtítulo). Uso: python3 scripts/guineo/arte/tableros_1712.py"""
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
F = lambda n: (lambda s: ImageFont.truetype(f"{R}/scripts/guineo/fonts/{n}", s))
BIG, MONO = F("BigShoulders-Bold.ttf"), F("GeistMono-Bold.ttf")
AM, VE, K, C = (246, 201, 14), (125, 186, 47), (14, 15, 13), (248, 246, 238)
W, H = 1080, 1920


def base(col):
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im)
    osc, linea = (12, 46, 30), (30, 84, 56)  # cancha oscura abajo: el subtítulo (blanco y color del reel) se lee
    for y in range(1126, 1300, 22):  # semitono que pasa del color a la cancha
        for x in range(0, W + 22, 22):
            r = 17 * (y - 1110) / 170
            d.ellipse([x - r, y - r, x + r, y + r], fill=osc)
    d.rectangle([0, 1290, W, H], fill=osc)
    d.line([0, 1600, W, 1600], fill=linea, width=8)
    d.ellipse([W / 2 - 220, 1380, W / 2 + 220, 1820], outline=linea, width=8)
    return im, d


def guardar(im, col, nombre):
    """Encoge el tablero para que ningún zoom lo lleve contra la etiqueta de la marca ni los bordes."""
    t = im.crop((0, 280, W, 1118)).resize((950, 737), Image.LANCZOS)
    ImageDraw.Draw(im).rectangle([0, 0, W, 1118], fill=col)
    im.paste(t, (65, 365))
    im.save(f"{R}/lotes/img/reels-1712/{nombre}.png")


def centro(d, cx, cy, t, f, fill, ancho):
    s = f[1]
    while d.textlength(t, font=f[0](s)) > ancho:
        s -= 2
    d.text((cx, cy), t, font=f[0](s), fill=fill, anchor="mm")


def escudo(im, n, cx, cy, t):
    e = Image.open(f"{R}/lotes/img/escudos/{n}.png").convert("RGBA")
    e = e.crop(e.getbbox()); e.thumbnail((t, t), Image.LANCZOS)
    im.paste(e, (int(cx - e.width / 2), int(cy - e.height / 2)), e)


def cajas(nombre, col, titulo, filas, tam):
    """filas = [(rótulo, [(escudo, nombre), ...])]"""
    im, d = base(col)
    centro(d, W / 2, 335, titulo, (BIG, 110), K, 960)
    alto = (1110 - 410) / len(filas)
    for k, (rot, eq) in enumerate(filas):
        y = 410 + k * alto
        d.rectangle([50, y, W - 50, y + alto - 18], fill=C)
        top = y
        if rot:
            d.rectangle([50, y, W - 50, y + 56], fill=K)
            d.text((W / 2, y + 28), rot, font=MONO(32), fill=col, anchor="mm"); top = y + 56
        paso = (W - 100) / len(eq)
        for i, (e, n) in enumerate(eq):
            cx = 50 + paso * (i + .5); alto_c = y + alto - 18 - top
            escudo(im, e, cx, top + alto_c * .42, tam)
            centro(d, cx, top + alto_c * .87, n, (BIG, 50), K, paso - 24)
    guardar(im, col, nombre)


def lista(nombre, col, titulo, rot, items):
    im, d = base(col)
    centro(d, W / 2, 335, titulo, (BIG, 110), K, 960)
    d.rectangle([50, 410, W - 50, 466], fill=K)
    d.text((W / 2, 438), rot, font=MONO(32), fill=col, anchor="mm")
    alto = (1110 - 480) / len(items)
    for k, t in enumerate(items):
        y = 480 + k * alto
        d.rectangle([50, y, W - 50, y + alto - 12], fill=C)
        centro(d, W / 2, y + (alto - 12) / 2, t, (BIG, min(96, int(alto * .72))), K, 920)
    guardar(im, col, nombre)


cajas("bombos", AM, "SUDAMERICANA: LOS BOMBOS", [
    ("BOMBO 1", [("liga-de-quito", "LIGA DE QUITO"), ("Barcelonasc", "BARCELONA SC")]),
    ("BOMBO 2", [("libertad", "LIBERTAD"), ("guayaquil-city", "GUAYAQUIL CITY")])], 185)
lista("catolica", (91, 170, 225), "U. CATÓLICA", "LIBERTADORES · FASE 1", ["LA GUAIRA (VEN)", "RECOLETA (PAR)", "REAL POTOSÍ (BOL)"])
lista("aucas", (255, 210, 0), "LOS OTROS DE AUCAS", "LIBERTADORES · FASE 2", [
    "ATLÉTICO NACIONAL", "ATHLETICO PARANAENSE", "LIBERTAD (PAR)", "THE STRONGEST", "DEP. TÁCHIRA", "MONTEVIDEO CITY TORQUE", "SANTA FE O BUCARAMANGA"])
cajas("sedes", (91, 170, 225), "YA ESTÁN ADENTRO", [("SEDES DEL MUNDIAL 2030", [("argentina", "ARGENTINA"), ("uruguay", "URUGUAY"), ("paraguay", "PARAGUAY")])], 260)
cajas("siete", AM, "PELEAN POR ENTRAR", [
    ("", [("ecuador", "ECUADOR")]),
    ("", [("brasil", "BRASIL"), ("colombia", "COLOMBIA"), ("peru", "PERÚ")]),
    ("", [("chile", "CHILE"), ("venezuela", "VENEZUELA"), ("bolivia", "BOLIVIA")])], 122)
