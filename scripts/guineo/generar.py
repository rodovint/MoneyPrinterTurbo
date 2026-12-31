"""Genera los reels de Guineo Comunicaciones a partir de lotes/actual.json.

Cada escena lleva una oracion narrada y un grafico de la noticia. Los clips de
Pixabay solo se usan de fondo, oscurecidos, y se filtran por etiquetas para que
sean de futbol. Uso: python scripts/guineo/generar.py lotes/actual.json salida
"""
import asyncio, base64, io, json, math, os, random, re, shutil, subprocess, sys, tempfile, time, traceback, urllib.error, urllib.parse, urllib.request, wave

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pizarra  # noqa: E402
import cifras_vivas  # noqa: E402  (28/12: billetes, racha y barras animadas)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H, FPS = 1080, 1920, 30
BG, INK, Y = (13, 20, 17), (248, 246, 238), (246, 201, 14)
YT, YC = BG, Y  # YT: letra sobre las cajas de acento · YC: acento para letras sobre fondo oscuro

# Colores de las súper imposiciones (Mui, 22/11): si la noticia es de un club se ambienta con SUS colores
# (nunca con los de su rival); si no, se intercalan los oficiales de Guineo: amarillo y verde guineo joven.
GUINEO_AMARILLO = {"fondo": "#F6C90E", "texto": "#0D1411"}
GUINEO_VERDE = {"fondo": "#7DBA2F", "texto": "#0D1411"}
PALETAS = {
    "emelec": {"fondo": "#0047AB", "texto": "#C9CED4"},          # azul y plomo
    "barcelona": {"fondo": "#FFD100", "texto": "#111111"},       # amarillo y negro
    "liga": {"fondo": "#FFFFFF", "texto": "#C8102E"},            # blanco y rojo (LDU)
    "ldu": {"fondo": "#FFFFFF", "texto": "#C8102E"},
    "liga de quito": {"fondo": "#FFFFFF", "texto": "#C8102E"},
    "idv": {"fondo": "#1F6FC5", "texto": "#0A0A0A"},             # azul y negro (rayados)
    "independiente del valle": {"fondo": "#1F6FC5", "texto": "#0A0A0A"},
    "aucas": {"fondo": "#D71920", "texto": "#FFD200"},           # rojo y amarillo
    "el nacional": {"fondo": "#D50032", "texto": "#FFFFFF"},
    "deportivo cuenca": {"fondo": "#C8102E", "texto": "#FFFFFF"},
    "macara": {"fondo": "#5BC2E7", "texto": "#0B2240"},          # celeste
    "delfin": {"fondo": "#00529B", "texto": "#FFD100"},
    "orense": {"fondo": "#1E8F3E", "texto": "#FFFFFF"},
    "universidad catolica": {"fondo": "#003DA5", "texto": "#FFFFFF"},
    "mushuc runa": {"fondo": "#E30613", "texto": "#FFFFFF"},
    "tecnico universitario": {"fondo": "#8B1E2D", "texto": "#FFFFFF"},
    "libertad": {"fondo": "#7A1F2B", "texto": "#FFFFFF"},
    "manta": {"fondo": "#0072CE", "texto": "#FFFFFF"},
    "vinotinto": {"fondo": "#6D1A36", "texto": "#FFFFFF"},
    "ecuador": {"fondo": "#FFDD00", "texto": "#034EA2"},         # la Tri
    "boca": {"fondo": "#003DA5", "texto": "#FDB913"},
    "atletico mineiro": {"fondo": "#FFFFFF", "texto": "#111111"},
    "real madrid": {"fondo": "#FFFFFF", "texto": "#2E2A7A"},
    "fc barcelona": {"fondo": "#A50044", "texto": "#EDBB00"},
    "argentina": {"fondo": "#75AADB", "texto": "#FFFFFF"},
    "brasil": {"fondo": "#FFDF00", "texto": "#009C3B"},
    "palmeiras": {"fondo": "#006437", "texto": "#FFFFFF"},     # verde y blanco
    "estudiantes": {"fondo": "#C8102E", "texto": "#FFFFFF"},   # rojo y blanco
    "huracan": {"fondo": "#E30613", "texto": "#FFFFFF"},       # rojo y blanco (el Globo)
}


def _lum(c):
    r, g_, b = [v / 255 for v in c]
    return 0.299 * r + 0.587 * g_ + 0.114 * b


def aplicar_paleta(reel, idx):
    """Fija Y (cajas), YT (letra en cajas) y YC (acento sobre oscuro) para este reel."""
    global Y, YT, YC
    pal = reel.get("paleta")
    club = (reel.get("club") or "").strip().lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        club = club.replace(a, b)
    if not pal and club:
        pal = PALETAS.get(club)
        if not pal:
            print(f"::warning::Club sin paleta: {club}; uso los colores de Guineo", flush=True)
    if not pal:
        pal = GUINEO_AMARILLO if idx % 2 == 1 else GUINEO_VERDE
    Y, YT = rgb(pal["fondo"]), rgb(pal["texto"])
    YC = Y if _lum(Y) >= _lum(YT) else YT  # sobre fondo oscuro va el más claro de los dos
    if _lum(YC) < 0.35:
        YC = INK
    if _FX is not None:
        _FX.Y, _FX.YT, _FX.YC = Y, YT, YC
    return pal
VOICE = "es-EC-AndreaNeural"
VOCES = {"andrea": "es-EC-AndreaNeural", "luis": "es-EC-LuisNeural"}
GAP = 0.08
RITMO = "+10%"
MARCA = "GUINEO COMUNICACIONES"
BUSQUEDAS = ["soccer stadium", "football stadium", "soccer match", "soccer field", "soccer fans"]
ETIQUETAS = {"soccer", "football", "stadium", "futbol", "pitch"}
EXCLUIR = {"woman", "women", "man", "men", "girl", "boy", "person", "model", "portrait", "freestyle",
           "ball", "animation", "3d", "cartoon", "screen", "chroma", "american", "rugby", "gym"}

A = lambda s: ImageFont.truetype(os.path.join(ROOT, "scripts/guineo/fonts/Anton.ttf"), s)
B = lambda s: ImageFont.truetype(os.path.join(ROOT, "resource/fonts/BeVietnamPro-Bold.ttf"), s)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ease(t):
    t = max(0, min(1, t))
    return 1 - (1 - t) ** 3


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit(d, text, maxw, maxlines, sizes, F=A):
    for s in sizes:
        f = F(s)
        l = wrap(d, text, f, maxw)
        if len(l) <= maxlines and all(d.textlength(x, font=f) <= maxw for x in l):
            return f, l
    return f, l


def ctext(d, y, lines, font, fill, gap=1.12, cx=W // 2):
    a, de = font.getmetrics()
    for l in lines:
        d.text((cx, y), l, font=font, fill=fill, anchor="ma")
        y += int((a + de) * gap)


def titular(d, lines, f, y, cx, fill=INK):
    for t in lines:
        d.text((cx, y + f.size * .58), t, font=f, fill=fill, anchor="mm")
        y += f.size * 1.16


# ---------- 12/12: graficos de datos (estadisticas y tabla) con la habilidad football-docs + dataviz ----------
# API-Football: /fixtures/statistics da {type, value} por equipo; value puede ser int, "55%", "1.42" o null.
# Regla de football-docs: null NO es cero (esa fila se omite) y se respeta el formato de cada dato.
STATS_API = {"Ball Possession": "POSESIÓN", "Total Shots": "REMATES", "Shots on Goal": "AL ARCO",
             "expected_goals": "xG", "Corner Kicks": "CÓRNERS", "Fouls": "FALTAS", "Yellow Cards": "AMARILLAS",
             "Red Cards": "ROJAS", "Passes %": "PASES BUENOS", "Goalkeeper Saves": "ATAJADAS", "Offsides": "FUERAS DE JUEGO"}
MENOS_ES_MEJOR = {"FALTAS", "AMARILLAS", "ROJAS", "FUERAS DE JUEGO"}  # ahi no se resalta al "ganador"
STATS_ORDEN = ["POSESIÓN", "REMATES", "AL ARCO", "xG", "ATAJADAS", "CÓRNERS", "PASES BUENOS", "FALTAS", "AMARILLAS", "ROJAS"]


def filas_desde_api(resp, max_filas=5):
    """resp = response[] de /fixtures/statistics (2 equipos). Devuelve [[ETIQUETA, valor_local, valor_rival], ...]."""
    if not resp or len(resp) != 2:
        return []
    a = {x["type"]: x.get("value") for x in resp[0].get("statistics", [])}
    b = {x["type"]: x.get("value") for x in resp[1].get("statistics", [])}
    filas = {}
    for k, etq in STATS_API.items():
        if a.get(k) is not None and b.get(k) is not None:
            filas[etq] = [etq, a[k], b[k]]
    return [filas[e] for e in STATS_ORDEN if e in filas][:max_filas]


def num_stat(v):
    if v is None:
        return None
    try:
        return float(str(v).replace("%", "").replace(",", ".").strip())
    except ValueError:
        return None


def txt_stat(v):
    s = str(v).strip()
    return re.sub(r"(\d)\.(\d)", r"\1,\2", s)  # decimales con coma (23/11)


def _oklab(c):
    def lin(u):
        u /= 255
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    r, g_, b = (lin(float(x)) for x in c)
    l = (0.4122214708 * r + 0.5363325363 * g_ + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g_ + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g_ + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s_,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s_,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s_)


def colores_distintos(c1, c2, alt2=None):
    """dataviz: dos equipos con colores parecidos (dE OKLab x100 < 15) no se distinguen. El rival pasa a su
    segundo color o, si tampoco alcanza, a gris claro."""
    def dist(a, b):
        return 100 * sum((x - y) ** 2 for x, y in zip(_oklab(a), _oklab(b))) ** 0.5
    if dist(c1, c2) >= 15:
        return c2
    if alt2 is not None and dist(c1, alt2) >= 15:
        return alt2
    return (200, 200, 200) if dist(c1, (200, 200, 200)) >= 15 else (90, 90, 90)


def _cab_equipos(im, d, a, b, y=110):
    """Cabecera con los dos equipos: escudos de los dos o de ninguno (regla de Mui 17/11)."""
    con = todos_con_escudo([a, b])
    for e, x, anc in ((a, 70, "lm"), (b, W - 70, "rm")):
        xn = x
        if con and pegar_escudo(im, escudo_auto(e), x + (55 if anc == "lm" else -55), y, 110):
            xn = x + (125 if anc == "lm" else -125)
        f, l = fit(d, e.get("nombre", "").upper(), 330, 1, [64, 56, 48, 42], B)
        d.text((xn, y), l[0] if l else "", font=f, fill=INK, anchor=anc, stroke_width=4, stroke_fill=BG)


JUGADAS = {"pizarra", "pixel", "retro", "tv"}
# 28/12 (Mui, manual de ganchos: cifras visibles): billetes que se apilan, calendario que se tacha, barras que crecen.
# Se dibujan cuadro a cuadro como las jugadas (cifras_vivas.capa), en la zona de las tarjetas.
FISICOS = cifras_vivas.TIPOS
ANIMADOS = JUGADAS | FISICOS


_ESC = {}

# Nombres en español -> como los busca TheSportsDB (selecciones y clubes que no salen igual).
ESCUDO_EN = {"paises-bajos": "Netherlands", "holanda": "Netherlands", "alemania": "Germany", "espana": "Spain",
             "inglaterra": "England", "francia": "France", "italia": "Italy", "belgica": "Belgium",
             "brasil": "Brazil", "estados-unidos": "USA", "mexico": "Mexico", "canada": "Canada",
             "peru": "Peru", "japon": "Japan", "gales": "Wales", "escocia": "Scotland", "grecia": "Greece",
             "dinamarca": "Denmark", "noruega": "Norway", "suiza": "Switzerland", "croacia": "Croatia",
             "serbia": "Serbia", "turquia": "Turkey", "marruecos": "Morocco", "corea-del-sur": "South Korea",
             "republica-dominicana": "Dominican Republic", "haiti": "Haiti", "panama": "Panama"}


def slug(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# Escudos en Wikimedia Commons (28/11, Mui: "busca los emblemas en Commons"); TheSportsDB da 403 en la Action.
ESCUDO_COMMONS = {"palmeiras": ["Palmeiras logo.svg", "SE Palmeiras.svg"],
                  "estudiantes": ["Escudo del Club Estudiantes de La Plata.svg", "Estudiantes de la Plata crest (2025).svg"],
                  "huracan": ["Escudo del Club Atlético Huracán.svg", "Emblema oficial del Club Atlético Huracán.svg"],
                  "san-lorenzo": ["Escudo del Club Atlético San Lorenzo de Almagro.svg", "San lorenzo almagro logo.svg"],
                  # 30/11 (Mui): emblemas de México, Argentina y Platense (nombres tal cual están en Commons, "Altético" incluido)
                  "mexico": ["Federación Mexicana de Fútbol logo (2025).svg"],
                  "argentina": ["Argentine Football Association logo.svg", "Afa gold logo24.svg"],
                  "platense": ["Club Altético Platense crest (2025).svg", "Escudo del Club Altético Platense.svg"],
                  # 04/12 (Mui: "si faltan escudos buscarlos bien"): Liga MX, semifinal Monterrey vs Chivas
                  "monterrey": ["Club de Fútbol Monterrey 2019 Logo.svg", "Club de Fútbol Monterrey logo.svg"],
                  "guadalajara": ["Logo del Club Deportivo Guadalajara (México).svg"],
                  "chivas": ["Logo del Club Deportivo Guadalajara (México).svg"],
                  # 20/12 (Mui): Universitario de Deportes (Lima, Perú)
                  "universitario": ["Escudo del Club Universitario de Deportes.svg", "Logo oficial de Universitario.svg", "Logo oficial de Universitario.png"],
                  # 27/12 (Mui): Defensor Sporting (Montevideo, Uruguay), rumor de Lucas de los Santos a Emelec
                  "defensor-sporting": ["Escudo del Defensor Sporting Club.svg", "Defensor Sporting Club logo.svg",
                                        "Defensor Sporting Club.svg", "Defensor Sporting.svg", "Logo Defensor Sporting Club.svg"]}
# 27/12: si ningun nombre de ESCUDO_COMMONS existe, se busca en la categoria del club (solo archivos con escudo/logo/crest en el nombre)
ESCUDO_CATEGORIA = {"defensor-sporting": "Defensor Sporting Club"}


def escudo_de_commons(base, destino):
    for titulo in ESCUDO_COMMONS.get(base, []):
        try:
            url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "query", "format": "json", "prop": "imageinfo", "titles": "File:" + titulo,
                 "iiprop": "url", "iiurlwidth": 400})
            with abrir(url, 30) as r:
                info = next(iter(json.load(r)["query"]["pages"].values()))["imageinfo"][0]
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with abrir(info.get("thumburl") or info["url"], 60) as r, open(destino, "wb") as fh:
                shutil.copyfileobj(r, fh)
            print(f"::notice::Escudo bajado de Commons: {titulo} -> {destino}", flush=True)
            try:  # 27/12: sin borde transparente y al menos 400 px, para que salga del mismo tamano que los del banco
                im = Image.open(destino).convert("RGBA")
                caja = im.getchannel("A").getbbox()
                if caja:
                    im = im.crop(caja)
                if max(im.size) < 400:
                    k = 400 / max(im.size)
                    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
                im.save(destino)
            except Exception as e:
                print(f"::warning::No se pudo ajustar el escudo {destino}: {e}", flush=True)
            try:  # 27/12: copia en salida/ para guardarlo despues en lotes/img/escudos/
                os.makedirs(os.path.join(ROOT, "salida"), exist_ok=True)
                shutil.copy(destino, os.path.join(ROOT, "salida", "escudo-" + base + ".png"))
            except Exception:
                pass
            return True
        except Exception as e:
            print(f"::warning::No se pudo bajar el escudo {titulo} de Commons: {e}", flush=True)
    cat = ESCUDO_CATEGORIA.get(base)
    if cat:
        try:
            url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "query", "format": "json", "list": "categorymembers", "cmtitle": "Category:" + cat,
                 "cmtype": "file", "cmlimit": 100})
            with abrir(url, 30) as r:
                nombres = [m["title"][5:] for m in json.load(r)["query"]["categorymembers"]]
            print(f"::notice::Archivos en la categoria {cat}: {nombres[:40]}", flush=True)
            buenos = [n for n in nombres if re.search(r"escudo|logo|crest|emblem|badge", n, re.I)
                      and n.lower().endswith((".svg", ".png"))]
            buenos.sort(key=lambda n: (not n.lower().endswith(".svg"), len(n)))
            if buenos:
                ESCUDO_COMMONS[base] = buenos[:3]
                ESCUDO_CATEGORIA.pop(base, None)
                return escudo_de_commons(base, destino)
        except Exception as e:
            print(f"::warning::No se pudo leer la categoria {cat}: {e}", flush=True)
    return False


