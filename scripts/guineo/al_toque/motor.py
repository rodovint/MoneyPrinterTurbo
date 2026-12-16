"""Guineo Animación · Al toque — motor de animación plana (cairo), 1080x1920, 30 fps.
Uso: python3 motor.py guion.json salida.mp4
El guion trae las líneas con su audio y la escena que se dibuja. Ver ejemplo en eleccion-idolo.json."""
import cairo, json, math, subprocess, sys, os, random
import numpy as np

W, H, FPS = 1080, 1920, 30
AMA = (1.0, 0.82, 0.0); NEG = (0.05, 0.05, 0.06); BLA = (1, 1, 1)
VER = (0.47, 0.78, 0.16); ROJ = (0.88, 0.16, 0.16); AZU = (0.12, 0.44, 0.77)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.70158
    return max(0.01, 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2)
def bounce(t):
    t = max(0, min(1, t))
    if t < 0.7: return ease(t / 0.7)
    return 1 + 0.08 * math.sin((t - 0.7) / 0.3 * math.pi) * (1 - (t - 0.7) / 0.3)

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def texto(c, s, x, y, size, col=BLA, font='Anton', anchor='l', stroke=0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if font != 'Anton' else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); e = c.text_extents(s)
    if anchor == 'c': x -= e.width / 2 + e.x_bearing
    elif anchor == 'r': x -= e.width + e.x_bearing
    c.move_to(x, y)
    if stroke:
        c.text_path(s); c.set_source_rgb(*NEG); c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgb(*col); c.fill()
    else:
        c.set_source_rgb(*col); c.show_text(s)
    return e.x_advance

def ancho(c, s, size, font='Anton'):
    c.select_font_face(font); c.set_font_size(size); return c.text_extents(s).x_advance

# ---------------- escenografía ----------------
def cielo(c, noche):
    g = cairo.LinearGradient(0, 0, 0, H)
    if noche: g.add_color_stop_rgb(0, .08, .09, .2); g.add_color_stop_rgb(1, .22, .16, .35)
    else: g.add_color_stop_rgb(0, .45, .72, .95); g.add_color_stop_rgb(1, .85, .93, 1)
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    if noche:
        random.seed(3); c.set_source_rgba(1, 1, 1, .7)
        for _ in range(60): c.arc(random.uniform(0, W), random.uniform(0, 900), random.uniform(1, 3), 0, 2 * math.pi); c.fill()

def estadio(c, t, noche):
    # tribunas tipo Monumental: elipse amarilla con franjas
    cx, cy = W / 2, 1180
    c.save()
    for i, (col, r) in enumerate([((.9, .72, 0), 640), ((1, .82, 0), 600), (NEG, 560)]):
        c.save(); c.translate(cx, cy); c.scale(1, .42); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(*AMA); c.rectangle(cx - 640, cy, 1280, 200); c.fill()
    c.set_source_rgb(*NEG)
    for i in range(14): c.rectangle(cx - 620 + i * 92, cy + 40, 40, 160); c.fill()
    # torres de luz
    for x in (cx - 560, cx + 560):
        c.set_source_rgb(.25, .25, .3); c.rectangle(x - 8, cy - 520, 16, 520); c.fill()
        c.set_source_rgb(.3, .3, .35); rrect(c, x - 60, cy - 580, 120, 70, 10); c.fill()
        if noche:
            fl = .55 + .1 * math.sin(t * 6 + x)
            g = cairo.RadialGradient(x, cy - 545, 10, x, cy - 545, 380); g.add_color_stop_rgba(0, 1, 1, .85, fl); g.add_color_stop_rgba(1, 1, 1, .85, 0)
            c.set_source(g); c.arc(x, cy - 545, 380, 0, 2 * math.pi); c.fill()
    c.restore()
    # explanada
    c.set_source_rgb(.32, .32, .36) if noche else c.set_source_rgb(.55, .55, .58); c.rectangle(0, cy + 200, W, H); c.fill()
    c.set_source_rgb(*AMA)
    for i in range(8): c.rectangle(i * 150 + ((t * 120) % 150) - 150, cy + 330, 80, 14); c.fill()

