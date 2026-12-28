"""Cifras visibles (Mui, 28/12/2026, manual de ganchos: "las ideas abstractas se hacen visibles").

Tres graficos animados para que una cifra se VEA en vez de solo leerse:
  · "billetes"   montos de plata: fajos que caen y se apilan mientras el contador sube.
  · "racha"      rachas (sin ganar, invicto, sin goles): hojas de calendario que se tachan de a una.
  · "barras"     comparaciones (presupuestos, goles, puntos): barras que crecen con su numero corriendo.

generar.py llama a capa(c, t, dur, pal, ...) en cada cuadro de la escena; devuelve una capa RGBA de 1080x900
que se pega en y=240 (la misma zona de las demas tarjetas, sin tapar el subtitulo de y=1170).
golpes(c, dur) devuelve los segundos (desde el inicio de la escena) en que algo aterriza, para el sonido.
La primera escena (gancho) se ve completa desde el cuadro 0; despues del armado siempre queda algo en
movimiento (billetes sueltos, pulso de la ultima hoja, brillo en la barra destacada) para no tener la misma
pantalla quieta mas de 2,5 s. Formato del JSON: PROMPT-JSON-REEL.md y RECURSOS.md ("Cifras visibles").
"""
import math
import os
import random
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, LH = 1080, 900
TIPOS = {"billetes", "racha", "barras"}

_F = {}


def A(s):
    k = ("A", s)
    if k not in _F:
        _F[k] = ImageFont.truetype(os.path.join(ROOT, "scripts/guineo/fonts/Anton.ttf"), s)
    return _F[k]


def B(s):
    k = ("B", s)
    if k not in _F:
        _F[k] = ImageFont.truetype(os.path.join(ROOT, "resource/fonts/BeVietnamPro-Bold.ttf"), s)
    return _F[k]


def _rgb(h, por_defecto=(246, 201, 14)):
    try:
        h = str(h).strip()
        return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    except Exception:
        return por_defecto


def _lum(c):
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def _cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def _out(x):  # ease out cubic
    x = _cl(x)
    return 1 - (1 - x) ** 3


def _in(x):
    x = _cl(x)
    return x * x


def _pop(x):  # 0 -> 1 con un rebote chico (para golpes de cifra)
    x = _cl(x)
    return 1 + 0.18 * math.sin(x * math.pi) * (1 - x)


# ---------- numeros en cifras al estilo de Ecuador (Mui 12/12): miles con punto, decimales con coma ----------
def numero(v):
    """'8' -> (8.0, 0) · '1,5' -> (1.5, 1) · '1.200' -> (1200.0, 0) · '2.500.000' -> (2500000.0, 0). None si no es numero."""
    s = str(v).strip().replace(" ", "").lstrip("$€£")  # si el agente pone "$8", igual cuenta (revisar_lote avisa)
    if not s:
        return None
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        return float(s.replace(".", "")), 0
    m = re.fullmatch(r"(\d+)(?:,(\d+))?", s)
    if not m:
        return None
    dec = len(m.group(2) or "")
    return float(m.group(1) + ("." + m.group(2) if dec else "")), dec


def formato(x, dec):
    if dec:
        ent, fr = f"{x:.{dec}f}".split(".")
    else:
        ent, fr = str(int(round(x))), ""
    ent = f"{int(ent):,}".replace(",", ".")
    return ent + ("," + fr if fr else "")


def _fit(d, texto, maxw, sizes, F):
    for s in sizes:
        f = F(s)
        if d.textlength(texto, font=f) <= maxw:
            return f
    return F(sizes[-1])


def _pildora(d, texto, y, acento, tinta):
    if not texto:
        return 0
    f = B(36)
    w = d.textlength(texto, font=f) + 50
    d.rectangle([(W - w) / 2, y, (W + w) / 2, y + 64], fill=acento)
    d.text((W / 2, y + 32), texto, font=f, fill=tinta, anchor="mm")
    return 64


def _fuente(d, c, ink, bg):
    if c.get("fuente"):
        d.text((W - 70, LH - 18), "Datos: " + str(c["fuente"]), font=B(24), fill=ink, anchor="rm", stroke_width=3, stroke_fill=bg)


