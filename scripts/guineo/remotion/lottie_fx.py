"""Efectos Lottie propios de Guineo (hechos con código, sin derechos de terceros).

Mui, 18/12/2026: sumar Lottie a Guineo Animación para dar más movimiento, luz y profundidad.
El repo es público, así que en vez de bajar animaciones de LottieFiles (cada una con su propia licencia)
los efectos se generan aquí: son de Guineo y se pueden usar y modificar sin pedir permiso.

Uso:  python3 -I scripts/guineo/remotion/lottie_fx.py   →  escribe public/lottie/*.json

Efectos (todos centrados en su lienzo; Remotion los ubica con x, y, escala):
  polvo      nube de polvo al rebotar o patear la pelota (600x600, 1,0 s)
  chispas    estallido de chispas doradas y estrellas de 4 puntas (600x600, 1,0 s)
  anillo     onda de choque: 2 anillos y un destello central (700x700, 0,8 s)
  destello   destello de lente anamórfico (franja horizontal + halo + 2 reflejos) (1080x600, 0,9 s)
  confeti_*  lluvia de papelitos a pantalla completa (1080x1920, 3 s), en colores de cada selección/club
  rayos      rayos de luz que respiran desde arriba (1080x1920, 4 s, en bucle)
"""
import json, math, os, random

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "public", "lottie")
FR = 30


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [a]


def fijo(v):
    return {"a": 0, "k": v}


EASE = {"o": {"x": [0.33], "y": [0]}, "i": {"x": [0.67], "y": [1]}}
SALE = {"o": {"x": [0.15], "y": [0.6]}, "i": {"x": [0.35], "y": [1]}}  # arranque rápido, frena al final (explosiones)


def anim(claves, ease=EASE):
    """claves = [(cuadro, valor), ...]; valor escalar o lista."""
    k = []
    for i, (t, v) in enumerate(claves):
        v = v if isinstance(v, list) else [v]
        d = {"t": t, "s": v}
        if i < len(claves) - 1:
            d.update(json.loads(json.dumps(ease)))
        k.append(d)
    return {"a": 1, "k": k}


def tr():
    return {"ty": "tr", "p": fijo([0, 0]), "a": fijo([0, 0]), "s": fijo([100, 100]), "r": fijo(0), "o": fijo(100),
            "sk": fijo(0), "sa": fijo(0), "nm": "t"}


def elipse(d, dy=None):
    return {"ty": "el", "p": fijo([0, 0]), "s": fijo([d, dy if dy else d]), "d": 1, "nm": "e"}


def rect(w, h, r=0):
    return {"ty": "rc", "p": fijo([0, 0]), "s": fijo([w, h]), "r": fijo(r), "d": 1, "nm": "r"}


def relleno(c, o=100):
    return {"ty": "fl", "c": fijo(c), "o": fijo(o), "r": 1, "nm": "f"}


def trazo(c, w, o=100):
    return {"ty": "st", "c": fijo(c), "o": fijo(o) if not isinstance(o, dict) else o, "w": fijo(w) if not isinstance(w, dict) else w,
            "lc": 2, "lj": 2, "nm": "s"}


def radial(c, radio, paradas_op=((0, 1), (0.45, 0.55), (1, 0))):
    """Relleno degradé radial de un color con borde que se desvanece (luces suaves, polvo)."""
    col = []
    for p in (0, 0.5, 1):
        col += [p] + c[:3]
    op = []
    for p, a in paradas_op:
        op += [p, a]
    return {"ty": "gf", "o": fijo(100), "r": 1, "t": 2, "nm": "g",
            "g": {"p": 3, "k": fijo(col + op)}, "s": fijo([0, 0]), "e": fijo([radio, 0]), "h": fijo(0), "a": fijo(0)}


def lineal(c, largo, paradas_op=((0, 0.9), (1, 0))):
    col = []
    for p in (0, 0.5, 1):
        col += [p] + c[:3]
    op = []
    for p, a in paradas_op:
        op += [p, a]
    return {"ty": "gf", "o": fijo(100), "r": 1, "t": 1, "nm": "g",
            "g": {"p": 3, "k": fijo(col + op)}, "s": fijo([0, 0]), "e": fijo([0, largo]), "h": fijo(0), "a": fijo(0)}


def camino(puntos, cerrado=True):
    n = len(puntos)
    return {"ty": "sh", "nm": "p", "ks": fijo({"i": [[0, 0]] * n, "o": [[0, 0]] * n, "v": [list(p) for p in puntos], "c": cerrado})}


def estrella4(r, ri):
    pts = []
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else ri
        pts.append((round(math.cos(a) * rr, 2), round(math.sin(a) * rr, 2)))
    return camino(pts)


