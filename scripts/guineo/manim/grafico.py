"""Graficos de datos animados con Manim (github.com/ManimCommunity/manim, MIT) para los INFORMES ESPECIALES de Guineo.
18/12, pedido de Mui. Salen como clip 16:9 (1920x1080, 25 fps, como los informes) con FONDO TRANSPARENTE,
para montarlos encima del fondo del capitulo (imagen o clip del club opaco: nunca fondo negro todo el tiempo).

Tipos:
  barras  -> comparar cifras (deudas, presupuestos, goles). Cada barra con el color de SU club y su escudo si hay.
  votos   -> hemiciclo de puntos (votaciones de la Asamblea, de socios, de directorios).
  linea   -> evolucion en el tiempo (presupuesto por ano, socios, puntos).

Reglas de Mui que se cumplen aqui: todo numero en cifras; etiqueta "INFORME ESPECIAL" y titulo en verde y negro
(guineo inmaduro); "conclusion": true pasa el titulo a amarillo y negro (guineo maduro); cada club en sus colores;
nada tapa a nada (titulo arriba, grafico al centro, fuente abajo, cada uno en su franja).

Uso:  python grafico.py spec.json salida.mov            (clip transparente, ProRes 4444)
      python grafico.py spec.json salida.mov --vista fondo.png vista.mp4   (ademas, una vista armada sobre un fondo)
Necesita: pip install manim  (y en Linux: libcairo2-dev libpango1.0-dev para instalarlo).
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import manimpango
from manim import (DOWN, LEFT, RIGHT, UP, UL, AnimationGroup, Circle, Create, DecimalNumber, Dot, FadeIn, FadeOut,
                   ImageMobject, Line, LaggedStart, MovingCameraScene, Rectangle, RoundedRectangle, Text, VGroup,
                   ValueTracker, always_redraw, config, linear, rate_functions, tempconfig)

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "fonts")
for f in ("Anton.ttf", "BigShoulders-Bold.ttf", "GeistMono-Bold.ttf"):
    manimpango.register_font(os.path.join(FUENTES, f))

VERDE, AMARILLO, NEGRO, BLANCO, PLOMO = "#78C828", "#FFD400", "#0D1411", "#F8F6EE", "#8C929B"
ROJO = "#D7263D"
# Colores de clubes que salen seguido en los informes (Mui 13/12: cada club con los suyos)
CLUBES = {
    "barcelona": ("#FFD400", "#0D1411"), "emelec": ("#1F6FC5", "#8C929B"), "liga": ("#F8F6EE", "#1B2A6B"),
    "idv": ("#0D1411", "#F6C90E"), "aucas": ("#F6C90E", "#D7263D"), "deportivo-cuenca": ("#C8102E", "#F8F6EE"),
}


def colores(d):
    if d.get("club") in CLUBES:
        return CLUBES[d["club"]]
    return d.get("color", VERDE), d.get("tinta", NEGRO)


def cifra(v, dec=0):
    s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")  # 2.500 y 3,5 como en Ecuador
    return s


def texto(t, size, color=BLANCO, font="Anton"):
    return Text(str(t), font=font, font_size=size, color=color)


def cabecera(spec):
    """Etiqueta INFORME ESPECIAL + titulo, arriba a la izquierda. Verde/negro; amarillo/negro si es conclusion."""
    fondo = AMARILLO if spec.get("conclusion") else VERDE
    etiqueta = spec.get("etiqueta", "CONCLUSIÓN" if spec.get("conclusion") else "INFORME ESPECIAL")
    et = texto(etiqueta.upper(), 30, NEGRO, "Big Shoulders")
    caja = RoundedRectangle(corner_radius=0.08, width=et.width + 0.5, height=et.height + 0.3, fill_color=fondo, fill_opacity=1, stroke_width=0)
    et.move_to(caja)
    tag = VGroup(caja, et)
    ti = texto(spec["titulo"].upper(), 66, NEGRO)
    caja_t = Rectangle(width=ti.width + 0.6, height=ti.height + 0.4, fill_color=fondo, fill_opacity=1, stroke_color=NEGRO, stroke_width=6)
    ti.move_to(caja_t)
    titulo = VGroup(caja_t, ti)
    tag.to_corner(UL, buff=0.55)
    titulo.next_to(tag, DOWN, aligned_edge=LEFT, buff=0.18)
    return tag, titulo


def pie_fuente(spec):
    if not spec.get("fuente"):
        return None
    f = texto("FUENTE: " + spec["fuente"].upper(), 24, BLANCO, "Big Shoulders")
    f.to_corner(DOWN + RIGHT, buff=0.45)
    return f


class Grafico(MovingCameraScene):  # camara movil lista; los zooms no deben recortar textos
    spec = {}

    def entra_cabecera(self):
        tag, titulo = cabecera(self.spec)
        self.play(FadeIn(tag, shift=RIGHT * 0.6), run_time=0.35)
        self.play(FadeIn(titulo, shift=DOWN * 0.3, scale=1.08), run_time=0.45, rate_func=rate_functions.ease_out_back)
        fuente = pie_fuente(self.spec)
        if fuente:
            self.add(fuente)
        return titulo

    def construct(self):
        getattr(self, "tipo_" + self.spec["tipo"])()

    # ---------- barras ----------
    def tipo_barras(self):
        s = self.spec
        titulo = self.entra_cabecera()
        datos = s["datos"]
        maximo = max(max(d.get("rango", [d["valor"]])) for d in datos)
        largo = 9.0  # unidades de Manim que mide la barra mas larga
        alto = min(1.1, 3.6 / len(datos))
        top = titulo.get_bottom()[1] - 0.9
        filas, anims = [], []
        unidad = s.get("unidad", "")
        # todo dentro del cuadro: escudo, nombre y cifra nunca se salen del borde
        izq = -config.frame_width / 2 + 0.55
        hay_escudo = any(d.get("escudo") and os.path.exists(d["escudo"]) for d in datos)
        col_nombre = izq + (alto * 1.05 + 0.25 if hay_escudo else 0)
        nombres = [texto(d["etiqueta"].upper(), 40, BLANCO) for d in datos]
        x0 = col_nombre + max(n.width for n in nombres) + 0.35
        largo = min(largo, config.frame_width / 2 - 0.55 - 2.6 - x0)
        for i, d in enumerate(datos):
            col, tinta = colores(d)
            y = top - i * (alto + 0.45) - alto / 2
            et = nombres[i].move_to([col_nombre, y, 0], aligned_edge=LEFT)
            if d.get("escudo") and os.path.exists(d["escudo"]):
                esc = ImageMobject(d["escudo"]).set_height(alto * 1.05)
                esc.move_to([izq + esc.width / 2, y, 0])
                self.add(esc)
            tope = d.get("rango", [d["valor"]])[-1]
            ancho = largo * tope / maximo
            barra = Rectangle(width=ancho, height=alto, fill_color=col, fill_opacity=1, stroke_color=NEGRO, stroke_width=5)
            barra.move_to([x0 + ancho / 2, y, 0])
            tramo = None
            if d.get("rango"):  # la parte incierta del rango va rayada mas clara
                a, b = d["rango"]
                tramo = Rectangle(width=largo * (b - a) / maximo, height=alto, fill_color=tinta, fill_opacity=0.35, stroke_width=0)
                tramo.move_to([x0 + largo * a / maximo + tramo.width / 2, y, 0])
            vt = ValueTracker(0)
            num = always_redraw(lambda vt=vt, barra=barra, d=d: texto(
                (f"{cifra(d['rango'][0])}–{cifra(vt.get_value())}" if d.get("rango") and vt.get_value() >= d["rango"][1] - 1e-6 else cifra(vt.get_value(), d.get("decimales", 0)))
                + unidad, 46, BLANCO).next_to(barra, RIGHT, buff=0.3))
            barra.stretch_to_fit_width(0.001, about_edge=LEFT)
            self.add(et, barra, num)
            filas.append((barra, ancho, vt, tope, tramo))
        for k, (barra, ancho, vt, tope, tramo) in enumerate(filas):
            grupo = [barra.animate(rate_func=rate_functions.ease_out_cubic).stretch_to_fit_width(ancho, about_edge=LEFT),
                     vt.animate(rate_func=rate_functions.ease_out_cubic).set_value(tope)]
            self.play(*grupo, run_time=1.0)
            if tramo:
                self.play(FadeIn(tramo), run_time=0.3)
        # foco en lo importante sin recortar nada: las otras barras se apagan y la mayor late con un halo
        self.foco(max(filas, key=lambda f: f[1])[0], [f[0] for f in filas])
        self.wait(s.get("espera", 1.2))

    def foco(self, mayor, todas):
        halo = mayor.copy().set_fill(opacity=0).set_stroke(BLANCO, 10, opacity=0.9)
        otras = [b for b in todas if b is not mayor]
        self.play(*[b.animate.set_opacity(0.45) for b in otras], mayor.animate.scale(1.04), FadeIn(halo), run_time=0.4)
        self.play(halo.animate.scale(1.12).set_stroke(opacity=0), mayor.animate.scale(1 / 1.04), run_time=0.6)

    # ---------- votos (hemiciclo) ----------
    def tipo_votos(self):
        s = self.spec
        titulo = self.entra_cabecera()
        a, b = s["a"], s["b"]
        total = a["valor"] + b["valor"]
        filas = s.get("filas", 6)
        # asientos repartidos por fila segun el largo de cada arco
        radios = [2.0 + 0.3 * k for k in range(filas)]  # cabe bajo el titulo y deja hueco al centro para el sello
        cupos = [r / sum(radios) * total for r in radios]
        cupos = [int(c) for c in cupos]
        while sum(cupos) < total:
            cupos[-1 - (sum(cupos) % filas)] += 1
        puestos = []
        for r, n in zip(radios, cupos):
            for j in range(n):
                ang = math.pi * (1 - j / max(1, n - 1))
                puestos.append((ang, r))
        puestos.sort(key=lambda p: -p[0])  # de izquierda a derecha: primero los "a favor"
        centro = [0, -2.4, 0]
        puntos = VGroup()
        for i, (ang, r) in enumerate(puestos):
            col = colores(a)[0] if i < a["valor"] else colores(b)[0]
            puntos.add(Dot([centro[0] + r * math.cos(ang), centro[1] + r * math.sin(ang), 0], radius=0.11, color=col, stroke_color=NEGRO, stroke_width=2))
        va, vb = ValueTracker(0), ValueTracker(0)
        na = always_redraw(lambda: texto(cifra(va.get_value()), 110, colores(a)[0]).move_to([-5.3, -1.2, 0]))
        nb = always_redraw(lambda: texto(cifra(vb.get_value()), 110, colores(b)[0]).move_to([5.3, -1.2, 0]))
        la = texto(a["etiqueta"].upper(), 36).next_to([-5.3, -2.05, 0], DOWN, buff=0)
        lb = texto(b["etiqueta"].upper(), 36).next_to([5.3, -2.05, 0], DOWN, buff=0)
        self.add(na, nb, la, lb)
        self.play(LaggedStart(*[FadeIn(p, scale=2.2) for p in puntos], lag_ratio=0.012),
                  va.animate.set_value(a["valor"]), vb.animate.set_value(b["valor"]), run_time=2.6, rate_func=linear)
        if s.get("resultado"):
            # el sello va en el hueco del centro: no tapa ningun asiento (regla de Mui: nada tapa nada)
            sello = texto(s["resultado"].upper(), 50, NEGRO)
            caja = RoundedRectangle(corner_radius=0.1, width=sello.width + 0.7, height=sello.height + 0.4, fill_color=colores(a)[0], fill_opacity=1, stroke_color=NEGRO, stroke_width=6)
            sello.move_to(caja)
            g = VGroup(caja, sello).rotate(-0.04)
            g.move_to([0, centro[1] + 0.05 + g.height / 2, 0])
            self.play(FadeIn(g, scale=1.8), run_time=0.35, rate_func=rate_functions.ease_out_back)
        self.wait(s.get("espera", 1.4))

    # ---------- linea ----------
    def tipo_linea(self):
        s = self.spec
        titulo = self.entra_cabecera()
        pts = s["puntos"]
        col = colores(s)[0]
        ymax = max(p["y"] for p in pts) * 1.15
        x0, x1, y0, y1 = -6.0, 6.0, -3.2, titulo.get_bottom()[1] - 0.9
        def pos(i, v):
            return [x0 + (x1 - x0) * i / max(1, len(pts) - 1), y0 + (y1 - y0) * v / ymax, 0]
        base = Line([x0 - 0.3, y0, 0], [x1 + 0.3, y0, 0], color=BLANCO, stroke_width=3)
        self.play(Create(base), run_time=0.3)
        anterior = None
        for i, p in enumerate(pts):
            punto = Dot(pos(i, p["y"]), radius=0.14, color=col, stroke_color=NEGRO, stroke_width=3)
            et = texto(cifra(p["y"], s.get("decimales", 0)) + s.get("unidad", ""), 38).next_to(punto, UP, buff=0.2)
            ano = texto(p["x"], 30, PLOMO, "Big Shoulders").move_to([pos(i, 0)[0], y0 - 0.35, 0])
            anims = [FadeIn(punto, scale=2), FadeIn(et, shift=UP * 0.2), FadeIn(ano)]
            if anterior is not None:
                anims.insert(0, Create(Line(anterior, punto.get_center(), color=col, stroke_width=10)))
            self.play(*anims, run_time=0.55)
            anterior = punto.get_center()
        self.wait(s.get("espera", 1.2))


def render(spec, salida):
    tmp = tempfile.mkdtemp(prefix="manim-")
    with tempconfig({"pixel_width": 1920, "pixel_height": 1080, "frame_rate": 25, "transparent": True,
                     "media_dir": tmp, "disable_caching": True, "verbosity": "WARNING", "progress_bar": "none",
                     "movie_file_extension": ".mov"}):
        Grafico.spec = spec
        escena = Grafico()
        escena.render()
        archivo = str(escena.renderer.file_writer.movie_file_path)
    # ProRes 4444 con alfa: lo lee ffmpeg y cualquier editor (el .mov de Manim es PNG por cuadro, muy pesado)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", archivo, "-c:v", "prores_ks", "-profile:v", "4444",
                           "-pix_fmt", "yuva444p10le", salida])
    shutil.rmtree(tmp, ignore_errors=True)
    return salida


def vista(clip, fondo, salida):
    """Clip transparente montado sobre un fondo (para revisar o para el informe)."""
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", fondo, "-i", clip, "-filter_complex",
                           "[0:v]scale=1920:1080,setsar=1[f];[f][1:v]overlay=shortest=1,format=yuv420p", "-r", "25",
                           "-c:v", "libx264", "-crf", "20", salida])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    spec = json.load(open(sys.argv[1]))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    for d in spec.get("datos", []):  # los escudos se buscan junto al spec
        # regla de RECURSOS.md: Barcelona SC es Barcelonasc.png (barcelona.png salio equivocado)
        if d.get("club") == "barcelona" and (not d.get("escudo") or os.path.basename(d["escudo"]) == "barcelona.png"):
            d["escudo"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "lotes", "img", "escudos", "Barcelonasc.png")
        if d.get("escudo") and not os.path.isabs(d["escudo"]):
            d["escudo"] = os.path.join(base, d["escudo"])
    out = render(spec, sys.argv[2])
    print("clip:", out)
    if "--vista" in sys.argv:
        i = sys.argv.index("--vista")
        vista(out, sys.argv[i + 1], sys.argv[i + 2])
        print("vista:", sys.argv[i + 2])