def _ventana(c, dur, n_items):
    """Desde cuando y hasta cuando se arma el grafico (segundos de la escena)."""
    t0 = 0.25
    fin = _cl(0.6 * dur, t0 + 1.0, t0 + 2.4)
    return t0, fin - t0


# ======================================================== BILLETES ========================================================
_SPR = {}


def _fajo(w=186, h=56):
    """Fajo de billetes visto de costado: canto verde con lineas de cada billete y la faja de papel al medio."""
    k = ("fajo", w, h)
    if k in _SPR:
        return _SPR[k]
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([8, 12, w + 8, h + 12], 8, fill=(0, 0, 0, 120))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im)
    x0, y0 = 4, 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 7, fill=(46, 128, 72), outline=(20, 70, 38), width=3)
    for k_ in range(1, 9):  # cantos de los billetes
        yy = y0 + 4 + k_ * (h - 8) / 9
        d.line([x0 + 6, yy, x0 + w - 6, yy], fill=(120, 190, 120) if k_ % 2 else (30, 95, 52), width=2)
    d.rectangle([x0, y0 + 3, x0 + w, y0 + 9], fill=(150, 210, 140))  # el billete de arriba, mas claro
    bx = x0 + w / 2
    d.rectangle([bx - 22, y0, bx + 22, y0 + h], fill=(236, 222, 176), outline=(150, 128, 70), width=2)  # faja
    d.text((bx, y0 + h / 2 + 1), "$", font=A(34), fill=(40, 110, 62), anchor="mm")
    _SPR[k] = im
    return im