def hincha(c, x, y, s, fase, col=AMA):
    yb = y - abs(math.sin(fase)) * 12 * s
    c.set_source_rgb(*col); rrect(c, x - 34 * s, yb - 120 * s, 68 * s, 110 * s, 22 * s); c.fill()   # camiseta
    c.set_source_rgb(*NEG); c.rectangle(x - 34 * s, yb - 80 * s, 68 * s, 10 * s); c.fill()          # franja
    c.set_source_rgb(.55, .38, .26); c.arc(x, yb - 150 * s, 30 * s, 0, 2 * math.pi); c.fill()       # cabeza (silueta)
    c.set_source_rgb(.15, .15, .2)
    c.rectangle(x - 26 * s, yb - 12 * s, 20 * s, 60 * s); c.rectangle(x + 6 * s, yb - 12 * s, 20 * s, 60 * s); c.fill()

def fila(c, t, n=9, y=1600, vel=40, entra=1.0):
    for i in range(n):
        x = 80 + i * 120 + (t * vel) % 120 - 120 * (1 - ease(entra))
        hincha(c, x, y, 1.0, t * 7 + i)

def guineo(c, x, y, s, t, guino=False, saluda=False, pulgar=False):
    """Mascota: guineo VERDE (inmaduro) con camiseta amarilla de Barcelona."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(.08 * math.sin(t * 3))
    # cuerpo de guineo (curva)
    c.move_to(-60, -260); c.curve_to(-150, -120, -120, 120, 10, 230); c.curve_to(60, 250, 80, 210, 40, 190)
    c.curve_to(-50, 90, -40, -120, 20, -250); c.close_path()
    c.set_source_rgb(.45, .74, .18); c.fill_preserve(); c.set_source_rgb(.18, .35, .06); c.set_line_width(8); c.stroke()
    c.set_source_rgb(.3, .22, .1); rrect(c, -48, -300, 40, 60, 10); c.fill()  # cabito
    # camiseta
    c.set_source_rgb(*AMA); rrect(c, -125, 0, 190, 150, 30); c.fill()
    c.set_source_rgb(*NEG); c.rectangle(-125, 55, 190, 16); c.fill()
    texto(c, '10', -30, 135, 50, NEG, anchor='c')
    # cara
    for ex in (-55, 5):
        c.set_source_rgb(1, 1, 1); c.arc(ex, -110, 24, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*NEG)
        if guino and ex == 5: c.set_line_width(8); c.move_to(ex - 18, -110); c.line_to(ex + 18, -110); c.stroke()
        else: c.arc(ex + 4, -106, 11, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*NEG); c.set_line_width(8); c.arc(-25, -60, 34, .2, math.pi - .2); c.stroke()
    # brazos
    c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(.18, .35, .06)
    c.move_to(-120, 40); c.line_to(-190, 90); c.stroke()
    a = -1.2 + (.35 * math.sin(t * 10) if saluda else 0)
    hx, hy = 60 + 110 * math.cos(a), 30 + 110 * math.sin(a)
    c.move_to(60, 30); c.line_to(hx, hy); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(hx, hy, 22, 0, 2 * math.pi); c.fill()
    if pulgar: rrect(c, hx - 8, hy - 50, 16, 36, 8); c.fill()
    c.restore()

def etiqueta(c, s, x, y, col=AMA, tcol=NEG, size=54):
    w = ancho(c, s, size) + 50
    c.set_source_rgb(*col); rrect(c, x, y, w, size + 36, 12); c.fill()
    texto(c, s, x + 25, y + size + 12, size, tcol)

def trozos(palabras, maxw=5):
    out, cur = [], []
    for w, tw in palabras:
        cur.append((w, tw))
        if len(cur) >= maxw or w[-1:] in '.,:;?!': out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def titular(c, palabras, t0, t, clave):
    """Titular arriba a la izquierda, por trozos de hasta 5 palabras que se escriben palabra por palabra;
    la palabra clave va en caja amarilla (estilo noticiero animado, adaptado a Guineo)."""
    tr = [g for g in trozos(palabras) if g[0][1] <= t]
    if not tr: return
    g = tr[-1]
    x, y, size, lw = 70, 290, 96, 930
    cx = x; cy = y; lines = 1
    c.set_source_rgb(*AMA); c.rectangle(40, 205, 12, 110); c.fill()
    for w, tw in g:
        if t < tw: break
        k = ease((t - tw) / .18); W_ = w.upper(); aw = ancho(c, W_, size) + 26
        if cx + aw > x + lw and cx > x: cx = x; cy += size + 24; lines += 1
        c.save(); c.translate(0, (1 - k) * 30)
        if W_.strip('¿?.,:;!') in clave:
            c.set_source_rgba(*AMA, k); rrect(c, cx - 10, cy - size - 6, ancho(c, W_, size) + 20, size + 26, 8); c.fill()
            texto(c, W_, cx, cy, size, NEG)
        else:
            texto(c, W_, cx, cy, size, BLA, stroke=10)
        c.restore(); cx += aw

def contador(c, a, b, k, x, y, size, sufijo='', col=AMA):
    v = a + (b - a) * ease(k); s = f'{int(round(v)):,}'.replace(',', '.') + sufijo
    texto(c, s, x, y, size, col, anchor='c', stroke=16)

def marco(c):
    c.set_source_rgb(*VER); rrect(c, 40, 80, 400, 70, 14); c.fill()
    texto(c, 'GUINEO AL TOQUE', 62, 135, 46, NEG)
    texto(c, '@GUINEOCOMUNICACIONES', W - 50, H - 60, 30, BLA, font='Inter Display', anchor='r')

# ---------------- escenas ----------------
def esc(c, nombre, t, d, p):
    k = t / max(d, .01)
    if nombre == 'fila_noche':
        cielo(c, True); estadio(c, t, True); fila(c, t, entra=t / .6)
        contador(c, 0, p['valor'], (t - .3) / 1.6, W / 2, 1050, 230); texto(c, 'SOCIOS HABILITADOS', W / 2, 1130, 56, BLA, anchor='c', stroke=8)
    elif nombre == 'mascota':
        cielo(c, False); estadio(c, t, False)
        s = back(t / .5) * 1.1; guineo(c, W / 2, 1350, s, t, guino=1 < t % 2.2 < 1.3, pulgar=True)
    elif nombre == 'etiquetas':
        cielo(c, False); estadio(c, t, False); fila(c, t, n=9, vel=25)
        for i, (s, ti) in enumerate(p['tags']):
            if t >= ti:
                y = 620 + i * 150 - 900 * (1 - bounce((t - ti) / .45)); etiqueta(c, s, 70, y, col=[AMA, BLA, VER][i % 3])
    elif nombre == 'barra':
        cielo(c, False); estadio(c, t, False)
        x0, y0, bw, bh = 120, 720, 840, 110
        c.set_source_rgba(0, 0, 0, .55); rrect(c, x0 - 20, y0 - 120, bw + 40, 440, 30); c.fill()
        c.set_source_rgb(.25, .25, .28); rrect(c, x0, y0, bw, bh, 20); c.fill()
        f = p['meta'] / p['total'] * ease((t - .3) / 2.2)
        c.set_source_rgb(*AMA); rrect(c, x0, y0, max(40, bw * f), bh, 20); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(x0 + bw * .5 - 3, y0 - 30, 6, bh + 60); c.fill()
        texto(c, 'MITAD + 1', x0 + bw * .5, y0 - 45, 40, BLA, anchor='c')
        contador(c, 0, p['meta'], (t - .3) / 2.2, W / 2, y0 + 270, 150, f' / {p["total"]:,}'.replace(',', '.'))
        fila(c, t, n=int(3 + 6 * ease(t / 2.5)), vel=60)
    elif nombre == 'reloj':
        cielo(c, False); estadio(c, t, False)
        cx, cy, r = W / 2, 980, 230
        c.set_source_rgb(*BLA); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*NEG); c.set_line_width(14); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()
        for i in range(12):
            a = i * math.pi / 6; c.move_to(cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)); c.line_to(cx + (r - 10) * math.cos(a), cy + (r - 10) * math.sin(a)); c.stroke()
        am = -math.pi / 2 + math.pi * ease(t / 2.0)
        c.set_source_rgba(*AMA, .6); c.move_to(cx, cy); c.arc(cx, cy, r - 20, -math.pi / 2, am); c.close_path(); c.fill()
        c.set_source_rgb(*NEG); c.set_line_width(16); c.move_to(cx, cy); c.line_to(cx + (r - 50) * math.cos(am), cy + (r - 50) * math.sin(am)); c.stroke()
        texto(c, '+30 MIN', cx, cy + r + 110, 110, AMA, anchor='c', stroke=12)
        if t > d * .55:
            kk = back((t - d * .55) / .35); c.save(); c.translate(cx, cy - 20); c.rotate(-.18); c.scale(kk, kk)
            c.set_source_rgb(*ROJ); c.set_line_width(14); rrect(c, -380, -90, 760, 170, 20); c.stroke()
            texto(c, '2.ª CONVOCATORIA', 0, 35, 96, ROJ, anchor='c'); c.restore()
    elif nombre == 'deuda':
        cielo(c, True)
        c.set_source_rgb(.36, .22, .12); rrect(c, 90, 1250, 900, 70, 16); c.fill(); c.rectangle(150, 1320, 50, 300); c.rectangle(880, 1320, 50, 300); c.fill()
        c.set_source_rgb(*AMA); rrect(c, 360, 1150, 360, 100, 10); c.fill(); texto(c, 'PRESIDENTE 2027–2030', 540, 1218, 40, NEG, anchor='c')
        yb = 1240 - 1200 * (1 - bounce((t - .2) / .55))
        c.set_source_rgb(.85, .7, .4); c.save(); c.translate(540, yb - 170); c.scale(1.2, 1)
        c.arc(0, 0, 200, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(.6, .45, .2); rrect(c, 470, yb - 400, 140, 70, 20); c.fill()
        texto(c, '$', 540, yb - 90, 230, (.25, .5, .15), anchor='c')
        contador(c, 0, 53, (t - .5) / 1.2, W / 2, 760, 230, ' M', ROJ); texto(c, 'DE PASIVO', W / 2, 840, 60, BLA, anchor='c', stroke=8)
    elif nombre == 'atril':
        cielo(c, False); estadio(c, t, False)
        c.set_source_rgba(0, 0, 0, .35); c.rectangle(0, 0, W, H); c.fill()
        c.set_source_rgb(.2, .2, .24); c.rectangle(0, 1400, W, H); c.fill()
        for j, (x, nom, cartel, col, ti) in enumerate(p['podios']):
            if t < ti: continue
            k2 = back((t - ti) / .4)
            c.save(); c.translate(x, 1400); c.scale(k2, k2)
            c.set_source_rgb(.2, .2, .25); c.arc(0, -560, 70, 0, 2 * math.pi); c.fill(); rrect(c, -110, -490, 220, 300, 50); c.fill()
            c.set_source_rgb(.35, .22, .12); c.move_to(-170, -260); c.line_to(170, -260); c.line_to(120, 0); c.line_to(-120, 0); c.close_path(); c.fill()
            c.set_source_rgb(*col); rrect(c, -150, -230, 300, 120, 14); c.fill()
            texto(c, cartel, 0, -145, 80, NEG if col != NEG else AMA, anchor='c')
            c.restore()
            etiqueta(c, nom, x - ancho(c, nom, 40) / 2 - 25, 1450, BLA, NEG, 40)
    elif nombre == 'pregunta':
        cielo(c, True); estadio(c, t, True); fila(c, t, n=9, vel=35)
        for i, (s, col) in enumerate((('SÍ', VER), ('NO', ROJ))):
            x = 290 + i * 500; pz = 1 + .06 * math.sin(t * 6 + i * 3)
            c.save(); c.translate(x, 1060); c.scale(pz, pz)
            c.set_source_rgb(*AMA); rrect(c, -200, -105, 400, 210, 46); c.fill(); c.set_source_rgb(*NEG); rrect(c, -190, -95, 380, 190, 40); c.fill(); texto(c, s, 0, 55, 150, col, anchor='c'); c.restore()
    elif nombre == 'cierre':
        cielo(c, False); estadio(c, t, False)
        guineo(c, 300, 1450, .9, t, saluda=True)
        lg = p.get('logo')
        if lg and os.path.exists(lg):
            im = cairo.ImageSurface.create_from_png(lg); sc = 380 / im.get_width(); kk = back((t - .2) / .4)
            c.save(); c.translate(760, 1100); c.scale(sc * kk, sc * kk); c.set_source_surface(im, -im.get_width() / 2, -im.get_height() / 2); c.paint(); c.restore()
        texto(c, 'SÍGUENOS', 760, 1500, 110, AMA, anchor='c', stroke=12)

def render(guion, salida):
    G = json.load(open(guion)); lineas = G['lineas']; total = G['total']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', salida]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(int(total * FPS)):
        t = f / FPS; c = cairo.Context(surf)
        L = [l for l in lineas if l['ini'] <= t] or [lineas[0]]; l = L[-1]
        tl = t - l['ini']; d = l['fin'] - l['ini']
        # movimiento de cámara suave y distinto por escena
        z = 1 + .04 * tl / max(d, 1) * (1 if l.get('cam', 1) > 0 else -1)
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
        esc(c, l['escena'], tl, d, l.get('p', {})); c.restore()
        if tl < .12 and l is not lineas[0]:   # flash de corte
            c.set_source_rgba(1, 1, 1, 1 - tl / .12); c.paint()
        titular(c, l['palabras'], l['ini'], t, set(l.get('clave', [])))
        marco(c)
        pr.stdin.write(bytes(surf.get_data()))
    pr.stdin.close(); pr.wait()

if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2])
