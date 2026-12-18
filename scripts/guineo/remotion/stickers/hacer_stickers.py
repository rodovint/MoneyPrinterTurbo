"""Stickers animados de Guineo en formato Lottie (18/12, pedido de Mui: sumar Lottie a los reels).

Son dibujos PROPIOS de Guineo hechos con codigo (sin licencias de terceros ni creditos que cuidar).
Cada sticker se guarda en remotion/public/lottie/<nombre>.json y la capa Remotion lo dibuja con @remotion/lottie.

Colores: el sticker se dibuja con dos colores "comodin" que la capa cambia por los del club del reel:
  ACENTO (magenta puro) -> color del club;  CLARO (cian puro) -> el tono claro del club.
La tinta (#F8F6EE) y el contorno oscuro (#0D1411) son los de siempre de Guineo.

Uso:  python3 hacer_stickers.py            (rehace todos los .json)
      python3 hacer_stickers.py --vista    (ademas arma una hoja de muestra PNG con rlottie, si esta instalado)
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "public", "lottie")
W = H = 400
FR = 30
ACENTO = [1, 0, 1, 1]
CLARO = [0, 1, 1, 1]
INK = [0.973, 0.965, 0.933, 1]
OSCURO = [0.051, 0.078, 0.067, 1]


# ---------- ayudas del formato Lottie ----------
def fijo(v):
    return {"a": 0, "k": v}


def anim(claves, dims=None):
    """claves: [(cuadro, valor), ...]. Curva suave de salida rapida (ease-out) en cada tramo."""
    k = []
    for n, (t, v) in enumerate(claves):
        v = v if isinstance(v, list) else [v]
        d = len(v) if dims is None else dims
        c = {"t": t, "s": v}
        if n < len(claves) - 1:
            c["o"] = {"x": [0.2] * d, "y": [0.0] * d}
            c["i"] = {"x": [0.3] * d, "y": [1.0] * d}
        k.append(c)
    return {"a": 1, "k": k}


def tr(p=(0, 0), a=(0, 0), s=(100, 100), r=0, o=100):
    return {"ty": "tr", "p": p if isinstance(p, dict) else fijo(list(p)), "a": fijo(list(a)),
            "s": s if isinstance(s, dict) else fijo(list(s)), "r": r if isinstance(r, dict) else fijo(r),
            "o": o if isinstance(o, dict) else fijo(o), "sk": fijo(0), "sa": fijo(0)}


def trazo(color, ancho, o=100):
    return {"ty": "st", "c": fijo(color), "o": fijo(o) if not isinstance(o, dict) else o, "w": fijo(ancho), "lc": 2, "lj": 2, "ml": 4}


def relleno(color, o=100):
    return {"ty": "fl", "c": fijo(color), "o": fijo(o) if not isinstance(o, dict) else o, "r": 1}


def camino(puntos, cerrado=False, curvas=None):
    """puntos: [(x, y)...]; curvas: [(entrada, salida)...] relativas a cada punto (opcional)."""
    n = len(puntos)
    cur = curvas or [((0, 0), (0, 0))] * n
    return {"ty": "sh", "ks": fijo({"i": [list(c[0]) for c in cur], "o": [list(c[1]) for c in cur],
                                   "v": [list(p) for p in puntos], "c": cerrado})}


def elipse(d, p=(0, 0)):
    return {"ty": "el", "p": fijo(list(p)), "s": fijo([d, d]) if not isinstance(d, dict) else d}


def rect(w, h, r=0, p=(0, 0)):
    return {"ty": "rc", "p": fijo(list(p)), "s": fijo([w, h]), "r": fijo(r)}


def recorte(e, s=None):
    return {"ty": "tm", "s": s or fijo(0), "e": e, "o": fijo(0), "m": 1}


def grupo(items, t=None, nombre="g"):
    return {"ty": "gr", "nm": nombre, "it": items + [t or tr()]}


def capa(nombre, formas, op, p=(W / 2, H / 2), s=None, r=None, o=None, ip=0, ind=1):
    ks = {"o": o or fijo(100), "r": r or fijo(0), "p": p if isinstance(p, dict) else fijo([p[0], p[1], 0]),
          "a": fijo([0, 0, 0]), "s": s or fijo([100, 100, 100])}
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": nombre, "sr": 1, "ks": ks, "ao": 0, "shapes": formas,
            "ip": ip, "op": op, "st": 0, "bm": 0}


def doc(nombre, op, capas):
    # En Lottie la primera capa de la lista es la de arriba.
    for i, c in enumerate(capas):
        c["ind"] = i + 1
    return {"v": "5.7.4", "fr": FR, "ip": 0, "op": op, "w": W, "h": H, "nm": nombre, "ddd": 0, "assets": [], "layers": capas}


def pop(t0=0, pico=118):
    """Entrada con golpe: 0 -> pico -> 100 (en escala, 3 dimensiones)."""
    return anim([(t0, [0, 0, 100]), (t0 + 7, [pico, pico, 100]), (t0 + 12, [94, 94, 100]), (t0 + 16, [100, 100, 100])])


def latido(t0, op, amp=6, periodo=24):
    """Despues de entrar, late suave hasta el final (para que el sticker nunca quede quieto)."""
    claves = [(0, [0, 0, 100]), (t0, [118, 118, 100]), (t0 + 5, [94, 94, 100]), (t0 + 9, [100, 100, 100])]
    t = t0 + 9
    sube = True
    while t + periodo // 2 < op:
        t += periodo // 2
        v = 100 + amp if sube else 100
        claves.append((t, [v, v, 100]))
        sube = not sube
    return anim(claves)


def onda(t0, d0, d1, color, ancho, dur=18):
    """Anillo que se abre y se apaga (onda de choque)."""
    return grupo([elipse(anim([(t0, [d0, d0]), (t0 + dur, [d1, d1])])), trazo(color, ancho, anim([(t0, [100]), (t0 + dur, [0])]))])


def con_contorno(forma, color, ancho, borde=14, extra=None):
    """La misma forma dos veces: abajo un trazo oscuro mas ancho (contorno) y encima el color."""
    extra = extra or []
    # En Lottie lo primero de la lista queda ENCIMA: primero el color, despues el contorno.
    return [grupo([forma] + extra + [trazo(color, ancho)], nombre="color"),
            grupo([forma] + extra + [trazo(OSCURO, ancho + borde)], nombre="contorno")]


# ---------- los stickers ----------
def alerta():
    op = 60
    signo = [grupo([rect(34, 120, 17, (0, -32)), relleno(INK)], tr()), grupo([elipse(36, (0, 64)), relleno(INK)], tr())]
    sombra_signo = [grupo([rect(54, 140, 27, (0, -32)), relleno(OSCURO)]), grupo([elipse(56, (0, 64)), relleno(OSCURO)])]
    gira = anim([(0, [0]), (14, [0]), (18, [-9]), (22, [8]), (26, [-5]), (30, [3]), (34, [0])])
    return doc("alerta", op, [
        capa("signo", signo, op, s=latido(4, op), r=gira),
        capa("signo-contorno", sombra_signo, op, s=latido(4, op), r=gira),
        capa("disco", [grupo([elipse(250), relleno(ACENTO), trazo(OSCURO, 14)])], op, s=latido(0, op), r=gira),
        capa("ondas", [onda(8, 240, 380, CLARO, 10), onda(30, 240, 380, CLARO, 8)], op),
    ])


def pregunta():
    op = 60
    gancho = camino([(-48, -50), (0, -96), (48, -50), (0, 4), (0, 36)], False,
                    [((0, 0), (0, -30)), ((-30, 0), (30, 0)), ((0, -30), (0, 30)), ((24, -18), (0, 0)), ((0, 0), (0, 0))])
    dibujo = recorte(anim([(4, [0]), (18, [100])]))
    punto = grupo([elipse(anim([(16, [0, 0]), (22, [46, 46]), (25, [36, 36])]), (0, 86)), relleno(INK), trazo(OSCURO, 10)])
    salto = anim([(20, [W / 2, H / 2, 0]), (26, [W / 2, H / 2 - 22, 0]), (32, [W / 2, H / 2, 0]),
                  (44, [W / 2, H / 2, 0]), (50, [W / 2, H / 2 - 14, 0]), (56, [W / 2, H / 2, 0])], dims=3)
    return doc("pregunta", op, [
        capa("signo", con_contorno(gancho, INK, 30, extra=[dibujo]) + [punto], op, p=salto),
        capa("disco", [grupo([elipse(260), relleno(ACENTO), trazo(OSCURO, 14)])], op, s=latido(0, op, amp=5)),
        capa("onda", [onda(18, 250, 390, CLARO, 9)], op),
    ])


def flecha():
    """Flecha curva que se dibuja y apunta hacia abajo a la izquierda (hacia el subtitulo). La capa la voltea si va a la izquierda."""
    op = 60
    cuerpo = camino([(120, -140), (-90, 90)], False, [((0, 0), (-10, 150)), ((120, 40), (0, 0))])
    punta = camino([(-46, 44), (-94, 90), (-40, 134)], False)
    dibuja = recorte(anim([(0, [0]), (12, [100])]))
    sale_punta = recorte(anim([(10, [0]), (16, [100])]))
    empuja = anim([(16, [W / 2, H / 2, 0]), (24, [W / 2 - 16, H / 2 + 16, 0]), (32, [W / 2, H / 2, 0]),
                   (40, [W / 2 - 16, H / 2 + 16, 0]), (48, [W / 2, H / 2, 0]), (56, [W / 2 - 16, H / 2 + 16, 0])], dims=3)
    return doc("flecha", op, [
        capa("punta", con_contorno(punta, ACENTO, 34, extra=[sale_punta]), op, p=empuja),
        capa("cuerpo", con_contorno(cuerpo, ACENTO, 34, extra=[dibuja]), op, p=empuja),
    ])


def check():
    op = 50
    marca = camino([(-70, 4), (-20, 54), (78, -52)])
    dibuja = recorte(anim([(6, [0]), (18, [100])]))
    rayos = []
    for k in range(8):
        a = k * math.pi / 4
        x0, y0, x1, y1 = 150 * math.cos(a), 150 * math.sin(a), 185 * math.cos(a), 185 * math.sin(a)
        rayos.append(grupo([camino([(x0, y0), (x1, y1)]), trazo(CLARO, 12), recorte(anim([(16, [0]), (22, [100])]), anim([(20, [0]), (28, [100])]))]))
    return doc("check", op, [
        capa("marca", con_contorno(marca, INK, 34, extra=[dibuja]), op, s=latido(0, op, amp=4)),
        capa("disco", [grupo([elipse(250), relleno(ACENTO), trazo(OSCURO, 14)])], op, s=latido(0, op, amp=4)),
        capa("rayos", rayos, op),
    ])


def equis():
    op = 50
    a = camino([(-62, -62), (62, 62)])
    b = camino([(62, -62), (-62, 62)])
    sac = anim([(18, [W / 2, H / 2, 0]), (21, [W / 2 - 14, H / 2, 0]), (24, [W / 2 + 12, H / 2, 0]), (27, [W / 2 - 8, H / 2, 0]), (30, [W / 2, H / 2, 0])], dims=3)
    return doc("equis", op, [
        capa("x2", con_contorno(b, INK, 36, extra=[recorte(anim([(12, [0]), (20, [100])]))]), op, p=sac),
        capa("x1", con_contorno(a, INK, 36, extra=[recorte(anim([(5, [0]), (13, [100])]))]), op, p=sac),
        capa("disco", [grupo([elipse(250), relleno(ACENTO), trazo(OSCURO, 14)])], op, s=pop(0), p=sac),
    ])


def confeti():
    """Explosion de papelitos desde el centro (por detras de la cifra o del escudo; nunca encima del texto)."""
    op = 45
    capas = []
    colores = [ACENTO, CLARO, INK]
    n = 20
    for k in range(n):
        ang = 2 * math.pi * k / n + (0.31 if k % 2 else 0)
        dist = 140 + 50 * ((k * 7) % 5) / 4
        x1, y1 = W / 2 + dist * math.cos(ang), H / 2 + dist * math.sin(ang) * 0.85
        x2, y2 = x1 + 14 * math.cos(ang), y1 + 70  # cae un poco con la gravedad
        forma = rect(26, 14, 3) if k % 3 else elipse(18)
        g = [grupo([forma, relleno(colores[k % 3]), trazo(OSCURO, 4)])]
        p = anim([(0, [W / 2, H / 2, 0]), (14, [x1, y1, 0]), (op - 1, [x2, y2, 0])], dims=3)
        r = anim([(0, [0]), (op - 1, [360 * (1 if k % 2 else -1) * (1 + k % 3)])])
        o = anim([(0, [100]), (op - 14, [100]), (op - 1, [0])])
        capas.append(capa(f"p{k}", g, op, p=p, r=r, o=o))
    return doc("confeti", op, capas)


STICKERS = {"alerta": alerta, "pregunta": pregunta, "flecha": flecha, "check": check, "equis": equis, "confeti": confeti}


def hoja_muestra(nombres):
    """Hoja PNG con 4 cuadros de cada sticker (para revisar sin abrir Remotion)."""
    from PIL import Image
    from rlottie_python import LottieAnimation
    filas = []
    for n in nombres:
        anima = LottieAnimation.from_file(os.path.join(SALIDA, n + ".json"))
        total = anima.lottie_animation_get_totalframe()
        fila = Image.new("RGBA", (4 * 220, 220), (40, 90, 160, 255))
        for i, f in enumerate([2, 10, 20, total - 6]):
            im = anima.render_pillow_frame(frame_num=min(f, total - 1)).resize((200, 200))
            fila.alpha_composite(im, (i * 220 + 10, 10))
        filas.append(fila)
    hoja = Image.new("RGBA", (4 * 220, 220 * len(filas)))
    for i, f in enumerate(filas):
        hoja.paste(f, (0, i * 220))
    ruta = os.path.join(AQUI, "muestra.png")
    hoja.save(ruta)
    return ruta


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, f in STICKERS.items():
        with open(os.path.join(SALIDA, nombre + ".json"), "w") as fh:
            json.dump(f(), fh, separators=(",", ":"))
    print("stickers:", ", ".join(STICKERS))
    if "--vista" in sys.argv:
        print("muestra:", hoja_muestra(list(STICKERS)))