def _billete(angulo):
    """Billete suelto (cae despues del armado para que la escena no quede quieta)."""
    k = ("bill", int(angulo) // 6)
    if k in _SPR:
        return _SPR[k]
    im = Image.new("RGBA", (96, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, 94, 48], 5, fill=(126, 196, 118), outline=(40, 110, 62), width=3)
    d.ellipse([34, 9, 62, 41], outline=(40, 110, 62), width=3)
    d.text((48, 26), "$", font=A(24), fill=(40, 110, 62), anchor="mm")
    im = im.rotate((int(angulo) // 6) * 6, expand=True, resample=Image.BICUBIC)
    _SPR[k] = im
    return im


def _filas_piramide(n):
    filas, ancho = [], 5 if n <= 15 else 6
    while n > 0:
        k = min(ancho, n)
        filas.append(k)
        n -= k
        ancho = max(1, ancho - 1)
    return filas  # de abajo hacia arriba


TECHO_PILA = 470  # debajo de cifra, unidad y texto


def _slots_billetes(n):
    filas = _filas_piramide(n)
    fw, fh = 186, 56
    paso_x, paso_y = 200, 60
    base = 832
    slots = []
    for r, k in enumerate(filas):
        x_ini = W / 2 - (k - 1) * paso_x / 2
        for j in range(k):
            slots.append((x_ini + j * paso_x - fw / 2, base - (r + 1) * paso_y))
    return slots


def _tiempos(n, t0, larga):
    return [t0 + larga * (i + 1) / n for i in range(n)]


def billetes(c, t, dur, pal, primera):
    im = Image.new("RGBA", (W, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, bg, claro = pal["ink"], pal["bg"], pal["claro"]
    top = _pildora(d, (c.get("sobre") or "").upper(), 0, pal["acento"], pal["tinta"])
    n = int(_cl(int(c.get("fajos", 15)), 3, 21))
    slots = _slots_billetes(n)
    t0, larga = _ventana(c, dur, n)
    caidas = _tiempos(n, t0, larga)
    if primera:
        caidas = [-1.0] * n
    # pila: cada fajo cae 420 px en 0,22 s y se aplasta un instante al aterrizar
    spr = _fajo()
    for (x, y), tc in zip(slots, caidas):
        if t < tc - 0.22:
            continue
        k = _cl((t - (tc - 0.22)) / 0.22)
        dy = -min(420, y - TECHO_PILA) * (1 - _in(k))  # cae desde debajo del texto: nunca pasa por encima del contador
        s = spr
        if 0 <= t - tc < 0.07:
            s = spr.resize((spr.width + 8, int(spr.height * 0.86)))
            dy += spr.height * 0.14
        im.alpha_composite(s, (int(x - 4), int(y + dy)))
    # contador: sube con la pila (mismo ritmo que los fajos), golpe al llegar
    val = numero(c.get("valor", ""))
    mon = str(c.get("moneda", "$"))
    if val is None:
        txt, escala = mon + str(c.get("valor", "")), 1.0
    else:
        p = 1.0 if primera else _out((t - t0) / larga)
        txt = mon + formato(val[0] * p, val[1])
        escala = 1.0 if primera else _pop((t - (t0 + larga)) / 0.35) if t >= t0 + larga else 1.0
    f = _fit(d, mon + formato(val[0], val[1]) if val else txt, 900, [210, 190, 170, 150, 130], A)
    capa_num = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    ImageDraw.Draw(capa_num).text((W / 2, 130), txt, font=f, fill=claro, anchor="mm", stroke_width=6, stroke_fill=bg)
    if escala != 1.0:
        cw, ch = int(W * escala), int(260 * escala)
        capa_num = capa_num.resize((cw, ch), Image.BICUBIC)
        im.alpha_composite(capa_num, (int((W - cw) / 2), int(top + 20 + (260 - ch) / 2)))
    else:
        im.alpha_composite(capa_num, (0, top + 20))
    y = top + 20 + 250
    if c.get("unidad"):
        fu = _fit(d, str(c["unidad"]).upper(), 900, [84, 74, 64, 56], A)
        d.text((W / 2, y + 20), str(c["unidad"]).upper(), font=fu, fill=ink, anchor="mm", stroke_width=5, stroke_fill=bg)
        y += 74
    if c.get("texto"):
        ft = _fit(d, str(c["texto"]).upper(), 940, [42, 38, 34, 30], B)
        d.text((W / 2, y + 18), str(c["texto"]).upper(), font=ft, fill=claro, anchor="mm", stroke_width=4, stroke_fill=bg)
    # despues del armado: billetes sueltos que caen por los pasillos de los costados, entre el texto y la pila
    # (la pantalla nunca queda quieta y no tapan nada: ni el contador, ni el texto, ni los fajos)
    fin = 0.0 if primera else t0 + larga
    if t > fin + 0.1:
        for k_, (x, per, des) in enumerate(((80, 1.7, 0.0), (W - 80, 2.1, 0.45), (95, 1.9, 0.7), (W - 95, 1.6, 0.2))):
            fase = ((t - fin) / per + des) % 1.0
            yy = TECHO_PILA + 20 + fase * 200
            b = _billete(math.sin((t + k_) * 3.1) * 30 + 60)
            a = b.copy()
            a.putalpha(a.getchannel("A").point(lambda v, q=fase: int(v * min(1, q * 5, (1 - q) * 4))))
            im.alpha_composite(a, (int(x + math.sin(t * 2.4 + k_) * 12 - a.width / 2), int(yy - a.height / 2)))
    _fuente(d, c, ink, bg)
    return im


# ========================================================= RACHA ==========================================================
def _hoja(w, h, etiqueta, cuerpo, acento, tinta):
    k = ("hoja", w, h, etiqueta, cuerpo, acento, tinta)
    if k in _SPR:
        return _SPR[k]
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([6, 9, w + 6, h + 9], 12, fill=(0, 0, 0, 140))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, w + 2, h + 2], 12, fill=(243, 240, 230))
    tira = int(h * 0.3)
    d.rounded_rectangle([2, 2, w + 2, tira + 2], 12, fill=acento)
    d.rectangle([2, tira - 10, w + 2, tira + 2], fill=acento)
    for cx in (w * 0.2, w * 0.8):  # argollas del calendario, en las esquinas (no pisan la etiqueta)
        d.ellipse([cx - 6, 6, cx + 6, 18], fill=(30, 30, 30))
    fe = _fit(d, etiqueta, w * 0.56, [int(tira * 0.42), int(tira * 0.36), int(tira * 0.3), int(tira * 0.26)], B)
    d.text((w / 2 + 2, tira * 0.62 + 2), etiqueta, font=fe, fill=tinta, anchor="mm")
    fc = _fit(d, cuerpo, w - 20, [int(h * 0.5), int(h * 0.42), int(h * 0.34), int(h * 0.28)], A)
    d.text((w / 2 + 2, tira + (h - tira) / 2 + 2), cuerpo, font=fc, fill=(40, 40, 40), anchor="mm")
    _SPR[k] = im
    return im


def _trazo(d, a, b, p, color, ancho):
    if p <= 0:
        return
    x = a[0] + (b[0] - a[0]) * p
    y = a[1] + (b[1] - a[1]) * p
    d.line([a, (x, y)], fill=color, width=ancho)
    r = ancho / 2
    d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=color)
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def racha(c, t, dur, pal, primera):
    im = Image.new("RGBA", (W, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, bg, claro = pal["ink"], pal["bg"], pal["claro"]
    top = _pildora(d, (c.get("sobre") or "").upper(), 0, pal["acento"], pal["tinta"])
    val = numero(c.get("valor", "")) or (0, 0)
    n = int(_cl(int(val[0]), 1, 30))
    if int(val[0]) > 30:
        print(f"::warning::racha de {int(val[0])}: se dibujan 30 hojas (el contador sí dice {int(val[0])})", flush=True)
    check = str(c.get("simbolo", "x")).lower().startswith(("c", "v", "✓"))
    color_marca = (47, 168, 79) if check else (226, 38, 46)
    marcas = [str(x).upper() for x in (c.get("marcas") or [])]
    etiquetas = [str(x).upper() for x in (c.get("fechas") or [])]
    # contador arriba: numero enorme + texto
    t0, larga = _ventana(c, dur, n)
    tiempos = [-1.0] * n if primera else _tiempos(n, t0, larga)
    hechas = sum(1 for tc in tiempos if t >= tc)
    cuenta = int(val[0]) if hechas >= n else hechas
    ult = max([tc for tc in tiempos if t >= tc], default=-9)
    esc = 1.0 if primera else _pop((t - ult) / 0.25) if t - ult < 0.25 else 1.0
    fn = A(int(230 * esc))
    d.text((W / 2, top + 140), str(cuenta), font=fn, fill=claro, anchor="mm", stroke_width=6, stroke_fill=bg)
    y_txt = top + 290
    if c.get("texto"):
        ft = _fit(d, str(c["texto"]).upper(), 940, [78, 68, 60, 52, 46], A)
        d.text((W / 2, y_txt), str(c["texto"]).upper(), font=ft, fill=ink, anchor="mm", stroke_width=5, stroke_fill=bg)
    # rejilla de hojas
    cols = 5 if n <= 15 else 6
    filas = math.ceil(n / cols)
    y0, y1, x0, x1 = top + 360, LH - (44 if c.get("fuente") else 14), 60, W - 60
    gap = 16
    w = min((x1 - x0 - gap * (cols - 1)) / cols, 170)
    h = min((y1 - y0 - gap * (filas - 1)) / filas, w * 1.12)
    w = min(w, h / 0.95)
    tot_w = cols * w + (cols - 1) * gap
    tot_h = filas * h + (filas - 1) * gap
    ox, oy = (W - tot_w) / 2, y0 + (y1 - y0 - tot_h) / 2
    for i in range(n):
        r_, k = divmod(i, cols)
        en_fila = min(cols, n - r_ * cols)
        dx = (cols - en_fila) * (w + gap) / 2  # la ultima fila incompleta va centrada
        x = ox + dx + k * (w + gap)
        y = oy + r_ * (h + gap)
        et = etiquetas[i] if i < len(etiquetas) else f"FECHA {i + 1}" if c.get("numerar", True) else ""
        cu = marcas[i] if i < len(marcas) else str(i + 1)
        hoja = _hoja(int(w), int(h), et, cu, pal["acento"], pal["tinta"])
        # la hoja aparece (cae) un poco antes de que la tachen
        ap = 1.0 if primera else _out((t - (tiempos[i] - 0.35)) / 0.2)
        if ap <= 0:
            continue
        hh = hoja
        if ap < 1:
            hh = hoja.copy()
            hh.putalpha(hh.getchannel("A").point(lambda v, a=ap: int(v * a)))
        im.alpha_composite(hh, (int(x), int(y - (1 - ap) * 40)))
        p = 1.0 if primera else _cl((t - tiempos[i] + 0.24) / 0.24)
        if p > 0:
            pad = w * 0.16
            gr = max(8, int(w * 0.09))
            yt = y + h * 0.3 + gr  # la marca va en el cuerpo: la etiqueta (fecha) sigue leyendose
            if check:
                a, m, b = (x + pad, yt + (h - (yt - y)) * 0.45), (x + w * 0.42, y + h - pad * 0.8), (x + w - pad, yt)
                _trazo(d, a, m, _cl(p * 2), color_marca, gr)
                _trazo(d, m, b, _cl(p * 2 - 1), color_marca, gr)
            else:
                _trazo(d, (x + pad, yt), (x + w - pad, y + h - pad * 0.8), _cl(p * 2), color_marca, gr)
                _trazo(d, (x + w - pad, yt), (x + pad, y + h - pad * 0.8), _cl(p * 2 - 1), color_marca, gr)
    # despues del armado: la ultima hoja late (borde del color de la marca)
    if hechas >= n:
        i = n - 1
        r_, k = divmod(i, cols)
        en_fila = min(cols, n - r_ * cols)
        x = ox + (cols - en_fila) * (w + gap) / 2 + k * (w + gap)
        y = oy + r_ * (h + gap)
        lat = 0.5 + 0.5 * math.sin(t * 6)
        d.rounded_rectangle([x - 4, y - 4, x + w + 6, y + h + 6], 14, outline=color_marca + (int(110 + 145 * lat),), width=5)
    _fuente(d, c, ink, bg)
    return im


# ========================================================= BARRAS =========================================================
def barras(c, t, dur, pal, primera, escudo_fn=None):
    im = Image.new("RGBA", (W, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, bg, claro = pal["ink"], pal["bg"], pal["claro"]
    top = _pildora(d, (c.get("sobre") or "").upper(), 0, pal["acento"], pal["tinta"])
    y = top + 12
    if c.get("texto"):
        ft = _fit(d, str(c["texto"]).upper(), 940, [44, 40, 36, 32], B)
        d.text((W / 2, y + 30), str(c["texto"]).upper(), font=ft, fill=ink, anchor="mm", stroke_width=4, stroke_fill=bg)
        y += 66
    filas = [f for f in (c.get("filas") or []) if isinstance(f, dict) and numero(f.get("valor", "")) is not None][:5]
    if not filas:
        return im
    vals = [numero(f["valor"]) for f in filas]
    vmax = max(v[0] for v in vals) or 1.0
    destacar = str(c.get("destacar", "")).lower()
    i_dest = next((i for i, f in enumerate(filas) if destacar and destacar in str(f.get("nombre", "")).lower()), None)
    if i_dest is None:
        i_dest = max(range(len(filas)), key=lambda i: vals[i][0])
    # escudos: de todas las filas o de ninguna (regla de Mui 17/11)
    escs = []
    if escudo_fn and any(f.get("escudo") for f in filas):
        escs = [escudo_fn(f.get("escudo"), 112) if f.get("escudo") else None for f in filas]
        if any(e is None for e in escs):
            print("::warning::barras: falta el escudo de alguna fila; salen SIN escudos (regla de Mui)", flush=True)
            escs = []
    mon = str(c.get("moneda", ""))
    suf = str(c.get("sufijo", ""))
    piso = LH - (48 if c.get("fuente") else 18)
    alto = min(170, (piso - y) / len(filas))
    x_bar = 190 if escs else 70
    t0, larga = _ventana(c, dur, len(filas))
    fv = A(62)
    ancho_val = max(d.textlength(mon + formato(v[0], v[1]) + suf, font=fv) for v in vals) + 30
    x_max = W - 60 - ancho_val
    for i, (f, v) in enumerate(zip(filas, vals)):
        yc = y + i * alto + alto / 2
        ini = t0 + i * larga * 0.22
        p = 1.0 if primera else _out((t - ini) / (larga * 0.7))
        col = _rgb(f.get("color"), pal["color"])
        if escs:
            e = escs[i]
            s = 0.6 + 0.4 * (1.0 if primera else _out((t - ini + 0.1) / 0.25))
            ee = e.resize((max(1, int(e.width * s)), max(1, int(e.height * s))), Image.LANCZOS) if s != 1 else e
            im.alpha_composite(ee, (int(115 - ee.width / 2), int(yc - ee.height / 2 + 12)))
        nom = str(f.get("nombre", "")).upper()
        fnom = _fit(d, nom, x_max - x_bar, [40, 36, 32, 28], B)
        d.text((x_bar, yc - 22), nom, font=fnom, fill=ink, anchor="ls", stroke_width=4, stroke_fill=bg)
        grosor = 50
        largo = (x_max - x_bar) * (v[0] / vmax) * p
        yb = yc + 4
        d.rounded_rectangle([x_bar, yb, x_max, yb + grosor], grosor // 2, fill=(40, 46, 43, 200))  # riel
        if largo > 4:
            borde = (235, 235, 225) if _lum(col) < 0.18 else None
            d.rounded_rectangle([x_bar, yb, x_bar + max(grosor, largo), yb + grosor], grosor // 2, fill=col,
                                outline=borde, width=3 if borde else 0)
            if i == i_dest and (primera or p >= 1):  # brillo que pasa por la barra destacada (movimiento continuo)
                fase = ((t - (0 if primera else ini + larga * 0.7)) / 1.6) % 1.0
                bx = x_bar + fase * (largo + 120) - 60
                brillo = Image.new("RGBA", (W, LH), (0, 0, 0, 0))
                ImageDraw.Draw(brillo).polygon([(bx - 26, yb), (bx + 6, yb), (bx + 26, yb + grosor), (bx - 6, yb + grosor)], fill=(255, 255, 255, 120))
                mask = Image.new("L", (W, LH), 0)
                ImageDraw.Draw(mask).rounded_rectangle([x_bar, yb, x_bar + max(grosor, largo), yb + grosor], grosor // 2, fill=255)
                brillo.putalpha(Image.composite(brillo.getchannel("A"), Image.new("L", (W, LH), 0), mask))
                im.alpha_composite(brillo)
        if p <= 0.02:
            continue  # el numero aparece cuando su barra arranca (no "$0" esperando)
        txt = mon + formato(v[0] * p, v[1]) + suf
        dest = i == i_dest
        d.text((x_bar + max(grosor, largo) + 18, yb + grosor / 2), txt, font=A(70) if dest else fv,
               fill=claro if dest else ink, anchor="lm", stroke_width=4, stroke_fill=bg)
    _fuente(d, c, ink, bg)
    return im


# ======================================================= ENTRADA =========================================================
def capa(c, t, dur, pal, primera=False, escudo_fn=None):
    """pal: {"acento", "tinta", "claro", "ink", "bg", "color"} (tuplas RGB) con la paleta del reel."""
    tipo = c.get("tipo")
    if tipo == "billetes":
        return billetes(c, t, dur, pal, primera)
    if tipo == "racha":
        return racha(c, t, dur, pal, primera)
    if tipo == "barras":
        return barras(c, t, dur, pal, primera, escudo_fn)
    raise ValueError(f"cifras_vivas: tipo desconocido {tipo}")


def golpes(c, dur):
    """Segundos (desde el inicio de la escena) en que algo aterriza: el generador pone ahi un golpe suave."""
    tipo = c.get("tipo")
    if tipo == "billetes":
        n = int(_cl(int(c.get("fajos", 15)), 3, 21))
        t0, larga = _ventana(c, dur, n)
        ts = _tiempos(n, t0, larga)
        return [x for i, x in enumerate(ts) if i % 3 == 2 or i == n - 1]
    if tipo == "racha":
        val = numero(c.get("valor", "")) or (0, 0)
        n = int(_cl(int(val[0]), 1, 30))
        t0, larga = _ventana(c, dur, n)
        ts = _tiempos(n, t0, larga)
        return ts if n <= 12 else [x for i, x in enumerate(ts) if i % 2 == 1 or i == n - 1]
    if tipo == "barras":
        k = len([f for f in (c.get("filas") or []) if isinstance(f, dict)][:5])
        t0, larga = _ventana(c, dur, k)
        return [t0 + i * larga * 0.22 + larga * 0.7 for i in range(k)]
    return []