def bajar_escudo(destino):
    """Si falta lotes/img/escudos/<slug>.png, lo baja de Commons (ESCUDO_COMMONS) o de TheSportsDB (strBadge)."""
    base = os.path.splitext(os.path.basename(destino))[0]
    if escudo_de_commons(base, destino):
        return True
    for q in dict.fromkeys([ESCUDO_EN.get(base, ""), base.replace("-", " ")]):
        if not q:
            continue
        try:
            url = "https://www.thesportsdb.com/api/v1/json/3/searchteams.php?t=" + urllib.parse.quote(q)
            with urllib.request.urlopen(url, timeout=20) as r:
                equipos = json.load(r).get("teams") or []
            equipos = [t for t in equipos if t.get("strSport") == "Soccer" and t.get("strBadge")]
            if not equipos:
                continue
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            urllib.request.urlretrieve(equipos[0]["strBadge"], destino)
            print(f"::notice::Escudo bajado de TheSportsDB: {equipos[0]['strTeam']} -> {destino}", flush=True)
            return True
        except Exception as e:
            print(f"::warning::No se pudo bajar el escudo de {q}: {e}", flush=True)
    return False


def escudo_auto(e):
    """Escudo de un equipo de partido/marcador: el que diga el JSON o, si falta, img/escudos/<slug del nombre>.png."""
    if e.get("escudo"):
        return e["escudo"]
    if not e.get("nombre"):
        return None
    sl = slug(e["nombre"])
    if sl in ("barcelona", "barcelona-sc", "barcelona-sporting-club"):  # Mui 06/12: barcelona.png salio mal
        return "img/escudos/Barcelonasc.png"
    return "img/escudos/" + sl + ".png"


def todos_con_escudo(equipos):
    """Regla de Mui (17/11): o salen los escudos de TODOS los equipos o no sale ninguno."""
    ok = all(escudo_auto(e) and escudo_img(escudo_auto(e), 180) is not None for e in equipos)
    if not ok:
        print("::warning::Falta el escudo de algún equipo: la tarjeta sale SIN escudos (regla de Mui)", flush=True)
    return ok


def escudo_img(ruta, lado):
    """Escudo (PNG con transparencia) de lotes/<ruta>, escalado a un cuadrado de 'lado'."""
    if not ruta:
        return None
    clave = (ruta, lado)
    if clave not in _ESC:
        f = ruta if os.path.isabs(ruta) else os.path.join(ROOT, "lotes", ruta)
        if not os.path.exists(f):
            bajar_escudo(f)
        try:
            im = Image.open(f).convert("RGBA")
            im.thumbnail((lado, lado), Image.LANCZOS)
            _ESC[clave] = im
        except Exception as e:
            print(f"::warning::No se pudo abrir el escudo {ruta}: {e}")
            _ESC[clave] = None
    return _ESC[clave]


def pegar_escudo(im, ruta, cx, cy, lado):
    e = escudo_img(ruta, lado)
    if e is not None:
        im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
        return True
    return False


_FG = os.path.join(ROOT, "scripts/guineo/fonts")
BIGS = lambda n: ImageFont.truetype(os.path.join(_FG, "BigShoulders-Bold.ttf"), n)
GMONO = lambda n: ImageFont.truetype(os.path.join(_FG, "GeistMono-Bold.ttf"), n)
SERI = lambda n: ImageFont.truetype(os.path.join(_FG, "InstrumentSerif-Italic.ttf"), n)


def portada_colores(c):
    """Colores de la portada (los mismos para PIL y para Remotion): bloque, franja y sus tintas."""
    K = (14, 15, 13)
    GA, GV = (246, 201, 14), (125, 186, 47)
    A1, tinta = tuple(Y), tuple(YT)
    if A1 in (GA, GV):
        A2, tinta2 = (GV if A1 == GA else GA), K
        tinta = K
    else:
        A2, tinta2 = tuple(YT), tuple(Y)
    return A1, tinta, A2, tinta2


def portada_layer(c, color, cara=False, solo_escudos=False):
    """Portada "Trópico Tipográfico" (estilo aprobado por Mui, 29/11; hecho con arte-y-gifs):
    bloque de color arriba con el titular enorme, la foto/video respira al medio, franja inferior con el dato.
    c = {"tipo": "portada", "texto": "CLÁSICO|DEL ASTILLERO", "sobre": "GUINEO · NOTICIAS", "fecha": "29.11.2026",
         "equipos": [{"escudo": "img/escudos/x.png"}, {...}] (opcional: los dos o ninguno), "pie": "¿Quién manda?"}"""
    # Mui 29/11: colores del club del que se habla; tema neutral = amarillo o verde Guineo con letras negras
    K = (14, 15, 13)
    GA, GV = (246, 201, 14), (125, 186, 47)
    A1, tinta = tuple(Y), tuple(YT)
    if A1 in (GA, GV):
        A2, tinta2 = (GV if A1 == GA else GA), K
        tinta = K
    else:  # club: franja de abajo con su segundo color y letras en su color principal
        A2, tinta2 = tuple(YT), tuple(Y)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if solo_escudos:  # 17/12: bloque, trama, titular y franja los anima Remotion (Cinetic); aqui solo escudos y "vs"
        _portada_escudos(im, d, c, cara)
        return im
    d.polygon([(0, 0), (W, 0), (W, 600), (0, 760)], fill=A1 + (255,))
    for y in range(560, 900, 26):  # semitono que se disuelve sobre la imagen
        for x in range(0, W, 26):
            borde = 600 + (760 - 600) * (1 - x / W)
            if y > borde:
                r = 10 * max(0, 1 - (y - borde) / 200)
                if r > 0.8:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=A1 + (255,))
    d.polygon([(0, 1560), (W, 1440), (W, H), (0, H)], fill=A2 + (255,))
    d.text((70, 96), (c.get("sobre") or "GUINEO · NOTICIAS").upper(), font=GMONO(32), fill=tinta)
    if c.get("fecha"):
        d.text((W - 70, 96), c["fecha"], font=GMONO(32), fill=tinta, anchor="ra")
    lineas = str(c.get("texto", "")).upper().split("|")
    y = 150
    for k, l in enumerate(lineas[:3]):
        sz = 230 if k == 0 else 120
        while d.textlength(l, font=BIGS(sz)) > W - 120 and sz > 60:
            sz -= 6
        d.text((60, y), l, font=BIGS(sz), fill=tinta); y += int(sz * 1.02)
    _portada_escudos(im, d, c, cara)
    if c.get("pie"):
        d.text((70, H - 260), c["pie"], font=BIGS(84), fill=tinta2)
    d.text((70, H - 120), "@GUINEOCOMUNICACIONES", font=GMONO(32), fill=tinta2)
    return im