def capa(ind, nombre, formas, op_total, p=None, s=None, o=None, r=None, ip=0, bm=0):
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": nombre, "sr": 1,
            "ks": {"o": o or fijo(100), "r": r or fijo(0), "p": p or fijo([0, 0, 0]), "a": fijo([0, 0, 0]), "s": s or fijo([100, 100, 100])},
            "ao": 0, "shapes": [{"ty": "gr", "nm": "g", "it": formas + [tr()]}], "ip": ip, "op": op_total, "st": 0, "bm": bm}


def doc(nombre, w, h, cuadros, capas):
    # en Lottie la primera capa de la lista queda arriba
    return {"v": "5.7.4", "fr": FR, "ip": 0, "op": cuadros, "w": w, "h": h, "nm": nombre, "ddd": 0, "assets": [],
            "layers": capas, "markers": []}


# ---------------------------------------------------------------- efectos
def polvo(color="#C9AE8A"):
    rnd = random.Random(11); W = H = 600; N = 30; cx, cy = 300, 400; capas = []
    c = hexc(color)
    for i in range(14):
        a = math.radians(rnd.uniform(195, 345))  # hacia los lados y arriba (el suelo está abajo)
        dist = rnd.uniform(120, 250); t0 = rnd.randint(0, 4); t1 = N - rnd.randint(0, 6)
        x1, y1 = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.55
        d = rnd.uniform(90, 150)
        capas.append(capa(i + 1, f"bocanada{i}", [elipse(d), radial(c, d / 2)], N,
                          p=anim([(t0, [cx, cy, 0]), (t1, [round(x1, 1), round(y1, 1), 0])], SALE),
                          s=anim([(t0, [25, 25, 100]), (t1, [rnd.uniform(140, 210)] * 2 + [100])], SALE),
                          o=anim([(t0, 0), (t0 + 3, rnd.uniform(55, 80)), (t1, 0)])))
    return doc("polvo", W, H, N, capas)


def chispas(color="#FFD24A"):
    rnd = random.Random(7); W = H = 600; N = 30; cx = cy = 300; capas = []; c = hexc(color); bl = hexc("#FFFFFF")
    # destello central
    capas.append(capa(1, "nucleo", [elipse(260), radial(bl, 130)], N, p=fijo([cx, cy, 0]),
                      s=anim([(0, [20, 20, 100]), (5, [110, 110, 100]), (16, [10, 10, 100])], SALE),
                      o=anim([(0, 100), (16, 0)]), bm=0))
    ind = 2
    for i in range(16):  # chispas alargadas que salen disparadas
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.15, 0.15); dist = rnd.uniform(170, 270); t1 = rnd.randint(16, 24)
        largo = rnd.uniform(40, 70)
        capas.append(capa(ind, f"chispa{i}", [elipse(largo, 9), relleno(c if i % 3 else bl)], N,
                          p=anim([(0, [cx, cy, 0]), (t1, [round(cx + math.cos(a) * dist, 1), round(cy + math.sin(a) * dist, 1), 0])], SALE),
                          r=fijo(round(math.degrees(a), 1)),
                          s=anim([(0, [100, 100, 100]), (t1, [20, 60, 100])], SALE),
                          o=anim([(0, 100), (t1 - 4, 100), (t1, 0)])))
        ind += 1
    for i in range(6):  # estrellas de 4 puntas que titilan
        a = rnd.uniform(0, 2 * math.pi); dist = rnd.uniform(60, 220); t0 = rnd.randint(2, 10)
        capas.append(capa(ind, f"estrella{i}", [estrella4(38, 7), relleno(bl if i % 2 else c)], N,
                          p=fijo([round(cx + math.cos(a) * dist, 1), round(cy + math.sin(a) * dist, 1), 0]),
                          s=anim([(t0, [0, 0, 100]), (t0 + 6, [100, 100, 100]), (t0 + 14, [0, 0, 100])]),
                          r=anim([(t0, 0), (t0 + 14, 90)])))
        ind += 1
    return doc("chispas", W, H, N, capas)


def anillo(color="#FFF2C2"):
    W = H = 700; N = 24; c = hexc(color); capas = []
    for i, (t0, d1) in enumerate(((0, 640), (4, 520))):
        capas.append(capa(i + 1, f"anillo{i}", [elipse(100), trazo(c, anim([(t0, 34), (t0 + 18, 2)], SALE))], N,
                          p=fijo([350, 350, 0]), s=anim([(t0, [30, 30, 100]), (t0 + 18, [d1 / 100 * 100 / 1, d1 / 100 * 100 / 1, 100])], SALE),
                          o=anim([(t0, 0), (t0 + 1, 100), (t0 + 18, 0)])))
    capas.append(capa(3, "golpe", [elipse(300), radial(hexc("#FFFFFF"), 150)], N, p=fijo([350, 350, 0]),
                      s=anim([(0, [30, 30, 100]), (4, [100, 100, 100]), (12, [60, 60, 100])], SALE), o=anim([(0, 100), (12, 0)])))
    return doc("anillo", W, H, N, capas)


