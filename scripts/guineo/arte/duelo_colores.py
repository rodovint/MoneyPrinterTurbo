"""Recolorea lotes/img/espana-duelo.png (2 jugadores de espaldas) con los colores de cualquier cruce.
duelo(salida, (camiseta, short) izquierda, (camiseta, short) derecha, espejo=False)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
SRC = Image.open(f"{R}/lotes/img/espana-duelo.png").convert("RGB")
CAM_I = [(105, 800), (185, 705), (300, 668), (400, 672), (468, 725), (496, 862), (400, 870), (402, 1066), (138, 1035), (190, 850)]
SH_I = [(130, 1005), (410, 1045), (420, 1215), (270, 1228), (250, 1130), (205, 1225), (98, 1204)]
MED_I = [[(45, 1255), (150, 1310), (45, 1535), (0, 1500), (0, 1440)], [(310, 1290), (408, 1310), (372, 1590), (300, 1575)]]
CAM_D = [(598, 890), (615, 745), (735, 708), (880, 755), (950, 872), (885, 900), (930, 1066), (685, 1090), (672, 885)]
SH_D = [(690, 1085), (925, 1055), (965, 1240), (840, 1262), (810, 1180), (800, 1262), (664, 1248)]
MED_D = [[(680, 1330), (780, 1350), (780, 1590), (725, 1590)], [(925, 1300), (1000, 1305), (1066, 1520), (1010, 1545)]]


def duelo(salida, izq, der, espejo=False):
    a = np.asarray(SRC).astype(float)
    hsv = np.asarray(SRC.convert("HSV")).astype(int)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    rojo = ((h < 8) | (h > 243)) & (s > 150)
    azul = (h > 130) & (h < 190) & (s > 60)
    claro = (s < 70) & (v > 90)
    def pinta(polis, cond, color, ref, clara=False):
        m = Image.new("L", SRC.size, 0)
        for p in polis:
            ImageDraw.Draw(m).polygon(p, fill=255)
        m = (np.asarray(m) > 0) & cond
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))) / 255
        luz = np.clip(v / ref, 0, 1.12)[..., None]
        a[:] = a * (1 - m[..., None]) + np.clip(np.array(color) * luz, 0, 255) * m[..., None]
    pinta([CAM_I] + MED_I, rojo, izq[0], 215)
    pinta([SH_I], azul, izq[1], 150)
    pinta([CAM_D] + MED_D, claro, der[0], 250)
    pinta([SH_D], azul, der[1], 70)
    im = Image.fromarray(a.astype(np.uint8))
    if espejo:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im.save(f"{R}/lotes/img/reels-1712/{salida}.png")


if __name__ == "__main__":
    duelo("duelo-aucas-catolica", ((215, 25, 32), (245, 200, 0)), ((95, 180, 235), (245, 245, 245)))
    duelo("duelo-bsc-city", ((250, 205, 10), (40, 40, 44)), ((120, 190, 235), (25, 55, 110)), espejo=True)