def _portada_escudos(im, d, c, cara):
    eq = c.get("equipos") or []
    if c.get("escudo") and not eq:  # 28/12: portada de un solo club (escena 1 con grafico "escudo"); no es tarjeta de partido
        e_ = escudo_img(c["escudo"], 170 if cara else 320)
        if e_ is not None:
            cx, cy = (W - 150, 1330) if cara else (W // 2, 1000)
            im.alpha_composite(e_, (cx - e_.width // 2, cy - e_.height // 2))
        return
    tam, ye = (170, 1330) if cara else (280, 1000)  # 30/11: con cara, los escudos bajan a las esquinas y no la tapan
    escs = [escudo_img(e.get("escudo") or escudo_auto(e), tam) for e in eq[:2]] if len(eq) == 2 else []
    if len(escs) == 2 and all(escs):  # los dos escudos o ninguno
        for e_, cx in zip(escs, ((150, W - 150) if cara else (270, W - 270))):
            im.alpha_composite(e_, (cx - e_.width // 2, ye - e_.height // 2))
        if not cara:
            d.text((W / 2, 1000), "vs", font=SERI(150), fill=(248, 246, 238), anchor="mm", stroke_width=3, stroke_fill=(14, 15, 13))


def portada_remotion(c, ini, fin):
    """Datos de la portada para la capa Remotion: lineas con su tamano (medidos con la misma fuente que la version PIL)."""
    A1, tinta, A2, tinta2 = portada_colores(c)
    hx = lambda c_: "#%02X%02X%02X" % tuple(c_)
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    lineas = []
    for k, l in enumerate(str(c.get("texto", "")).upper().split("|")[:3]):
        sz = 230 if k == 0 else 120
        while d.textlength(l, font=BIGS(sz)) > W - 120 and sz > 60:
            sz -= 6
        lineas.append({"t": l, "size": sz})
    return {"ini": round(ini, 3), "fin": round(fin, 3), "sobre": (c.get("sobre") or "GUINEO · NOTICIAS").upper(),
            "fecha": c.get("fecha") or "", "lineas": lineas, "pie": c.get("pie") or "",
            "bloque": hx(A1), "tinta": hx(tinta), "franja": hx(A2), "tinta2": hx(tinta2)}


def cifra_remotion(c, ini, fin, oy, contar, texto_voz, marcas, wav_dur, lane_max):
    """17/12 (Cinetic): la cifra cae y aterriza con un golpe, un anillo de luz y un brillo; el texto sube letra por letra.
    "fichas" opcional = desglose de la cifra ([{"num": "6", "texto": "LigaPro"}, ...], hasta 3): caen de a una desde
    arriba en su propio carril, debajo del texto, cuando la voz las nombra (regla de Mui de las enumeraciones)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f, l = fit(d, c["valor"], 920, 1, [430, 380, 320, 280, 240])
    f2, l2 = fit(d, c["texto"], 880, 3, [72, 64, 56, 50], B)
    a2, de2 = f2.getmetrics()
    ty0 = 650 - (len(l2) - 1) * 28
    texto_fin = oy + ty0 + int((a2 + de2) * 1.1) * len(l2)
    out = {"ini": round(ini, 3), "fin": round(fin, 3), "y": oy, "valor": str(c["valor"]), "size": f.size,
           "texto": l2, "textoSize": f2.size, "textoY": oy + ty0, "contar": bool(contar), "fichas": [], "fichasY": 0}
    fichas = [x for x in (c.get("fichas") or []) if isinstance(x, dict) and x.get("num") is not None][:3]
    if fichas:
        y_carril = texto_fin + 12
        if y_carril + 132 > lane_max:
            print(f"::warning::Las fichas de la cifra '{c['valor']}' no entran sin tapar el subtitulo; se omiten", flush=True)
            return out
        pal = [re.sub(r"[^\wáéíóúñü]", "", w.lower()) for w in texto_voz.split()]
        tiempos = list(marcas) if len(marcas) == len(pal) else [wav_dur * sum(len(w) + 1 for w in pal[:i]) / max(1, sum(len(w) + 1 for w in pal)) for i in range(len(pal))]
        usados = -1
        for k, fi in enumerate(fichas):
            t = None
            clave = [re.sub(r"[^\wáéíóúñü]", "", w.lower()) for w in (str(fi["num"]) + " " + str(fi.get("texto", ""))).split()]
            for j in range(usados + 1, len(pal)):
                if pal[j] and pal[j] in clave:
                    t, usados = tiempos[j], j
                    break
            if t is None:
                t = wav_dur * (k + 1) / (len(fichas) + 1)
            out["fichas"].append({"num": str(fi["num"]), "texto": str(fi.get("texto", "")).upper(), "t": round(ini + max(0.5, t - 0.15), 3)})
        out["fichasY"] = y_carril
    return out


def titular_layout(c):
    """Medidas del titular (etiqueta, tamano y lineas), las mismas para la version PIL y para la capa Remotion."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    kf = B(40)
    kw = d.textlength(c["sobre"], font=kf) + 56
    for sz in [190, 170, 150, 130, 112, 100, 90, 80, 70]:
        f, l = fit(d, c["texto"], 900, 4, [sz])
        if len(l) * sz * 1.16 <= 650 and all(d.textlength(x, font=f) <= 900 for x in l):
            break
    return kf, kw, f, l, 215 + (660 - len(l) * f.size * 1.16) / 2


ESTILOS_TITULAR = ["palabra", "linea", "caida", "mascara"]


def nombre_equipo(d, nombre, maxw, sizes):
    """Nombre de un equipo en su franja: en 1 linea si entra; si no, en 2 (antes se cortaba: 'INDEPENDIENTE DEL' sin VALLE)."""
    f, l = fit(d, nombre, maxw, 1, sizes)
    if len(l) > 1 or d.textlength(l[0], font=f) > maxw:
        f, l = fit(d, nombre, maxw, 2, [s for s in (96, 84, 72, 62, 54, 48) if s <= sizes[0]])
    return f, l[:2]


def lineas_equipo(d, l, f, x, cy, anchor):
    """Dibuja el nombre (1 o 2 lineas) centrado en altura sobre cy."""
    paso = f.size * 1.05
    for k, t in enumerate(l):
        d.text((x, cy + (k - (len(l) - 1) / 2) * paso), t, font=f, fill=INK, anchor=anchor)


TEXTOS_RM = ("titular", "escudo", "cita")  # 18/12: tarjetas de texto que anima Remotion (490, 73 y 47 escenas)


def texto_layout(c):
    """Medidas comunes (las mismas que card()) de las tarjetas de texto: etiqueta, lineas, tamano, y0 y centro."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    if c["tipo"] == "titular":
        kf, kw, f, l, y0 = titular_layout(c)
        return {"sobre": c["sobre"], "sobreW": round(kw), "sobreY": 110, "f": f, "l": l, "y0": y0, "cx": W // 2}
    if c["tipo"] == "escudo":
        f, l = fit(d, c["texto"], 900, 2, [130, 112, 96, 84])
        sobre = c.get("sobre") or ""
        kw = d.textlength(sobre, font=B(40)) + 56 if sobre else 0
        return {"sobre": sobre, "sobreW": round(kw), "sobreY": 470, "f": f, "l": l, "y0": 570, "cx": W // 2}
    for sz in [180, 160, 140, 120, 105, 92, 80]:  # cita: igual que card()
        f, l = fit(d, c["texto"], 860, 4, [sz])
        if len(l) * sz * 1.16 <= 450:
            break
    return {"sobre": "", "sobreW": 0, "sobreY": 0, "f": f, "l": l, "y0": 130 + (450 - len(l) * f.size * 1.16) / 2, "cx": W // 2 + 15}


def texto_remotion(c, ini, fin, oy, n, estatico):
    """Titular, escudo y cita animados en Remotion (mismo componente; el estilo de entrada rota escena a escena)."""
    t = texto_layout(c)
    out = {"ini": round(ini, 3), "fin": round(fin, 3), "y": oy, "sobre": t["sobre"], "sobreW": t["sobreW"], "sobreY": t["sobreY"],
           "lineas": t["l"], "size": t["f"].size, "y0": round(t["y0"], 1), "cx": t["cx"],
           "estilo": ESTILOS_TITULAR[n % len(ESTILOS_TITULAR)], "estatico": bool(estatico)}
    if c["tipo"] == "escudo":
        out["escudo"] = escudo_uri(c["escudo"], 380)
        if out["escudo"]:
            out["escudo"]["cy"] = 250
    if c["tipo"] == "cita":
        d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        f2, l2 = fit(d, c["autor"], 860, 2, [48, 42], B)
        a, de = f2.getmetrics()
        out["barra"] = True
        out["autor"] = {"lineas": l2, "size": f2.size, "paso": int((a + de) * 1.12), "alto": a + de, "top": 610}
    return out


def huecos_texto(c, oy):
    """Espacios libres a los costados de cada linea (x0, x1, arriba, abajo, lado), en el reel."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    t = texto_layout(c)
    f, alto, out = t["f"], t["f"].size * 1.16, []
    for i, x in enumerate(t["l"]):
        w = d.textlength(x, font=f)
        top = oy + t["y0"] + i * alto
        out.append((t["cx"] + w / 2 + 18, W - 40, top, top + alto, "der"))
        if c["tipo"] != "cita":  # a la izquierda de la cita esta la barra
            out.append((40, t["cx"] - w / 2 - 18, top, top + alto, "izq"))
    return out


def fondo_texto(c):
    t = texto_layout(c)
    fin = int(t["y0"] + len(t["l"]) * t["f"].size * 1.16)
    return max(fin, 720) if c["tipo"] == "cita" else fin


PLACAS_RM = ("marcador", "partido")  # 18/12: tarjetas de equipos que tambien anima Remotion (104 y 82 escenas)


def escudo_uri(ruta, lado):
    """El mismo escudo que pega la version PIL, como imagen embebida para la capa Remotion."""
    e = escudo_img(ruta, lado)
    if e is None:
        return None
    b = io.BytesIO()
    e.save(b, "PNG")
    return {"src": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), "w": e.width, "h": e.height}


def placa_remotion(c, ini, fin, oy, estatico):
    """18/12: marcador y partido animados en Remotion con las MISMAS medidas, fuentes y colores que card()."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    kind = c["tipo"]
    con = todos_con_escudo(c["equipos"])
    eqs = []
    for i, e in enumerate(c["equipos"]):
        if kind == "marcador":
            esc = escudo_uri(escudo_auto(e), 180) if con else None
            x0 = 280 if esc else 105
            f, l = nombre_equipo(d, e["nombre"], W - 300 - x0 - 20, [130, 112, 96, 84, 72, 62])
            eqs.append({"nombre": l, "size": f.size, "color": e["color"], "goles": str(e.get("goles", "")), "escudo": esc,
                        "ex": 170, "ey": 140, "x": x0, "centro": False})
        else:
            esc = escudo_uri(escudo_auto(e), 190) if con else None
            if esc:
                f, l = nombre_equipo(d, e["nombre"], 680, [120, 104, 92, 80, 70])
                x = (290 + W - 60) / 2
            else:
                f, l = nombre_equipo(d, e["nombre"], 880, [130, 112, 96, 84, 72])
                x = W / 2
            eqs.append({"nombre": l, "size": f.size, "color": e["color"], "goles": "", "escudo": esc,
                        "ex": 175, "ey": 140 + (-20 if i == 0 else 20), "x": x, "centro": True})
    f, l = fit(d, c["pie"], 900, 2, [52, 46, 40], B)
    a, de = f.getmetrics()
    out = {"ini": round(ini, 3), "fin": round(fin, 3), "y": oy, "tipo": kind, "equipos": eqs,
           "pie": {"lineas": l, "size": f.size, "paso": int((a + de) * 1.12), "alto": a + de, "top": 710},
           "estatico": bool(estatico)}
    if kind == "partido":
        hora = c.get("hora", "VS")
        out["hora"] = {"texto": hora, "w": round(d.textlength(hora, font=A(84)) + 70)}
    return out


def fondo_placa(c):
    """Donde termina el pie de un marcador/partido (coordenadas de la tarjeta)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f, l = fit(d, c["pie"], 900, 2, [52, 46, 40], B)
    a, de = f.getmetrics()
    return 710 + len(l) * int((a + de) * 1.12)


def card(c):
    if not c or c.get("tipo") in ANIMADOS or c.get("tipo") in ("ninguno", "portada"):
        return None
    im = Image.new("RGBA", (W, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    kind = c["tipo"]
    if kind == "titular":
        kf, kw, f, l, y0 = titular_layout(c)
        d.rectangle([(W - kw) / 2, 110, (W + kw) / 2, 186], fill=Y)
        d.text((W / 2, 148), c["sobre"], font=kf, fill=YT, anchor="mm")
        titular(d, l, f, y0, W // 2)
    elif kind == "cifra":
        f, l = fit(d, c["valor"], 920, 1, [430, 380, 320, 280, 240])
        ctext(d, 60, l, f, YC, 1.0)
        f2, l2 = fit(d, c["texto"], 880, 3, [72, 64, 56, 50], B)
        ctext(d, 650 - (len(l2) - 1) * 28, l2, f2, INK, 1.1)
    elif kind == "marcador":
        con_escudo = todos_con_escudo(c["equipos"])
        for i, e in enumerate(c["equipos"]):
            y = 90 + i * 300
            d.rectangle([60, y, W - 60, y + 280], fill=rgb(e["color"]))
            x0 = 105
            if con_escudo and pegar_escudo(im, escudo_auto(e), 170, y + 140, 180):
                x0 = 280
            f, l = nombre_equipo(d, e["nombre"], W - 300 - x0 - 20, [130, 112, 96, 84, 72, 62])
            lineas_equipo(d, l, f, x0, y + 140, "lm")
            d.rectangle([W - 300, y, W - 60, y + 280], fill=INK)
            d.text((W - 180, y + 140), str(e["goles"]), font=A(210), fill=BG, anchor="mm")
        f, l = fit(d, c["pie"], 900, 2, [52, 46, 40], B)
        ctext(d, 710, l, f, YC)
    elif kind == "cita":
        d.rectangle([60, 130, 76, 720], fill=Y)
        # 28/11: las citas largas se montaban sobre el autor; ahora se achica hasta que entre en 450 px.
        for sz in [180, 160, 140, 120, 105, 92, 80]:
            f, l = fit(d, c["texto"], 860, 4, [sz])
            if len(l) * sz * 1.16 <= 450:
                break
        titular(d, l, f, 130 + (450 - len(l) * f.size * 1.16) / 2, W // 2 + 15)
        f2, l2 = fit(d, c["autor"], 860, 2, [48, 42], B)
        ctext(d, 610, l2, f2, YC, cx=W // 2 + 15)
    elif kind == "duo":
        for i, (n, lb) in enumerate(((c["a"], c["a_texto"]), (c["b"], c["b_texto"]))):
            x0 = 60 + i * 490
            d.rectangle([x0, 90, x0 + 470, 620], fill=(30, 42, 36))
            d.rectangle([x0, 90, x0 + 470, 104], fill=Y)
            f, ls = fit(d, n, 420, 1, [260, 220, 180])
            d.text((x0 + 235, 300), ls[0], font=f, fill=YC, anchor="mm")
            f2, ls2 = fit(d, lb, 420, 2, [52, 46, 40], B)
            ctext(d, 490, ls2, f2, INK, cx=x0 + 235)
        f, l = fit(d, c["pie"], 900, 2, [56, 50, 44], B)
        ctext(d, 680, l, f, INK)
    elif kind == "partido":
        con_escudo = todos_con_escudo(c["equipos"])
        for i, e in enumerate(c["equipos"]):
            y = 90 + i * 300
            d.rectangle([60, y, W - 60, y + 280], fill=rgb(e["color"]))
            if con_escudo and pegar_escudo(im, escudo_auto(e), 175, y + 140 + (-20 if i == 0 else 20), 190):
                f, l = nombre_equipo(d, e["nombre"], 680, [120, 104, 92, 80, 70])
                lineas_equipo(d, l, f, (290 + W - 60) / 2, y + 140, "mm")
            else:
                f, l = nombre_equipo(d, e["nombre"], 880, [130, 112, 96, 84, 72])
                lineas_equipo(d, l, f, W / 2, y + 140, "mm")
        w = d.textlength(c.get("hora", "VS"), font=A(84)) + 70
        d.rectangle([(W - w) / 2, 325, (W + w) / 2, 435], fill=Y)
        d.text((W / 2, 380), c.get("hora", "VS"), font=A(84), fill=YT, anchor="mm")
        f, l = fit(d, c["pie"], 900, 2, [52, 46, 40], B)
        ctext(d, 710, l, f, YC)
    elif kind == "protagonista":
        d.rectangle([60, 110, W - 60, 760], fill=(*rgb(c["color"]), 235))
        d.rectangle([60, 110, W - 60, 124], fill=Y)
        f0, l0 = fit(d, c["rol"], 860, 1, [46, 40, 34], B)
        ctext(d, 165, l0, f0, INK)
        for sz in [170, 150, 130, 112, 96]:
            f, l = fit(d, c["nombre"], 860, 2, [sz])
            if len(l) * sz * 1.16 <= 340:
                break
        titular(d, l, f, 245 + (330 - len(l) * f.size * 1.16) / 2, W // 2)
        f2, l2 = fit(d, c["dato"], 840, 2, [80, 70, 60, 50])
        titular(d, l2, f2, 600 + (130 - len(l2) * f2.size * 1.16) / 2, W // 2, YC)
    elif kind == "escudo":
        pegar_escudo(im, c["escudo"], W / 2, 250, 380)
        if c.get("sobre"):
            kf = B(40)
            kw = d.textlength(c["sobre"], font=kf) + 56
            d.rectangle([(W - kw) / 2, 470, (W + kw) / 2, 546], fill=Y)
            d.text((W / 2, 508), c["sobre"], font=kf, fill=YT, anchor="mm")
        f, l = fit(d, c["texto"], 900, 2, [130, 112, 96, 84])
        titular(d, l, f, 570, W // 2)
    elif kind == "alineacion":
        # Mui 30/11: todo reel de un partido lleva al menos una imagen con alineaciones (posibles en la previa,
        # las del partido en el post). No se narran: solo se ven. lineas = de atras (arquero) hacia adelante.
        col = rgb(c.get("color", "#2E7D4F"))
        kf = B(36)
        sobre = c.get("sobre", "POSIBLE ALINEACIÓN")
        kw = d.textlength(sobre, font=kf) + 50
        d.rectangle([(W - kw) / 2, 0, (W + kw) / 2, 64], fill=Y)
        d.text((W / 2, 32), sobre, font=kf, fill=YT, anchor="mm")
        x0 = 110
        if c.get("escudo") and pegar_escudo(im, c["escudo"], 130, 135, 110):
            x0 = 205
        f, l = fit(d, c.get("equipo", ""), W - x0 - 80, 1, [84, 74, 64, 56])
        d.text((x0, 135), l[0] if l else "", font=f, fill=INK, anchor="lm", stroke_width=4, stroke_fill=BG)
        if c.get("esquema"):
            d.text((W - 70, 135), c["esquema"], font=A(56), fill=YC, anchor="rm", stroke_width=4, stroke_fill=BG)
        top, bot = 205, 830
        d.rounded_rectangle([60, top, W - 60, bot], 18, fill=(24, 92, 52, 235), outline=(235, 240, 230, 255), width=4)
        d.line([60, (top + bot) / 2, W - 60, (top + bot) / 2], fill=(235, 240, 230, 160), width=3)
        d.rectangle([W / 2 - 170, bot - 110, W / 2 + 170, bot], outline=(235, 240, 230, 200), width=3)
        d.rectangle([W / 2 - 170, top, W / 2 + 170, top + 110], outline=(235, 240, 230, 200), width=3)
        lineas = [x for x in c.get("lineas", []) if x]
        nf = B(30)
        for i, fila in enumerate(lineas):
            y = bot - 55 - i * (bot - top - 110) / max(1, len(lineas) - 1)
            for j, nom in enumerate(fila):
                x = 60 + (W - 120) * (j + 1) / (len(fila) + 1)
                d.ellipse([x - 26, y - 44, x + 26, y + 8], fill=col + (255,), outline=(255, 255, 255, 255), width=4)
                alterna = len(fila) >= 5  # 5 o mas en la linea: nombres arriba y abajo alternados para que no se monten
                fz, ln = fit(d, str(nom).upper(), (W - 120) / len(fila) * (1.8 if alterna else 1) - 10, 1, [30, 27, 24, 21], B)
                ly = y - 66 if (alterna and j % 2) else y + 30
                d.text((x, ly), ln[0] if ln else "", font=fz, fill=INK, anchor="mm", stroke_width=4, stroke_fill=BG)
        if c.get("dt"):
            ctext(d, bot + 20, ["DT: " + str(c["dt"]).upper()], B(34), YC)
    elif kind == "estadisticas":
        # 12/12: barras partidas local | rival (dataviz: barra fina con punta redondeada, 2 px de aire entre los dos
        # colores, valores escritos en tinta de texto y no en el color del equipo, colores de equipo distinguibles).
        a, b = c.get("local", {}), c.get("rival", {})
        filas = c.get("filas") or filas_desde_api(c.get("api"))
        sobre = c.get("sobre", "ESTADÍSTICAS DEL PARTIDO")
        kf = B(36)
        kw = d.textlength(sobre, font=kf) + 50
        d.rectangle([(W - kw) / 2, 0, (W + kw) / 2, 64], fill=Y)
        d.text((W / 2, 32), sobre, font=kf, fill=YT, anchor="mm")
        _cab_equipos(im, d, a, b, 150)
        ca = rgb(a.get("color", "#F6C90E"))
        cb = colores_distintos(ca, rgb(b.get("color", "#7DBA2F")), rgb(b["color2"]) if b.get("color2") else None)
        filas = [f_ for f_ in filas if num_stat(f_[1]) is not None and num_stat(f_[2]) is not None][:5]
        alto = (880 - 250) / max(1, len(filas))
        for k, (etq, va, vb) in enumerate(filas):
            y0 = 250 + k * alto
            etq = str(etq) if str(etq) == "xG" else str(etq).upper()
            d.text((W / 2, y0 + 24), etq, font=B(34), fill=INK, anchor="mm", stroke_width=3, stroke_fill=BG)
            na, nb = num_stat(va), num_stat(vb)
            tot = na + nb
            frac = 0.5 if tot <= 0 else na / tot
            x0, x1, yb = 200, W - 200, y0 + 78
            xm = x0 + (x1 - x0) * frac
            d.rounded_rectangle([x0, yb - 16, x1, yb + 16], 16, fill=(40, 46, 43))
            if xm - 1 > x0:
                d.rounded_rectangle([x0, yb - 16, xm - 1, yb + 16], 16, fill=ca)
                d.rectangle([max(x0 + 16, xm - 17), yb - 16, xm - 1, yb + 16], fill=ca)
            if xm + 1 < x1:
                d.rounded_rectangle([xm + 1, yb - 16, x1, yb + 16], 16, fill=cb)
                d.rectangle([xm + 1, yb - 16, min(x1 - 16, xm + 17), yb + 16], fill=cb)
            gana_a, gana_b = (na > nb, nb > na) if etq not in MENOS_ES_MEJOR else (False, False)
            d.text((x0 - 24, yb), txt_stat(va), font=A(70 if gana_a else 58), fill=YC if gana_a else INK, anchor="rm", stroke_width=3, stroke_fill=BG)
            d.text((x1 + 24, yb), txt_stat(vb), font=A(70 if gana_b else 58), fill=YC if gana_b else INK, anchor="lm", stroke_width=3, stroke_fill=BG)
        if c.get("fuente"):
            d.text((W - 70, 880), "Datos: " + c["fuente"], font=B(24), fill=INK, anchor="rm", stroke_width=3, stroke_fill=BG)
    elif kind == "tabla":
        # 12/12: tramo de la tabla de posiciones; la fila del protagonista resaltada con el color del reel.
        # filas: [[pos, "Equipo", pts, dg], ...] o "api": standings[][] de /standings (football-docs: arreglo anidado).
        filas = c.get("filas") or [[x["rank"], x["team"]["name"], x["points"], x.get("goalsDiff")] for x in (c.get("api") or [])]
        filas = filas[:8]
        sobre = c.get("sobre", "TABLA DE POSICIONES")
        kf = B(36)
        kw = d.textlength(sobre, font=kf) + 50
        d.rectangle([(W - kw) / 2, 0, (W + kw) / 2, 64], fill=Y)
        d.text((W / 2, 32), sobre, font=kf, fill=YT, anchor="mm")
        d.text((W - 230, 110), "PTS", font=B(30), fill=INK, anchor="mm")
        d.text((W - 110, 110), "DG", font=B(30), fill=INK, anchor="mm")
        con = all(escudo_img(escudo_auto({"nombre": str(f_[1])}), 70) is not None for f_ in filas) if c.get("escudos", True) else False
        dest = slug(str(c.get("destacar", "")))
        alto = min(92, (880 - 145) / max(1, len(filas)))
        for k, f_ in enumerate(filas):
            pos, nom, pts = f_[0], str(f_[1]), f_[2]
            dg = f_[3] if len(f_) > 3 else None
            y0 = 145 + k * alto
            yc = y0 + alto / 2
            marcado = dest and slug(nom) == dest
            d.rounded_rectangle([60, y0 + 4, W - 60, y0 + alto - 4], 12, fill=Y if marcado else (24, 30, 27, 225))
            tinta = YT if marcado else INK
            d.text((110, yc), str(pos), font=A(52), fill=tinta, anchor="mm")
            xn = 170
            if con and pegar_escudo(im, escudo_auto({"nombre": nom}), 205, yc, 62):
                xn = 255
            f2, l2 = fit(d, nom.upper(), W - 330 - xn, 1, [50, 44, 38, 34], B)
            d.text((xn, yc), l2[0] if l2 else "", font=f2, fill=tinta, anchor="lm")
            d.text((W - 230, yc), str(pts), font=A(56), fill=tinta, anchor="mm")
            if dg is not None:
                dgs = str(dg) if str(dg).startswith(("+", "-")) or str(dg) == "0" else (f"+{dg}" if num_stat(dg) and num_stat(dg) > 0 else str(dg))
                d.text((W - 110, yc), dgs, font=B(40), fill=tinta, anchor="mm")
        if c.get("fuente"):
            d.text((W - 70, 880), "Datos: " + c["fuente"], font=B(24), fill=INK, anchor="rm", stroke_width=3, stroke_fill=BG)
    elif kind == "cierre":
        marca_txt = c.get("marca", MARCA)
        logo = os.path.join(ROOT, "scripts/guineo/logo-guineo.png")
        if os.path.exists(logo):
            ctext(d, 40, [c["texto"]], fit(d, c["texto"], 900, 1, [110, 96, 84])[0], INK)
            lg = Image.open(logo).convert("RGBA").resize((330, 330), Image.LANCZOS)
            im.alpha_composite(lg, ((W - 330) // 2, 185))
            d.rectangle([60, 545, W - 60, 805], fill=Y)
            f, l = fit(d, marca_txt, 880, 2, [120, 110, 96, 84])
            titular(d, l, f, 675 - len(l) * f.size * 1.16 / 2, W // 2, YT)
        else:
            ctext(d, 170, [c["texto"]], fit(d, c["texto"], 900, 1, [120, 100, 84])[0], INK)
            d.rectangle([60, 360, W - 60, 660], fill=Y)
            f, l = fit(d, marca_txt, 880, 2, [120, 110, 96, 84])
            titular(d, l, f, 510 - len(l) * f.size * 1.16 / 2, W // 2, YT)
    else:
        raise ValueError(f"tipo de escena desconocido: {kind}")
    return im


def opciones_layer(ops):
    """12/12: la pregunta final cerrada con sus opciones escritas en pantalla (regla 07/12). Sin emojis (la
    fuente no los tiene): un circulo de color dibujado + la palabra."""
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(46, 125, 215), (215, 38, 61), (125, 186, 47), (246, 201, 14)]
    ops = [str(o).upper() for o in ops][:3]
    anch = (W - 120 - 30 * (len(ops) - 1)) / max(1, len(ops))
    for k, o in enumerate(ops):
        x0 = 60 + k * (anch + 30)
        d.rounded_rectangle([x0, 10, x0 + anch, 120], 55, fill=(13, 20, 17, 230), outline=INK + (255,), width=4)
        d.ellipse([x0 + 26, 39, x0 + 78, 91], fill=cols[k % 4] + (255,))
        f, l = fit(d, o, anch - 120, 1, [58, 50, 44, 38], B)
        d.text((x0 + 96 + (anch - 120) / 2, 65), l[0] if l else "", font=f, fill=INK, anchor="mm")
    return im


def boton_layer(t, t0, texto="SÍGUENOS"):
    """12/12 (pendiente del 27/11): boton rojo animado en los ultimos ~3 s, arriba a la derecha (no tapa caras
    ni el subtitulo): aparece con rebote, late y recibe un "clic" con la mano."""
    if t < t0:
        return None
    k = t - t0
    esc = ease(k / 0.35) * (1 + 0.12 * np.exp(-((k - 0.35) * 6) ** 2))
    if k > 1.1:
        esc *= 1 - 0.08 * np.exp(-((k - 1.25) * 14) ** 2)  # se hunde con el clic
    im = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = A(54)
    w_ = d.textlength(texto, font=f) + 70
    h_ = 96
    cx, cy = W - 60 - w_ / 2, 100
    w2, h2 = w_ * esc / 2, h_ * esc / 2
    if w2 > 4:
        d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], int(h2), fill=(230, 33, 23, 255))
        if esc > 0.6:
            d.text((cx, cy), texto, font=A(int(54 * esc)), fill=(255, 255, 255), anchor="mm")
    if k > 0.6:  # la mano llega y hace clic
        mx = cx + 30 + 120 * max(0, 1 - (k - 0.6) / 0.5)
        my = cy + 20 + 80 * max(0, 1 - (k - 0.6) / 0.5)
        d.polygon([(mx, my), (mx + 18, my + 52), (mx + 28, my + 34), (mx + 50, my + 44)], fill=(255, 255, 255), outline=(13, 20, 17), width=3)
        if 1.1 < k < 1.5:
            r = 30 + 60 * (k - 1.1)
            d.ellipse([mx - r, my - r, mx + r, my + r], outline=(255, 255, 255, int(255 * (1.5 - k) / 0.4)), width=5)
    return im


def marca(tag):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = A(46)
    w = d.textlength(MARCA, font=f) + 48
    d.rectangle([60, 120, 60 + w, 200], fill=Y)
    d.text((60 + w / 2, 160), MARCA, font=f, fill=YT, anchor="mm")
    d.text((60, 225), tag, font=B(34), fill=INK, anchor="lm", stroke_width=3, stroke_fill=BG)
    return im


def hora_layer(text):
    """12/12 (Mui): hora del partido en grande junto al subtitulo, en la escena donde se menciona ("hora": "SÁB 12:30")."""
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = A(78)
    w = d.textlength(text, font=f) + 70
    d.rounded_rectangle([W / 2 - w / 2, 8, W / 2 + w / 2, 122], radius=24, fill=Y)
    d.text((W / 2, 65), text, font=f, fill=YT, anchor="mm")
    return im


def caption_layer(text):
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f, l = fit(d, text, 800, 2, [66, 60, 54], B)
    ls = sum(f.getmetrics()) * 1.15
    y = 150 - ls * len(l) / 2
    for t in l:
        d.text((W / 2, y), t, font=f, fill=INK, anchor="ma", stroke_width=6, stroke_fill=BG)
        y += ls
    return im


def trozos(text, marcas, dur):
    """Agrupa palabras en subtitulos y les da tiempos (reales si la voz los entrega)."""
    words = text.split()
    grupos, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) >= 5 or (len(cur) >= 3 and w[-1] in ",:;."):
            grupos.append(cur)
            cur = []
    if cur:
        if len(cur) == 1 and grupos:
            grupos[-1] += cur
        else:
            grupos.append(cur)
    total = sum(len(w) + 1 for w in words)
    out = []
    for g in grupos:
        i = g[0]
        if len(marcas) == len(words):
            ini = marcas[i]
        else:
            ini = dur * sum(len(w) + 1 for w in words[:i]) / total
        out.append((ini, " ".join(words[j] for j in g)))
    return out


# ---- Capa grafica con Remotion (regla de Mui, 13/12: herramientas de Remotion en TODOS los reels) ----
REMOTION_DIR = os.path.join(ROOT, "scripts/guineo/remotion")


def remotion_activo():
    """La capa Remotion se usa si esta instalada (npm ci en la Action) y nadie la apago con GUINEO_REMOTION=0."""
    return os.environ.get("GUINEO_REMOTION", "1") != "0" and os.path.isdir(os.path.join(REMOTION_DIR, "node_modules", "@remotion"))


def subs_remotion(text, marcas, dur, inicio, fin_escena, y, gancho, resaltar=()):
    """Subtitulos palabra por palabra para Remotion: mismos grupos que trozos(), con el tiempo de cada palabra
    (reales si la voz los trae; si no, repartidos por letras dentro de la frase)."""
    words = text.split()
    if not words:
        return []
    total = sum(len(w) + 1 for w in words)
    if len(marcas) == len(words):
        tiempos = list(marcas)
    else:
        tiempos = [dur * sum(len(w) + 1 for w in words[:i]) / total for i in range(len(words))]
    clave = {r.lower() for r in resaltar}
    grupos = trozos(text, marcas, dur)
    out, k = [], 0
    for g, (ini, txt) in enumerate(grupos):
        n = len(txt.split())
        pal = [{"w": w, "t": round(inicio + tiempos[k + j], 3),
                "clave": bool(re.search(r"\d", w)) or re.sub(r"[^\wáéíóúñü]", "", w.lower()) in clave}
               for j, w in enumerate(words[k:k + n])]
        k += n
        fin = inicio + grupos[g + 1][0] if g + 1 < len(grupos) else fin_escena
        out.append({"ini": round(inicio + ini, 3), "fin": round(fin, 3), "y": y, "gancho": bool(gancho and g == 0), "palabras": pal})
    return out


def render_capa(props, carpeta):
    """Dibuja la capa transparente con Remotion. Devuelve el patron de PNG o None si fallo (y avisa)."""
    js = os.path.join(carpeta, "capa.json")
    with open(js, "w", encoding="utf-8") as fh:
        json.dump(props, fh, ensure_ascii=False)
    t0 = time.time()
    try:
        subprocess.run(["node", os.path.join(REMOTION_DIR, "render.mjs"), js, os.path.join(carpeta, "capa")],
                       cwd=REMOTION_DIR, check=True, timeout=1200)
    except Exception as e:
        print(f"::warning::La capa Remotion fallo ({e}); el reel sale con los subtitulos de siempre", flush=True)
        return None
    print(f"::notice::Capa Remotion: {props['frames']} cuadros en {round(time.time() - t0, 1)} s", flush=True)
    return os.path.join(carpeta, "capa", "c-*.png")


async def _voz(text, mp3, voice=None):
    voice = voice or VOICE
    try:
        com = edge_tts.Communicate(text, voice, rate=RITMO, boundary="WordBoundary")
    except TypeError:
        com = edge_tts.Communicate(text, voice, rate=RITMO)
    marcas = []
    with open(mp3, "wb") as fh:
        async for ch in com.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                marcas.append(ch["offset"] / 1e7)
    return marcas


def voz(text, base, voice=None):
    """Devuelve (wav, duracion, tiempos de palabra)."""
    mp3, wav = base + ".mp3", base + ".wav"
    for intento in range(1, 5):
        try:
            marcas = asyncio.run(_voz(text, mp3, voice))
            break
        except Exception as e:
            print(f"Voz fallo (intento {intento}): {type(e).__name__}: {e}", flush=True)
            if intento == 4:
                raise
            time.sleep(5 * intento)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", "volume=-3dB", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", wav])
    with wave.open(wav) as w:
        return wav, w.getnframes() / w.getframerate(), marcas


def abrir(url, timeout=60):
    agente = "Mozilla/5.0 (X11; Linux x86_64) GuineoComunicaciones/1.0"
    if "wikimedia.org" in url:
        agente = "GuineoComunicacionesReels/1.0 (https://github.com/rodovint/MoneyPrinterTurbo)"
    pedido = urllib.request.Request(url, headers={"User-Agent": agente, "Accept": "*/*"})
    for intento in range(4):
        try:
            return urllib.request.urlopen(pedido, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code != 429 or intento == 3:
                raise
            time.sleep(10 * (intento + 1))


def tramo(origen, ini, fin, base):
    """Recorta un tramo de la narracion grabada por una persona."""
    wav = base + ".wav"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-to", str(fin), "-i", origen,
                           "-af", LIMPIEZA, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", wav])
    with wave.open(wav) as w:
        return wav, w.getnframes() / w.getframerate(), []


LIMPIEZA = ("highpass=f=80,afftdn=nf=-25,deesser,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
            "equalizer=f=3000:t=q:w=1.2:g=3,volume=3dB")


EXT_AUDIO = (".m4a", ".mp3", ".wav", ".ogg", ".opus", ".aac", ".mp4")


def buscar_audio(base):
    """Acepta 'audio/01' con cualquier extension comun de audio."""
    if os.path.splitext(base)[1].lower() in EXT_AUDIO and os.path.exists(base):
        return base
    for ext in EXT_AUDIO:
        if os.path.exists(base + ext):
            return base + ext
    return None


def silencios(origen, umbral=-35, minimo=0.3):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", origen, "-af", f"silencedetect=n={umbral}dB:d={minimo}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    fin = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    dur = float(re.search(r"Duration: (\d+):(\d+):([0-9.]+)", out).group(3)) + \
        60 * float(re.search(r"Duration: (\d+):(\d+)", out).group(2)) + \
        3600 * float(re.search(r"Duration: (\d+)", out).group(1))
    pares = list(zip(ini, fin + [dur] * (len(ini) - len(fin))))
    return pares, dur


def repartir(origen, textos):
    """Divide una grabacion en escenas usando las pausas entre frases."""
    pares, dur = silencios(origen)
    voz_ini = pares[0][1] if pares and pares[0][0] <= 0.05 else 0.0
    voz_fin = pares[-1][0] if pares and pares[-1][1] >= dur - 0.05 else dur
    huecos = [(a, b) for a, b in pares if a > voz_ini + 0.2 and b < voz_fin - 0.2]
    pesos = [max(len(t), 1) for t in textos]
    total, acum, cortes, desde = sum(pesos), 0, [], voz_ini
    for p in pesos[:-1]:
        acum += p
        esperado = voz_ini + (voz_fin - voz_ini) * acum / total
        candidatos = [(abs((a + b) / 2 - esperado) / (0.4 + (b - a)), (a + b) / 2) for a, b in huecos if (a + b) / 2 > desde + 0.4]
        corte = min(candidatos)[1] if candidatos and min(candidatos)[0] < 6 else esperado
        cortes.append(corte)
        desde = corte
    bordes = [max(0.0, voz_ini - 0.1)] + cortes + [min(dur, voz_fin + 0.15)]
    tramos = list(zip(bordes[:-1], bordes[1:]))
    print("Escenas detectadas:", ", ".join(f"{a:.1f}-{b:.1f}" for a, b in tramos), flush=True)
    return tramos


def fondos(clave, carpeta, cuantos=6):
    """Descarga clips verticales o recortables, solo si sus etiquetas son de futbol."""
    if not clave:
        print("Sin clave de Pixabay: fondo liso")
        return []
    vistos, hits = set(), []
    for q in BUSQUEDAS:
        url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
            {"key": clave, "q": q, "per_page": 30, "safesearch": "true", "video_type": "film", "category": "sports"})
        try:
            with abrir(url, 30) as r:
                data = json.load(r)
        except Exception as e:
            print(f"::warning::Pixabay fallo en la busqueda {q}: {type(e).__name__} {getattr(e, 'code', '')}")
            continue
        for h in data.get("hits", []):
            tags = {t.strip().lower() for t in h.get("tags", "").split(",")}
            palabras = {p for t in tags for p in t.split()}
            if h["id"] in vistos or not (palabras & ETIQUETAS) or palabras & EXCLUIR:
                continue
            vistos.add(h["id"])
            hits.append(h)
    random.shuffle(hits)
    out = []
    for h in hits:
        if len(out) >= cuantos:
            break
        v = h["videos"].get("medium") or h["videos"].get("small")
        if not v or not v.get("url"):
            continue
        p = os.path.join(carpeta, f"bg{h['id']}.mp4")
        try:
            with abrir(v["url"], 120) as r, open(p, "wb") as fh:
                shutil.copyfileobj(r, fh)
            print("Clip", h["id"], h.get("tags"))
            out.append(p)
        except Exception as e:
            print(f"::warning::No se pudo bajar el clip {h['id']}: {type(e).__name__} {getattr(e, 'code', '')}")
    print(f"::notice::Clips de fondo: {len(out)} de {len(hits)} candidatos")
    return out


def foto_de_categoria(categoria, n=0):
    """28/11: cuando no se puede ver Commons desde el chat, "foto_commons_categoria": "Darío Benedetto" elige en la Action
    la foto n (0 = la primera) de esa categoria; foto_commons revisa despues la licencia."""
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "list": "categorymembers", "cmtitle": "Category:" + categoria,
         "cmtype": "file", "cmlimit": 50})
    try:
        with abrir(url, 30) as r:
            fotos = [m["title"][5:] for m in json.load(r)["query"]["categorymembers"]
                     if m["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
        if fotos:
            t = fotos[min(int(n), len(fotos) - 1)]
            print(f"::notice::Foto de la categoria {categoria}: {t}", flush=True)
            return t
        print(f"::warning::La categoria {categoria} no tiene fotos", flush=True)
    except Exception as e:
        print(f"::warning::No se pudo leer la categoria {categoria}: {e}", flush=True)
    return None


def foto_commons(titulo, carpeta):
    """Baja una foto de Wikimedia Commons solo si su licencia es libre. Devuelve (ruta, credito)."""
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "prop": "imageinfo", "titles": "File:" + titulo,
         "iiprop": "url|extmetadata", "iiurlwidth": 1920})
    try:
        with abrir(url, 30) as r:
            pag = next(iter(json.load(r)["query"]["pages"].values()))
        info = pag["imageinfo"][0]
        meta = info["extmetadata"]
        lic = meta.get("License", {}).get("value", "").lower()
        nombre = meta.get("LicenseShortName", {}).get("value", "")
        if not (lic.startswith(("cc-by", "cc0", "pd"))):
            print(f"::warning::Foto descartada por licencia: {titulo} ({nombre})")
            return None, None
        autor = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()[:50]
        destino = os.path.join(carpeta, "c" + str(abs(hash(titulo))) + ".jpg")
        with abrir(info.get("thumburl") or info["url"], 120) as r, open(destino, "wb") as fh:
            shutil.copyfileobj(r, fh)
        credito = f"Foto: {autor} / {nombre} / Wikimedia Commons"
        print(f"::notice::Foto usada: {titulo} | {credito}")
        return destino, credito
    except Exception as e:
        print(f"::warning::No se pudo usar la foto {titulo}: {type(e).__name__} {getattr(e, 'code', '')}")
        return None, None


def lector_fondo(clip, n, desde=0.0, dur=None, cx=0.5):
    """dur (Mui 30/11): segundos de clip real (goles de terceros: 3 s); despues queda congelado el ultimo cuadro."""
    if not clip:
        return None
    lazo = [] if dur else ["-stream_loop", "-1"]
    return subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", *lazo, "-ss", str(desde), *(["-t", str(dur)] if dur else []), "-i", clip, "-an",
         "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,"
                f"crop={W}:{H}:x='min(max(iw*{float(cx)}-{W // 2},0),iw-{W})':y=(ih-{H})/2,fps={FPS}",
         "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE)


def teñir(arr, color):
    """Pasa el clip a los colores del equipo para que el fondo se asocie con el club."""
    lum = arr.mean(axis=2, keepdims=True) / 255.0
    return (lum * np.array(color, np.float32) * 0.85 + lum * 40).clip(0, 255).astype(np.uint8)


MOVIMIENTOS = {"zoom_in", "zoom_out", "paneo_izq", "paneo_der", "subir", "bajar", "quieto"}


def foto_cuadro(foto, t, dur, mov="zoom_in"):
    """Encuadre con movimiento de una foto o dibujo. Mui 17/12 (Cinetic, github.com/Leonxlnx/cinetic): el zoom va en
    escala logaritmica (se siente parejo de principio a fin), los paneos llegan y salen suaves y siempre queda una
    deriva lenta de camara en mano, asi la imagen nunca se ve congelada. El recorte nunca sale de la foto (sin bordes)."""
    p = min(1.0, t / max(dur, .1))
    s_ = p * p * (3 - 2 * p)
    w, h = foto.size
    if mov == "zoom_out":
        z = 1.10 * (1.0 / 1.10) ** p
    elif mov in ("paneo_izq", "paneo_der", "subir", "bajar"):
        z = 1.06 * (1.09 / 1.06) ** p  # el paneo tambien empuja un poco
    elif mov == "quieto":
        z = 1.0 * (1.025 / 1.0) ** p  # "quieto" = casi quieto: un empuje minimo
    else:
        z = 1.0 * (1.10 / 1.0) ** p
    cw, ch = w / z, h / z
    x, y = (w - cw) / 2, (h - ch) / 2
    if mov == "paneo_der":
        x = (w - cw) * s_
    elif mov == "paneo_izq":
        x = (w - cw) * (1 - s_)
    elif mov == "subir":
        y = (h - ch) * (1 - s_)
    elif mov == "bajar":
        y = (h - ch) * s_
    # deriva de camara en mano (dos senos lentos, pocos pixeles), recortada para no salir de la foto
    x = min(max(x + 5 * math.sin(t * 0.9 + 0.7) + 3 * math.sin(t * 2.3), 0), w - cw)
    y = min(max(y + 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 0.4), 0), h - ch)
    return foto.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))


def buscar_cara(im):
    """Centro (fx, fy) de la cara mas grande, en fracciones de la imagen, o None.
    Mui 30/11: las caras nunca pueden quedar tapadas por titulares ni portadas."""
    try:
        import cv2
    except Exception:
        return None
    g = cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2GRAY)
    k = 900 / max(g.shape)
    if k < 1:
        g = cv2.resize(g, None, fx=k, fy=k)
    try:
        det = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
        caras = det.detectMultiScale(g, 1.1, 6, minSize=(max(30, g.shape[1] // 14),) * 2)
    except Exception as e:
        print(f"::warning::No pude buscar la cara ({e}); la foto va centrada", flush=True)
        return None
    if len(caras) == 0:
        return None
    x, y, w, h = max(caras, key=lambda r: r[2] * r[3])
    return ((x + w / 2) / g.shape[1], (y + h / 2) / g.shape[0])


def cargar_foto(ruta, lote, ty=None, foco=None):
    """Recorta la foto a vertical. Si hay cara (foco [fx, fy] del JSON o detectada en fotos reales) y una altura
    destino ty (fraccion de la pantalla), la encuadra para que la cara quede ahi, libre de graficos (Mui 30/11).
    Si la foto no alcanza, rellena con la misma foto desenfocada en vez de hacer zoom. Devuelve (foto, hay_cara)."""
    from PIL import ImageFilter
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(lote)), ruta)).convert("RGB")
    cw, chh = round(W * 1.1), round(H * 1.1)
    if foco is None and ty is not None and not ruta.lower().endswith(".png"):
        foco = buscar_cara(im)  # los dibujos (png) no se adivinan: llevan "foco" en el JSON
    esc = max(cw / im.width, chh / im.height)
    if not (foco and ty is not None):
        im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
        x, y = (im.width - cw) // 2, (im.height - chh) // 2
        return im.crop((x, y, x + cw, y + chh)), False
    fx_, fy_ = min(max(float(foco[0]), 0.0), 1.0), min(max(float(foco[1]), 0.0), 1.0)
    esc *= 1.12  # un poco de aire para poder mover la foto
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    x = min(max(round(fx_ * im.width - cw / 2), 0), im.width - cw)
    y = round(fy_ * im.height - ty * chh)
    lienzo = im.resize((cw, chh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
    lienzo = Image.blend(lienzo, Image.new("RGB", (cw, chh), BG), 0.35)
    lienzo.paste(im.crop((x, max(y, 0), x + cw, min(y + chh, im.height))), (0, max(0, -y)))
    return lienzo, True


_FX = None


def fx():
    """guineo_fx (transiciones, numeros animados, franja, paletas), cargado al usarlo."""
    global _FX
    if _FX is None:
        import importlib.util as iu
        sp = iu.spec_from_file_location("guineo_fx", os.path.join(os.path.dirname(os.path.abspath(__file__)), "guineo_fx.py"))
        _FX = iu.module_from_spec(sp)
        sp.loader.exec_module(_FX)
        _FX.Y, _FX.YT, _FX.YC = Y, YT, YC
    return _FX


LOGO = os.path.join(ROOT, "scripts/guineo/logo-guineo.png")


STICKERS = {"alerta", "pregunta", "flecha", "check", "equis", "confeti"}
# 18/12: confetis de pantalla completa de Guineo Animacion (lottie_fx.py), misma libreria: para festejos en reels
FIESTA = {"confeti_ecuador", "confeti_guineo", "confeti_uruguay"}


def sticker_remotion(pedido, inicio, fin, cap_y, fondo_graf, animado, cifra_rm, portada_rm, primera, hora_y, hora_txt, huecos=()):
    """18/12 (Lottie): sticker animado de la escena, solo donde no tapa nada (regla de Mui del 13/12).
    En el JSON de la escena: "sticker": "alerta" | "pregunta" | "flecha" | "check" | "equis" | "confeti",
    o {"nombre": "flecha", "lado": "izq"}. El confeti va solo en escenas con cifra y sale por detras del numero;
    los demas van en una esquina libre entre la tarjeta y el subtitulo. Si no hay lugar, se omite con aviso."""
    if not pedido:
        return []
    d = pedido if isinstance(pedido, dict) else {"nombre": str(pedido)}
    nombre = str(d.get("nombre", "")).lower()
    if nombre not in STICKERS | FIESTA:
        print(f"::warning::Sticker '{nombre}' no existe (hay: {', '.join(sorted(STICKERS | FIESTA))}); se omite", flush=True)
        return []
    if primera or portada_rm:
        print(f"::warning::Sticker '{nombre}' en la primera escena o en la portada: ahi manda el gancho; se omite", flush=True)
        return []
    t0 = round(inicio + 0.3, 3)
    t1 = round(fin - 0.1, 3)
    if t1 - t0 < 1.0:
        return []
    if nombre in FIESTA:  # cae por toda la pantalla, por detras de tarjetas y textos, 3 s
        return [{"ini": t0, "fin": round(min(t1, t0 + 3.0), 3), "nombre": nombre, "x": 540, "y": 960, "size": 1080, "alto": 1920, "detras": True, "loop": False}]
    if nombre != "confeti":
        t0 = round(inicio + 0.7, 3)  # cuando el titular ya termino de entrar: ni de paso se cruzan
    if nombre == "confeti":
        if not cifra_rm:
            print("::warning::El confeti va solo en escenas con cifra; se omite", flush=True)
            return []
        return [{"ini": t0, "fin": round(min(t1, t0 + 1.6), 3), "nombre": "confeti", "x": 540, "y": (fondo_graf or 1140) - 640, "size": 700, "detras": True}]
    if cifra_rm or animado:
        print(f"::warning::Sticker '{nombre}': la cifra o el grafico animado ocupan el centro; se omite", flush=True)
        return []
    izq = str(d.get("lado", "der")).lower().startswith("i")
    # entre lo que termina el grafico (o la marca de arriba) y el subtitulo; de 220 px, o mas chico si no entra
    techo = (fondo_graf + 12) if fondo_graf else 260
    piso = cap_y - 12
    lado = "izq" if izq else "der"
    # opcion 1: debajo del grafico, en la esquina; opcion 2: al costado de la linea mas corta del titular
    size = min(220, piso - techo)
    x = 40 + size / 2 if izq else W - 40 - size / 2
    y = piso - size / 2
    for x0, x1, a, b, ld in huecos:
        lado_ok = ld == lado or (not isinstance(pedido, dict) or "lado" not in pedido)
        s2 = min(220, x1 - x0, (b - a) * 1.15)
        if lado_ok and s2 > size + 10:
            size, x, y = s2, (x0 + x1) / 2, (a + b) / 2
            izq = ld == "izq"
    if size < 140:
        print(f"::warning::Sticker '{nombre}': no cabe entre el grafico y el subtitulo sin tapar; se omite", flush=True)
        return []
    if hora_y and hora_txt:  # la pildora de la hora va centrada: el sticker no la pisa
        medio = (len(str(hora_txt)) * 40 + 72) / 2
        if abs(hora_y + 55 - y) < 55 + size / 2 and abs(540 - x) < medio + size / 2:
            print(f"::warning::Sticker '{nombre}': chocaria con la hora; se omite", flush=True)
            return []
    return [{"ini": t0, "fin": t1, "nombre": nombre, "x": x, "y": y, "size": size, "voltear": bool(izq and nombre == "flecha")}]


def render_escena(esc, wav_dur, marcas, clip, tag, dest, inicio, total, extra, color, lote, gap=GAP, efectos=None, capa_rm=None):
    """capa_rm: lista; si viene, los subtitulos, la hora, las opciones y el boton los dibuja Remotion (aqui solo se anotan)."""
    efectos = efectos or {}
    dur = wav_dur + gap + extra
    n = round(dur * FPS)
    tmp = dest[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    foto, cara = None, False
    g0 = esc.get("grafico") or {}
    # Mui 30/11: la cara del protagonista nunca bajo los graficos. Portada: ventana del medio;
    # escena con tarjeta: arriba (la tarjeta y el subtitulo bajan); escena limpia: tercio superior (sobre el subtitulo).
    if g0.get("tipo") == "portada":
        ty = 0.50  # 18/12: la cara sube para que el subtitulo (1170) no tape boca ni menton
    elif g0 and g0.get("tipo") not in ANIMADOS and g0.get("tipo") != "ninguno":
        ty = 0.2
    else:
        ty = 0.33
    foco = esc.get("foco")
    if esc.get("foto_commons_categoria") and not esc.get("foto_commons"):
        t = foto_de_categoria(esc["foto_commons_categoria"], esc.get("foto_n", 0))
        if t:
            esc = {**esc, "foto_commons": t}
    if esc.get("foto_commons"):
        ruta, cred = foto_commons(esc["foto_commons"], os.path.dirname(dest))
        if ruta:
            foto, cara = cargar_foto(ruta, lote, ty, foco)
            esc = {**esc, "credito": cred}
    if esc.get("foto"):
        foto, cara = cargar_foto(esc["foto"], lote, ty, foco)
    propio = esc.get("video")
    if propio:
        propio = os.path.join(os.path.dirname(os.path.abspath(lote)), propio)
        if not os.path.exists(propio):
            print(f"::warning::No existe el video propio {esc['video']}, se usa el fondo normal", flush=True)
            propio = None
    mov = esc.get("movimiento", "zoom_in")
    if mov not in MOVIMIENTOS:
        mov = "zoom_in"
    fondo = None if foto else lector_fondo(propio or clip, n, float(esc.get("video_inicio", 0)) if propio else 0.0,
                                           float(esc["video_dur"]) if propio and esc.get("video_dur") else None,
                                           float(esc.get("video_x", 0.5)) if propio else 0.5)
    congelado = None
    credito = None
    if esc.get("credito"):
        credito = Image.new("RGBA", (W, 60), (0, 0, 0, 0))
        ImageDraw.Draw(credito).text((W / 2, 30), esc["credito"], font=B(26), fill=INK, anchor="mm", stroke_width=3, stroke_fill=BG)
    g = esc.get("grafico")
    animado = bool(g) and g.get("tipo") in ANIMADOS
    numero = g.get("valor") if g and g.get("tipo") == "cifra" and esc.get("animar", True) else None
    if numero and (efectos.get("primera") or re.fullmatch(r"(19|20)\d\d", str(numero).strip())):
        numero = None  # el gancho se ve completo desde el fotograma 0 y los años no "cuentan"
    # 17/12 (Cinetic): con la capa Remotion, la portada y la cifra se animan alla; aqui solo el fondo (y los escudos)
    cifra_rm = capa_rm is not None and bool(g) and g.get("tipo") == "cifra"
    portada_rm = capa_rm is not None and bool(g) and g.get("tipo") == "portada"
    # 18/12: el titular (la tarjeta mas usada) tambien lo anima Remotion; aqui solo se mide
    titular_rm = capa_rm is not None and bool(g) and g.get("tipo") in TEXTOS_RM and (g.get("tipo") != "escudo" or escudo_img(g.get("escudo"), 380) is not None)
    # 18/12: marcador y partido (las siguientes mas usadas) tambien entran animados en Remotion
    placa_rm = capa_rm is not None and bool(g) and g.get("tipo") in PLACAS_RM
    medido_rm = titular_rm or placa_rm  # tarjetas que dibuja Remotion pero que aqui se miden
    contar = bool(numero)
    if cifra_rm:
        numero = None
    c, ch = (None if (cifra_rm or medido_rm) else card({**g, "valor": ""} if numero else g)), marca(tag)
    # hasta donde llega de verdad el grafico (para la hora y los stickers): el texto del titular o lo dibujado de la tarjeta
    alto_graf = fondo_texto(g) if titular_rm else fondo_placa(g) if placa_rm else ((c.getbbox() or (0, 0, 0, c.height))[3] if c is not None else (900 if cifra_rm else 0))
    F = fx() if (efectos.get("entrada") or efectos.get("franja") or efectos.get("tono") or numero) else None
    logo = Image.open(LOGO).convert("RGBA") if efectos.get("franja") and os.path.exists(LOGO) else None
    n_tr = 7
    limpio = c is None and not animado and not cifra_rm and not medido_rm  # sin grafico: la imagen se ve con brillo completo
    luz_foto, luz_video = (0.92, 0.9) if limpio else (0.45, 0.5)
    # Con cara y tarjeta: la tarjeta baja 320 px, el subtitulo baja a 1440 y la franja de arriba se ve con luz.
    baja = 320 if (cara and (c is not None or cifra_rm or medido_rm) and not animado) else 0
    cap_y = 1440 if baja else 1170
    luz_mapa = None
    if baja:
        yy = np.linspace(0, 1, H)[:, None, None]
        luz_mapa = np.where(yy < 0.36, 0.95, np.clip(0.95 - (yy - 0.36) * 6, luz_foto, 0.95)).astype(np.float32)
    fuentes = (A(56), B(30), A(70))
    caps = trozos(esc["texto"], marcas, wav_dur)
    portada = portada_layer(g, color, cara, solo_escudos=portada_rm) if g and g.get("tipo") == "portada" else None
    ops = opciones_layer(esc["opciones"]) if esc.get("opciones") else None
    # sin tarjeta abajo: opciones debajo del subtitulo; con la tarjeta bajada (cara arriba), arriba bajo la marca
    # 13/12 (Mui): nada se tapa entre si (textos, tarjetas, horas, opciones, botones); solo el fondo puede quedar debajo.
    ops_y = 1530 if cap_y == 1170 else 275  # arriba: debajo de la marca y su etiqueta (terminan ~245)
    hora_esc = esc.get("hora")
    if hora_esc and g and g.get("tipo") == "partido" and g.get("hora"):
        hora_esc = None  # la tarjeta ya trae la hora en grande: repetirla tapaba el pie (estadio y fecha)
    hora_y = cap_y - 120
    fisico = animado and g.get("tipo") in FISICOS  # 28/12: ocupa la zona de las tarjetas (900 px) como la cifra
    if hora_esc and (c is not None or cifra_rm or medido_rm or fisico):
        fondo_tarjeta = 240 + baja + (c.height if c is not None else (alto_graf if medido_rm else 900)) + 10
        if hora_y < fondo_tarjeta:  # la pildora caeria sobre la tarjeta: va debajo del subtitulo
            hora_y = cap_y + 250 if cap_y + 250 + 130 <= 1690 else None
            if hora_y is None:
                print(f"::warning::Sin lugar para la hora '{hora_esc}' sin tapar la tarjeta; se omite (la tarjeta o el texto deben decirla)", flush=True)
                hora_esc = None
    boton_t0 = max(0.0, dur - 3.0) if efectos.get("boton") else None
    if capa_rm is not None:
        fin_esc = inicio + n / FPS
        stickers = sticker_remotion(esc.get("sticker"), inicio, fin_esc, cap_y, 240 + baja + alto_graf if alto_graf else None,
                                    animado, cifra_rm, portada_rm, efectos.get("primera"), hora_esc and hora_y, hora_esc,
                                    huecos_texto(g, 240 + baja) if titular_rm else ())
        capa_rm.append({
            "subs": subs_remotion(esc["texto"], marcas, wav_dur, inicio, fin_esc, cap_y, efectos.get("primera"), esc.get("resaltar", ())),
            "horas": [{"ini": round(inicio, 3), "fin": round(fin_esc, 3), "y": hora_y, "texto": str(hora_esc).upper()}] if hora_esc else [],
            "opciones": [{"ini": round(inicio, 3), "fin": round(fin_esc, 3), "y": ops_y, "items": [str(o) for o in esc["opciones"]]}] if esc.get("opciones") else [],
            "boton": {"t0": round(inicio + boton_t0, 3), "texto": "SÍGUENOS"} if boton_t0 is not None else None,
            "portadas": [portada_remotion(g, inicio, fin_esc)] if portada_rm else [],
            "cifras": [cifra_remotion(g, inicio, fin_esc, 240 + baja, contar and not efectos.get("primera"), esc["texto"],
                                      marcas, wav_dur, (hora_y if hora_esc and hora_y and hora_y > 240 + baja else cap_y) - 12)] if cifra_rm else [],
            "stickers": stickers,
            "titulares": [texto_remotion(g, inicio, fin_esc, 240 + baja, len(capa_rm), efectos.get("primera"))] if titular_rm else [],
            "placas": [placa_remotion(g, inicio, fin_esc, 240 + baja, efectos.get("primera"))] if placa_rm else [],
        })
        caps, ops, boton_t0 = [], None, None
    capa = {}
    plano = np.full((H, W, 3), BG, np.uint8)
    for f in range(n):
        t = f / FPS
        arr = plano
        if foto:
            arr = (np.asarray(foto_cuadro(foto, t, dur, mov)) * (luz_mapa if luz_mapa is not None else luz_foto)).astype(np.uint8)
        elif fondo:
            raw = fondo.stdout.read(W * H * 3)
            if len(raw) == W * H * 3:
                cuadro = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
                if propio:
                    arr = (cuadro * luz_video).astype(np.uint8)
                else:
                    arr = (teñir(cuadro, color) * 0.55).astype(np.uint8)
                congelado = arr
            elif congelado is not None:  # se acabaron los segundos del clip: fotograma congelado medio gris, tipo cine
                arr = (congelado * 0.45 + congelado.mean(axis=2, keepdims=True) * 0.55).astype(np.uint8)
        im = Image.fromarray(arr).convert("RGBA")
        if portada is not None:
            im.alpha_composite(portada)
        else:
            im.alpha_composite(ch)
        e = 1.0 if efectos.get("primera") else ease(t / 0.4)
        if animado and g.get("tipo") in FISICOS:
            layer = cifras_vivas.capa(g, t, dur, {"acento": Y, "tinta": YT, "claro": YC, "ink": INK, "bg": BG, "color": tuple(color)},
                                      bool(efectos.get("primera")), escudo_img)
        else:
            layer = pizarra.capa(g, t, dur, *fuentes) if animado else c
        if layer is not None:
            if e < 1:
                base = layer
                layer = base.copy()
                layer.putalpha(base.getchannel("A").point(lambda v: int(v * e)))
            im.alpha_composite(layer, (0, 240 + baja + int((1 - e) * 70)))
        if numero:
            nl = F.numero_layer(str(numero), t, size=300 if len(str(numero)) <= 5 else 220)
            im.alpha_composite(nl, (0, 240 + baja + 60 + 210 - nl.height // 2 + int((1 - e) * 70)))
        if caps:
            cur = caps[0][1]
            for ini, txt in caps:
                if t >= ini:
                    cur = txt
            capa.setdefault(cur, caption_layer(cur))
            im.alpha_composite(capa[cur], (0, cap_y))
        if hora_esc and capa_rm is None:
            capa.setdefault("__hora", hora_layer(str(hora_esc).upper()))
            im.alpha_composite(capa["__hora"], (0, hora_y))
        if ops is not None:
            im.alpha_composite(ops, (0, ops_y))
        if boton_t0 is not None:
            bl = boton_layer(t, boton_t0)
            if bl is not None:
                im.alpha_composite(bl, (0, 20))
        if credito:
            im.alpha_composite(credito, (0, H - 90))
        if efectos.get("franja"):
            im.alpha_composite(F.band_layer(inicio + t, efectos["franja"], logo), (0, F.BAND_Y))
        ImageDraw.Draw(im).rectangle([0, H - 14, int(W * min(1, (inicio + t) / total)), H], fill=Y)
        out = im.convert("RGB")
        if efectos.get("tono"):
            out = F.tone(out, efectos["tono"], f)
        if efectos.get("entrada") and f < n_tr:
            out = F.transition(out, efectos["entrada"], 1 - f / n_tr, "in", f)
        p.stdin.write(out.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg fallo al renderizar")
    if fondo:
        fondo.stdout.close()
        fondo.wait()
    os.replace(tmp, dest)
    return n / FPS


def es_auto(esc):
    return str(esc.get("voz", "")).lower() in VOCES or str(esc.get("voz", "")).lower() == "mui"


# 31/12 (Mui eligió "Las 6"): el 26/12 un reel no sonaba en su iPhone porque el audio salía en un solo canal.
# Ahora el mp4 sale en dos canales iguales (pan copia el canal, no baja el volumen como -ac 2).
ESTEREO = "pan=stereo|c0=c0|c1=c0"


def voz_clonada(texto, base, lote):
    """Frase de Mui ya generada por voz_clon.py (Chatterbox). Devuelve None si no esta."""
    import hashlib
    ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voz", "mui-ref.wav")
    h = hashlib.sha1()
    h.update(texto.strip().encode("utf-8"))
    h.update(open(ref, "rb").read() if os.path.exists(ref) else b"")
    h.update(b"ec-v6")  # igual que VERSION en voz_clon.py
    src = os.path.join(os.path.dirname(os.path.abspath(lote)), "audio", "clon", h.hexdigest()[:16] + ".wav")
    if not os.path.exists(src):
        return None
    wav = base + ".wav"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                           # 28/11: -50 dB y fundido de 0,15 s para no comer la ultima silaba (voz cortada).
                           "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                           "afade=t=in:d=0.02,areverse,afade=t=in:d=0.15,areverse,apad=pad_dur=0.12,highpass=f=80,lowpass=f=9000,"
                           "equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.9",
                           "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", wav])
    with wave.open(wav) as w:
        return wav, w.getnframes() / w.getframerate(), []


def voces_reel(reel, pref, lote):
    """Voz de cada escena: tramos de la grabacion humana (Mui o Andrea) y Edge TTS en las escenas con "voz": "andrea"/"luis"."""
    escenas = reel["escenas"]
    humanas = [i for i, e in enumerate(escenas) if not es_auto(e)]
    out = [None] * len(escenas)
    if reel.get("audio") and humanas:
        origen = buscar_audio(os.path.join(os.path.dirname(os.path.abspath(lote)), reel["audio"]))
        if not origen:
            return None
        if all("inicio" in escenas[i] and "fin" in escenas[i] for i in humanas):
            tramos = [(escenas[i]["inicio"], escenas[i]["fin"]) for i in humanas]
        else:
            tramos = repartir(origen, [escenas[i]["texto"] for i in humanas])
        for i, (a, b) in zip(humanas, tramos):
            out[i] = tramo(origen, a, b, f"{pref}_{i}")
    for i, e in enumerate(escenas):
        if out[i] is None and str(e.get("voz", "")).lower() == "mui":
            out[i] = voz_clonada(e.get("dicho", e["texto"]), f"{pref}_{i}", lote)
            if out[i] is None:
                print(f"::warning::Sin voz clonada para: {e['texto'][:40]}... (va con Andrea)", flush=True)
        if out[i] is None:
            out[i] = voz(e.get("dicho", e["texto"]), f"{pref}_{i}", VOCES.get(str(e.get("voz", "")).lower(), reel.get("voz_tts", VOICE)))
    return out


SR = 44100
MUSICA = os.path.join(ROOT, "scripts/guineo/audio/musica.mp3")
HINCHADA = os.path.join(ROOT, "scripts/guineo/audio/hinchada.mp3")


def leer_audio(ruta, n):
    """Decodifica un audio a mono 44.1 kHz en float, repetido o cortado a n muestras."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if not len(a):
        return np.zeros(n, np.float32)
    return np.tile(a, n // len(a) + 1)[:n]


def whoosh(sr=SR, dur=0.45, seed=0):
    """Swoosh grave y suave (sin siseo): ruido limitado a 80-1000 Hz con barrido de tono."""
    rng = np.random.default_rng(seed)
    n = int(sr * dur)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / sr)
    spec[(f < 80) | (f > 1000)] = 0
    ruido = np.fft.irfft(spec, n).astype(np.float32)
    k = np.linspace(0, 1, n)
    env = np.sin(np.pi * k) ** 3
    out = ruido * env
    return (out / (np.abs(out).max() + 1e-6) * 0.6).astype(np.float32)


def golpe(sr=SR, dur=0.6):
    t = np.arange(int(sr * dur)) / sr
    f = 55 + 40 * np.exp(-t * 18)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 6) * 0.8).astype(np.float32)


def latido(sr=SR, dur=0.9):
    t = np.arange(int(sr * dur)) / sr
    def bum(t0):
        tt = np.clip(t - t0, 0, None)
        return np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 22) * (t >= t0)
    return ((bum(0) + 0.7 * bum(0.28)) * 0.7).astype(np.float32)


def pegar(pista, sonido, ini, gan=1.0):
    i = max(0, int(ini * SR))
    j = min(len(pista), i + len(sonido))
    if j > i:
        pista[i:j] += sonido[:j - i] * gan


def hoja_contacto(video, dest, n=12):
    """12 fotogramas en una hoja para revisar textos, cortes y superposiciones."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout.strip() or 0)
    if not dur:
        return
    hoja = Image.new("RGB", (6 * 270, 2 * 480 + 40), BG)
    d = ImageDraw.Draw(hoja)
    for k in range(n):
        t = dur * (k + 0.5) / n if k else 0.0
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                              "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 270 * 480 * 3:
            hoja.paste(Image.frombuffer("RGB", (270, 480), raw), ((k % 6) * 270, (k // 6) * 500 + 20))
        d.text(((k % 6) * 270 + 6, (k // 6) * 500 + 2), f"{t:.1f}s", font=B(16), fill=Y)
    hoja.save(dest, quality=85)


def _lineas_portada(texto, n=3, ancho=15):
    """Parte un titular en hasta 3 líneas cortas para la portada (la primera, la más corta y enorme)."""
    pal, lineas, cur = texto.upper().split(), [], ""
    for w_ in pal:
        lim = 11 if not lineas else ancho
        if cur and len(cur) + 1 + len(w_) > lim and len(lineas) < n - 1:
            lineas.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lineas.append(cur)
    return "|".join(lineas)


def portada_auto(reel):
    """Mui 29/11: TODO reel abre con la portada "Trópico Tipográfico" aunque el agente no la pida.
    Convierte la escena 1 en portada (salvo "portada": false en el reel).
    Mui 28/12 ("Portada SIEMPRE"): antes solo se armaba si la escena 1 era un titular; un reel que abria con
    escudo, cifra, protagonista o marcador salia sin portada. Ahora la portada se arma con los datos de ese grafico
    (texto, escudos, nombre) y se quedan la voz, la foto y el movimiento de la escena. Solo las jugadas animadas
    (tv, pizarra, pixel, retro) quedan como estan: ahi el gancho es la accion, y se avisa."""
    if reel.get("portada") is False or not reel.get("escenas"):
        return
    e0 = reel["escenas"][0]
    g = e0.get("grafico") or {}
    t = g.get("tipo")
    if t == "portada":
        return
    if t in JUGADAS:
        print(f"::warning::Escena 1 es una jugada animada ({t}): no se convierte en portada. "
              "Si el reel debe abrir con portada, pon la jugada en la escena 2 (Portada SIEMPRE, Mui 11/12)", flush=True)
        return
    titulo = reel.get("titulo", "").split(":")[-1].strip()
    sobre = g.get("sobre") or reel.get("etiqueta", "GUINEO · NOTICIAS").split("·")[0].strip()
    extra = {}
    if t == "escudo":
        texto = g.get("texto") or titulo
        if g.get("escudo"):
            extra["escudo"] = g["escudo"]
    elif t == "cifra":  # la cifra sola en la primera linea (la enorme) y la explicacion debajo
        texto = (str(g["valor"]) + "|" + _lineas_portada(str(g["texto"]), n=2)) if g.get("valor") and g.get("texto") else (g.get("valor") or g.get("texto") or titulo)
    elif t == "protagonista":
        texto = g.get("nombre") or titulo
        sobre = g.get("rol") or sobre
        if g.get("dato"):
            extra["pie"] = g["dato"]
    elif t in ("billetes", "racha"):  # 28/12: como la cifra (el grafico animado se ve en otra escena)
        v = (str(g.get("moneda", "$")) if t == "billetes" else "") + str(g.get("valor", "")).lstrip("$€£ ")
        partes = [str(x) for x in (g.get("unidad"), g.get("texto")) if x]
        texto = "|".join([v] + partes) if g.get("valor") and len(partes) == 2 else \
            (v + "|" + _lineas_portada(partes[0], n=2)) if g.get("valor") and partes else (" ".join(partes) or titulo)
    elif t == "barras":
        texto = g.get("texto") or g.get("sobre") or titulo
    elif t in ("marcador", "partido"):
        texto = titulo  # nunca los goles: el resultado se revela al 60-70 % (Mui 22/11)
        eq = [{k: v for k, v in e.items() if k in ("nombre", "escudo")} for e in (g.get("equipos") or [])[:2]]
        if len(eq) == 2:
            extra["equipos"] = eq
    else:  # titular, sin grafico, "ninguno" u otra tarjeta de texto
        texto = g.get("texto") or titulo
    if not texto:
        return
    import datetime
    hoy = (datetime.datetime.utcnow() - datetime.timedelta(hours=5)).strftime("%d.%m.%Y")
    texto = str(texto)
    e0["grafico"] = {"tipo": "portada", "texto": texto if "|" in texto else _lineas_portada(texto), "sobre": sobre, "fecha": hoy, **extra}
    print(f"portada automática ({t or 'sin gráfico'}): {e0['grafico']['texto']}", flush=True)


def variar_recursos(reel):
    """Mui 29/11: los recursos NO se repiten. Aunque el agente se olvide, aquí se corrige solo:
    ninguna transición ni movimiento igual al de la escena anterior, ninguno más de 2 veces por reel
    ("quieto" hasta 3, porque va con gráficos). La elección depende del título, así cada reel del día combina distinto."""
    import zlib
    r = random.Random(zlib.crc32(reel.get("titulo", "").encode()))
    trans = ["flash", "barrido", "zoom", "glitch", "rota"]
    movs = ["zoom_in", "zoom_out", "paneo_izq", "paneo_der", "subir", "bajar"]
    usados_t, usados_m, prev_t, prev_m = {}, {}, None, None
    for i, e in enumerate(reel.get("escenas", [])):
        if i > 0:
            t = e.get("transicion")
            if t not in trans or t == prev_t or usados_t.get(t, 0) >= 2:
                op = [x for x in trans if x != prev_t and usados_t.get(x, 0) < 2] or [x for x in trans if x != prev_t]
                op.sort(key=lambda x: (usados_t.get(x, 0), r.random()))
                if t:
                    print(f"variedad: escena {i + 1} transición {t} → {op[0]}", flush=True)
                t = e["transicion"] = op[0]
            usados_t[t] = usados_t.get(t, 0) + 1; prev_t = t
        m = e.get("movimiento", "zoom_in")
        tope = 3 if m == "quieto" else 2
        if m == prev_m or usados_m.get(m, 0) >= tope:
            op = [x for x in movs if x != prev_m and usados_m.get(x, 0) < 2] or [x for x in movs if x != prev_m]
            op.sort(key=lambda x: (usados_m.get(x, 0), r.random()))
            print(f"variedad: escena {i + 1} movimiento {m} → {op[0]}", flush=True)
            m = e["movimiento"] = op[0]
        usados_m[m] = usados_m.get(m, 0) + 1; prev_m = m


def generar_reel(reel, idx, salida, clips, work, lote):
    portada_auto(reel)
    variar_recursos(reel)
    aplicar_paleta(reel, idx)
    pref = os.path.join(work, f"r{idx}")
    vozes = voces_reel(reel, pref, lote)
    if vozes is None:
        print(f"::notice::Reel {idx:02d} ({reel.get('titulo', '')}): falta la voz {reel['audio']}, se salta", flush=True)
        return False
    gap = GAP if not reel.get("audio") else 0.0
    total = sum(v[1] + gap for v in vozes) + 1.0
    partes, pistas, cortes, inicio = [], [], [], 0.0
    orden = clips[:]
    random.shuffle(orden)
    franja = reel.get("franja") or [reel.get("titulo", "").upper(), reel.get("etiqueta", "")]
    franja = [x for x in franja if x]
    if not any("@" in x for x in franja):
        franja.append("@GUINEOCOMUNICACIONES")  # handle siempre visible (Mui, 22/11)
    trans = ["barrido", "zoom", "glitch", "barrido", "flash", "zoom"]
    n_esc = len(vozes)
    capa_rm = [] if (remotion_activo() and reel.get("remotion", True)) else None
    if capa_rm is None and reel.get("remotion", True):
        print(f"::warning::Reel {idx:02d}: Remotion no esta instalado, sale SIN la capa Remotion (avisar a Mui)", flush=True)
    for i, (esc, (wav, dur, marcas)) in enumerate(zip(reel["escenas"], vozes)):
        extra = 1.0 if i == n_esc - 1 else 0.0
        clip = orden[i % len(orden)] if orden else None
        dest = f"{pref}_{i}.mp4"
        efectos = {
            "entrada": None if i == 0 else esc.get("transicion", "flash" if esc.get("destello") else trans[(i + idx) % len(trans)]),
            "salida": None if i == n_esc - 1 else "fade",
            "primera": i == 0,
            "franja": None if (esc.get("grafico") or {}).get("tipo") in ("cierre", "portada") else franja,
            "tono": esc.get("tono"),
            "boton": i == n_esc - 1 and reel.get("boton", True),
        }
        real = render_escena(esc, dur, marcas, clip, reel["etiqueta"], dest, inicio, total, extra, rgb(reel.get("color", "#2E7D4F")), lote, gap, efectos, capa_rm)
        with wave.open(wav) as w:
            sr = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        m = round(real * sr)
        pistas.append(np.concatenate([a, np.zeros(max(0, m - len(a)), np.int16)])[:m])
        partes.append(dest)
        cortes.append((inicio, esc))
        inicio += real
    capa_png = None
    if capa_rm is not None:
        hx = lambda c: "#%02X%02X%02X" % tuple(c)
        props = {"frames": round(inicio * FPS),
                 "colores": {"acento": hx(Y), "acentoTexto": hx(YT), "acentoClaro": hx(YC), "ink": hx(INK), "oscuro": hx(BG)},
                 "subs": [x for e in capa_rm for x in e["subs"]], "horas": [x for e in capa_rm for x in e["horas"]],
                 "opciones": [x for e in capa_rm for x in e["opciones"]],
                 "boton": next((e["boton"] for e in capa_rm if e["boton"]), None),
                 "portadas": [x for e in capa_rm for x in e.get("portadas", [])],
                 "cifras": [x for e in capa_rm for x in e.get("cifras", [])],
                 "stickers": [x for e in capa_rm for x in e.get("stickers", [])],
                 "titulares": [x for e in capa_rm for x in e.get("titulares", [])],
                 "placas": [x for e in capa_rm for x in e.get("placas", [])]}
        os.makedirs(f"{pref}_rm", exist_ok=True)
        capa_png = render_capa(props, f"{pref}_rm")
        if capa_png is None:  # sin capa: se vuelven a dibujar las escenas con los subtitulos de siempre
            ini2 = 0.0
            for i, (esc, (wav, dur, marcas)) in enumerate(zip(reel["escenas"], vozes)):
                extra = 1.0 if i == n_esc - 1 else 0.0
                clip = orden[i % len(orden)] if orden else None
                efectos = {
                    "entrada": None if i == 0 else esc.get("transicion", "flash" if esc.get("destello") else trans[(i + idx) % len(trans)]),
                    "salida": None if i == n_esc - 1 else "fade", "primera": i == 0,
                    "franja": None if (esc.get("grafico") or {}).get("tipo") in ("cierre", "portada") else franja,
                    "tono": esc.get("tono"), "boton": i == n_esc - 1 and reel.get("boton", True),
                }
                ini2 += render_escena(esc, dur, marcas, clip, reel["etiqueta"], partes[i], ini2, total, extra, rgb(reel.get("color", "#2E7D4F")), lote, gap, efectos)
    lista = f"{pref}.txt"
    with open(lista, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(x)}'\n" for x in partes)
    voz_pista = np.concatenate(pistas).astype(np.float32) / 32768
    if sr != SR:
        voz_pista = np.interp(np.linspace(0, len(voz_pista) - 1, int(len(voz_pista) * SR / sr)), np.arange(len(voz_pista)), voz_pista).astype(np.float32)
    n = len(voz_pista)
    fx = np.zeros(n, np.float32)
    if reel.get("musica", True) and os.path.exists(MUSICA):
        mus = leer_audio(MUSICA, n)
        env = np.ones(n, np.float32)
        fin = min(n, int(1.5 * SR))
        env[-fin:] = np.linspace(1, 0, fin)
        env[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
        fx += mus * env * float(reel.get("volumen_musica", 0.15))
    if capa_png:  # 17/12: cada ficha de una enumeracion cae con su sonido (regla de Mui), sintetizado aqui
        for cf in props.get("cifras", []):
            for fi in cf.get("fichas", []):
                pegar(fx, whoosh(dur=0.28, seed=int(fi["t"] * 100)), fi["t"] - 0.05, 0.10)
                pegar(fx, golpe(dur=0.35), fi["t"] + 0.22, 0.35)
    for k, (t0, esc) in enumerate(cortes):
        if k:
            pegar(fx, whoosh(seed=k), t0 - 0.22, 0.12)
        gk = esc.get("grafico") or {}
        if gk.get("tipo") in FISICOS:  # 28/12: cada fajo, hoja tachada o barra que llega suena (golpe suave)
            dur_k = (cortes[k + 1][0] if k + 1 < len(cortes) else inicio) - t0
            for tt in cifras_vivas.golpes(gk, dur_k):
                if gk["tipo"] == "racha":
                    pegar(fx, whoosh(dur=0.16, seed=int(tt * 100)), t0 + tt - 0.2, 0.07)
                pegar(fx, golpe(dur=0.3), t0 + tt, 0.28)
        if esc.get("destello"):
            pegar(fx, golpe(), t0, 0.6)
        if esc.get("suspenso"):
            pegar(fx, latido(), t0, 0.5)
        if esc.get("hinchada") and os.path.exists(HINCHADA):
            pegar(fx, leer_audio(HINCHADA, int(3 * SR)) * np.linspace(1, 0, int(3 * SR)), t0, 0.15)
    mezcla = voz_pista + fx
    cola = min(n, int(0.6 * SR))
    mezcla[-cola:] *= np.linspace(1, 0, cola)
    mezcla = np.clip(mezcla, -1, 1)
    mix = f"{pref}_mix.wav"
    with wave.open(mix, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    out = os.path.join(salida, f"reel-{idx:02d}.mp4")
    if capa_png:  # la capa Remotion va encima del reel ya armado (una sola recodificacion)
        t0 = time.time()
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", mix,
                               "-framerate", str(FPS), "-pattern_type", "glob", "-i", capa_png,
                               "-filter_complex", "[0:v][2:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]",
                               "-map", "[v]", "-map", "1:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11," + ESTEREO,
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                               "-shortest", "-movflags", "+faststart", out])
        print(f"::notice::Montaje de la capa Remotion: {round(time.time() - t0, 1)} s", flush=True)
    else:
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", mix,
                               "-af", "loudnorm=I=-14:TP=-1.5:LRA=11," + ESTEREO, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                               "-shortest", "-movflags", "+faststart", out])
    try:
        hoja_contacto(out, os.path.join(salida, f"contacto-{idx:02d}.jpg"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", out, "-frames:v", "1", "-q:v", "2",
                        os.path.join(salida, f"portada-{idx:02d}.jpg")])
    except Exception as e:
        print(f"::warning::Sin hoja de contacto/portada para reel-{idx:02d}: {e}")
    if not 29 <= inicio <= 46:
        print(f"::warning::reel-{idx:02d} dura {round(inicio, 1)} s (noticias 30-40 s; animación/rebobina 40-45 s, Mui 07/12)")
    print(f"::notice::Listo reel-{idx:02d} ({reel.get('titulo', '')}): {round(inicio, 1)} s", flush=True)
    return True


def main(lote, salida):
    os.makedirs(salida, exist_ok=True)
    reels = json.load(open(lote, encoding="utf-8"))
    with tempfile.TemporaryDirectory() as work:
        clips = None
        hechos = 0
        for i, r in enumerate(reels, 1):
            if r.get("audio") and any(not es_auto(e) for e in r["escenas"]) and not buscar_audio(os.path.join(os.path.dirname(os.path.abspath(lote)), r["audio"])):
                print(f"::notice::Reel {i:02d} ({r.get('titulo', '')}): falta la voz {r['audio']}, se salta", flush=True)
                continue
            if clips is None:
                clips = fondos(os.environ.get("PIXABAY_API_KEY", "").strip(), work)
            hechos += bool(generar_reel(r, i, salida, clips, work, lote))
        print(f"::notice::Reels generados: {hechos} de {len(reels)}", flush=True)


if __name__ == "__main__":
    try:
        main(sys.argv[1], sys.argv[2])
    except Exception as e:
        traceback.print_exc()
        donde = traceback.extract_tb(e.__traceback__)[-1]
        msg = f"{type(e).__name__}: {e} ({os.path.basename(donde.filename)}:{donde.lineno} {donde.name})"
        print("::error::" + msg.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A"), flush=True)
        sys.exit(1)