def destello(color="#FFC870"):
    W, H = 1080, 600; N = 27; c = hexc(color); bl = hexc("#FFFFFF"); cx, cy = 540, 300; capas = []
    capas.append(capa(1, "franja", [elipse(1000, 60), radial(c, 500, ((0, 0.95), (0.35, 0.5), (1, 0)))], N, p=fijo([cx, cy, 0]),
                      s=anim([(0, [0, 100, 100]), (9, [110, 100, 100]), (N, [140, 60, 100])], SALE), o=anim([(0, 0), (4, 100), (N, 0)])))
    capas.append(capa(2, "nucleo", [elipse(220), radial(bl, 110)], N, p=fijo([cx, cy, 0]),
                      s=anim([(0, [20, 20, 100]), (6, [100, 100, 100]), (N, [40, 40, 100])], SALE), o=anim([(0, 0), (3, 100), (N, 0)])))
    for i, (dx, d, a) in enumerate(((-260, 90, 45), (330, 150, 30))):  # reflejos de lente
        capas.append(capa(3 + i, f"reflejo{i}", [elipse(d), radial(c, d / 2, ((0, 0.25), (0.8, 0.35), (1, 0)))], N,
                          p=anim([(0, [cx, cy, 0]), (N, [cx + dx, cy + dx * 0.12, 0])]),
                          o=anim([(2, 0), (8, a), (N, 0)])))
    return doc("destello", W, H, N, capas)


def confeti(colores, nombre, semilla=3):
    rnd = random.Random(semilla); W, H = 1080, 1920; N = 90; capas = []
    for i in range(70):
        x0 = rnd.uniform(-40, W + 40); t0 = rnd.randint(0, 34); caida = rnd.randint(44, 70); t1 = min(N, t0 + caida)
        y0 = rnd.uniform(-260, -40); y1 = y0 + (H + 400) * (t1 - t0) / caida
        sw = rnd.uniform(40, 120) * rnd.choice((-1, 1)); w, h = rnd.uniform(14, 22), rnd.uniform(24, 40)
        giro = rnd.uniform(1.5, 3.5)
        voltea = [(t0 + k * 6, [100 if k % 2 == 0 else -100, 100, 100]) for k in range(0, (t1 - t0) // 6 + 1)]
        capas.append(capa(i + 1, f"papel{i}", [rect(w, h, 3), relleno(hexc(colores[i % len(colores)]))], N,
                          p=anim([(t0, [round(x0, 1), round(y0, 1), 0]), ((t0 + t1) // 2, [round(x0 + sw, 1), round((y0 + y1) / 2, 1), 0]),
                                  (t1, [round(x0 - sw * 0.4, 1), round(y1, 1), 0])]),
                          r=anim([(t0, rnd.uniform(0, 360)), (t1, rnd.uniform(0, 360) + 360 * giro)]),
                          s=anim(voltea) if len(voltea) > 1 else fijo([100, 100, 100]), ip=t0))
    return doc(nombre, W, H, N, capas)


def rayos(color="#FFD89A"):
    rnd = random.Random(5); W, H = 1080, 1920; N = 120; c = hexc(color); capas = []
    fx, fy = 140, -120  # foco de luz arriba a la izquierda (sol del atardecer)
    for i in range(8):
        ang = math.radians(28 + i * 9 + rnd.uniform(-3, 3)); largo = rnd.uniform(1900, 2400); ancho = rnd.uniform(60, 170)
        base = [(0, 0), (largo, -ancho / 2), (largo, ancho / 2)]
        fase = rnd.uniform(0, 1)
        cl = [(k, round(18 + 26 * (0.5 + 0.5 * math.sin(2 * math.pi * (k / N + fase))), 1)) for k in range(0, N + 1, 15)]
        capas.append(capa(i + 1, f"rayo{i}", [camino(base), {**lineal(c, largo, ((0, 0.85), (0.6, 0.3), (1, 0))), "s": fijo([0, 0]),
                                                           "e": fijo([largo, 0])}], N,
                          p=fijo([fx, fy, 0]), r=anim([(0, round(math.degrees(ang), 2)), (N // 2, round(math.degrees(ang) + 2.5, 2)),
                                                        (N, round(math.degrees(ang), 2))]),
                          o=anim(cl)))
    return doc("rayos", W, H, N, capas)


EFECTOS = {
    "polvo": polvo, "chispas": chispas, "anillo": anillo, "destello": destello, "rayos": rayos,
    "confeti_uruguay": lambda: confeti(["#74ACDF", "#FFFFFF", "#F5B800", "#3D8FD6"], "confeti_uruguay"),
    "confeti_guineo": lambda: confeti(["#F6C90E", "#7DBA2F", "#FFFFFF", "#111111"], "confeti_guineo"),
    "confeti_ecuador": lambda: confeti(["#FFD100", "#0072CE", "#EF3340", "#FFFFFF"], "confeti_ecuador"),
}

if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    for n, f in EFECTOS.items():
        with open(os.path.join(SALIDA, n + ".json"), "w") as fh:
            json.dump(f(), fh, separators=(",", ":"))
        print("ok", n)
