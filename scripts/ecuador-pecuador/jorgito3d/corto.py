"""Corto 3D de Jorgito el Guayaco (Blender, Cycles), 8 planos animados cuadro a cuadro.
Cada plano arma su escenario y una función pose(u, t) mueve todo; se dibuja cuadro por cuadro (sin keyframes).
Uso:
  python corto.py --tiempos tiempos3d.json --out carpeta [--res 720] [--muestras 16] [--tramo 0/16] [--fps 24]
  python corto.py --prueba P3 --out x.png --u 0.5   (un cuadro suelto de un plano, para revisar)
tiempos3d.json: {"fps":24,"planos":[{"id":"P1","ini":0.0,"fin":4.1}, ...], "chupalo":[ini,fin]}
Salida: carpeta/f00001.png ... (número de cuadro global, empezando en 1)."""
import bpy, math, sys, argparse, random, json, os, time
from mathutils import Vector, Euler

ap = argparse.ArgumentParser()
ap.add_argument("--tiempos"); ap.add_argument("--out", default="/tmp/corto")
ap.add_argument("--res", type=int, default=720); ap.add_argument("--muestras", type=int, default=20)
ap.add_argument("--tramo", default="0/1"); ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--prueba"); ap.add_argument("--u", type=float, default=0.5); ap.add_argument("--dur", type=float, default=5.0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

S = None
rnd = random.Random(7)
M = {}

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def lerpv(a, b, x): return Vector(a).lerp(Vector(b), x)
def tramo(u, a, b): return min(1, max(0, (u - a) / (b - a)))

# ---------------- base ----------------
def mat(nombre, col, rough=0.5, metal=0.0, sss=0.0, emis=None, ei=0.0, bump=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.3); b.inputs["Subsurface Scale"].default_value = 0.05
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = ei
    if bump:
        tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = bump[0]
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump[1]
        nt.links.new(tx.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m

COLORES = [(0.95, 0.45, 0.25), (0.25, 0.6, 0.85), (0.98, 0.8, 0.3), (0.45, 0.75, 0.4), (0.9, 0.55, 0.7), (0.95, 0.93, 0.85), (0.4, 0.8, 0.85)]

def nuevo():
    """Escena vacía con los materiales de siempre."""
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; rnd.seed(7); M.clear()
    M.update(
        PIEL=mat("piel", (0.42, 0.24, 0.14), 0.55, sss=0.25, bump=(60, 0.08)),
        PELO=mat("pelo", (0.02, 0.018, 0.016), 0.45, bump=(200, 0.3)),
        RAPADO=mat("rapado", (0.12, 0.08, 0.06), 0.8, bump=(300, 0.4)),
        BLANCO=mat("blanco", (0.95, 0.95, 0.93), 0.25), NEGRO=mat("negro", (0.01, 0.01, 0.012), 0.2),
        BOCA=mat("boca", (0.25, 0.03, 0.04), 0.5), DIENTES=mat("dientes", (0.97, 0.96, 0.9), 0.2),
        ORO=mat("oro", (1.0, 0.72, 0.28), 0.2, metal=1.0), PLATA=mat("plata", (0.9, 0.9, 0.92), 0.15, metal=1.0),
        CAMISETA=mat("camiseta", (0.025, 0.025, 0.03), 0.8, bump=(120, 0.15)), ROJO=mat("rojo", (0.75, 0.04, 0.06), 0.45),
        JEAN=mat("jean", (0.06, 0.1, 0.22), 0.8, bump=(150, 0.25)), ZAPA=mat("zapa", (0.92, 0.92, 0.9), 0.4),
        PAJA=mat("paja", (0.85, 0.6, 0.2), 0.7, bump=(40, 0.6)), PALO=mat("palo", (0.45, 0.25, 0.1), 0.5),
        TINTA=mat("tinta", (0.05, 0.03, 0.03), 0.6),
    )
    M["COL"] = [mat("col%d" % i, c, 0.75, bump=(25, 0.25)) for i, c in enumerate(COLORES)]

def act(): return bpy.context.active_object
def lisa(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
def suave(o, n=1):
    m = o.modifiers.new("s", "SUBSURF"); m.levels = n; m.render_levels = n; return o
def esfera(loc, esc, m, nombre="e", seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = act(); o.name = nombre; o.scale = esc; o.data.materials.append(m); return lisa(o)
def cil(loc, r, h, m, rot=(0, 0, 0), nombre="c", v=28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = act(); o.name = nombre; o.data.materials.append(m); return lisa(o)
def caja(loc, esc, m, nombre="b", bev=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = act(); o.name = nombre; o.scale = esc; o.data.materials.append(m)
    if bev:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = 3
    return o
def cono(loc, r1, r2, h, m, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = act(); o.data.materials.append(m); return lisa(o)
def toro(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot)
    o = act(); o.data.materials.append(m); return lisa(o)
def capsula(p0, p1, r, m, nombre="cap"):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cil((p0 + p1) / 2, r, d.length, m, nombre=nombre)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return [o, esfera(p0, (r, r, r), m, nombre + "a", 20), esfera(p1, (r, r, r), m, nombre + "b", 20)]
def vacio(nombre, loc=(0, 0, 0), padre=None):
    e = bpy.data.objects.new(nombre, None); S.collection.objects.link(e); e.location = loc
    if padre: e.parent = padre
    return e
def colgar(objs, padre):
    """Cuelga objetos de un pivote conservando su posición en el mundo (el pivote no está rotado aún)."""
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy(); o.parent = padre; o.matrix_parent_inverse = padre.matrix_world.inverted(); o.matrix_world = mw

# ---------------- Jorgito con pivotes (cabeza, brazos, piernas) ----------------
class Figura:
    def __init__(self, raiz, piv): self.raiz = raiz; self.piv = piv
    def brazo(self, lado, alza, adelante=0.0):  # lado 'I' o 'D'; alza en radianes (0 = abajo)
        p = self.piv["brazo" + lado]; s = 1 if lado == "I" else -1
        p.rotation_euler = (adelante, s * alza, 0)
    def pierna(self, lado, a): self.piv["pierna" + lado].rotation_euler = (a, 0, 0)
    def cabeza(self, x=0.0, z=0.0, y=0.0): self.piv["cabeza"].rotation_euler = (x, y, z)

def jorgito(base=(0, 0, 0), escobas=True, coleccion=None):
    x0, y0, z0 = 0, 0, 0
    G = {k: [] for k in ("cuerpo", "cabeza", "brazoI", "brazoD", "piernaI", "piernaD")}
    g = G["cabeza"]
    g.append(suave(esfera((0, 0, 1.55), (0.36, 0.33, 0.38), M["PIEL"], "cabeza", 56)))
    g.append(suave(esfera((0, -0.02, 1.38), (0.3, 0.28, 0.2), M["PIEL"], "mejillas", 40)))
    for s in (-1, 1):
        g.append(esfera((s * 0.35, 0.02, 1.55), (0.05, 0.08, 0.1), M["PIEL"], "oreja", 20))
        g.append(toro((s * 0.37, -0.01, 1.45), 0.035, 0.008, M["ORO"], rot=(0, math.pi / 2, 0)))
    rap = esfera((0, 0.02, 1.62), (0.365, 0.335, 0.33), M["RAPADO"], "rapado", 40)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in rap.data.vertices: v.select = (v.co.z < -0.1) or (v.co.y < -0.6 and v.co.z < 0.6)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    g.append(rap)
    cen = Vector((0, 0, 1.55)); r2 = random.Random(3)
    for i in range(13):
        ang = math.radians(48 + 125 * i / 12)
        for dx in (-0.06, 0.0, 0.06):
            p = cen + Vector((dx, -0.33 * math.cos(ang) * 0.97, 0.38 * math.sin(ang) * 0.97 + 0.02))
            d = (p - cen).normalized() + Vector((dx * 4, 0, 0.35)); d.normalize()
            h = (0.2 if dx == 0 else 0.15) + 0.07 * math.sin(i / 12 * math.pi) + r2.uniform(-0.02, 0.02)
            c = cono(p + d * h * 0.4, 0.05, 0.003, h, M["PELO"], v=8)
            c.rotation_mode = "QUATERNION"; c.rotation_quaternion = d.to_track_quat("Z", "Y"); g.append(c)
    for s in (-1, 1):
        g.append(esfera((s * 0.13, -0.29, 1.6), (0.075, 0.05, 0.085), M["BLANCO"], "ojo", 24))
        g.append(esfera((s * 0.125, -0.335, 1.595), (0.038, 0.02, 0.045), M["NEGRO"], "pupila", 16))
        g.append(esfera((s * 0.112, -0.352, 1.615), (0.012, 0.006, 0.012), M["BLANCO"], "brillo", 8))
        g.append(cil((s * 0.14, -0.31, 1.715), 0.018, 0.13, M["PELO"], rot=(0, math.pi / 2, s * -0.25), nombre="ceja", v=12))
    g.append(esfera((0, -0.36, 1.5), (0.06, 0.05, 0.05), M["PIEL"], "nariz", 20))
    g.append(esfera((0, -0.3, 1.385), (0.15, 0.05, 0.065), M["BOCA"], "boca", 32))
    g.append(esfera((0, -0.335, 1.405), (0.115, 0.022, 0.03), M["DIENTES"], "dientes", 24))  # sonrisa: dientes redondeados
    g.append(esfera((0, -0.3, 1.447), (0.16, 0.06, 0.028), M["PIEL"], "labio", 32))
    c = G["cuerpo"]
    c.append(cil((0, 0, 1.14), 0.1, 0.12, M["PIEL"], nombre="cuello"))
    c.append(suave(esfera((0, 0, 0.85), (0.32, 0.24, 0.34), M["CAMISETA"], "torso", 40)))
    c.append(esfera((-0.05, -0.215, 0.8), (0.17, 0.035, 0.13), M["ROJO"], "estampado", 24))
    for i in range(22):
        a = math.pi * (0.1 + 0.8 * i / 21)
        c.append(toro((0.21 * math.cos(a), -0.16 - 0.08 * math.sin(a), 1.1 - 0.32 * math.sin(a) ** 1.6), 0.017, 0.006, M["PLATA"], rot=(math.pi / 2 * (i % 2), 0.3, a)))
    c.append(cil((0, -0.265, 0.72), 0.06, 0.02, M["PLATA"], rot=(math.pi / 2, 0, 0), nombre="medalla"))
    c.append(cil((0, -0.277, 0.72), 0.045, 0.01, M["ROJO"], rot=(math.pi / 2, 0, 0), nombre="medallaR"))
    c.append(suave(esfera((0, 0, 0.55), (0.27, 0.21, 0.13), M["JEAN"], "cadera", 32)))
    for s, k in ((-1, "I"), (1, "D")):
        c.append(esfera((s * 0.3, 0, 1.0), (0.12, 0.12, 0.12), M["CAMISETA"], "manga", 24))
    b = G["brazoI"]
    b += capsula((-0.36, 0, 0.95), (-0.42, -0.05, 0.62), 0.065, M["PIEL"], "brazoI")
    b.append(esfera((-0.43, -0.06, 0.55), (0.08, 0.07, 0.085), M["PIEL"], "manoI", 20))
    b.append(toro((-0.42, -0.05, 0.66), 0.072, 0.012, M["PLATA"]))
    bpy.ops.object.text_add(location=(-0.395, -0.108, 0.79), rotation=(math.pi / 2, -1.45, 0))  # tatuaje "Chúpalo" en el antebrazo
    tx = act(); tx.data.body = "Chúpalo"; tx.data.size = 0.045; tx.data.extrude = 0.002; tx.data.align_x = "CENTER"
    tx.data.materials.append(M["TINTA"]); b.append(tx)
    b = G["brazoD"]
    b += capsula((0.36, 0, 0.98), (0.46, -0.05, 1.3), 0.065, M["PIEL"], "brazoD")
    b.append(esfera((0.47, -0.06, 1.36), (0.08, 0.07, 0.085), M["PIEL"], "manoD", 20))
    if escobas:
        for k in range(4):
            dx = (k - 1.5) * 0.06
            b.append(cil((0.5 + dx, 0.02 + k * 0.02, 1.6), 0.018, 1.5, M["PALO"], rot=(0.15, -0.35, 0), nombre="palo", v=10))
            b.append(cono((0.78 + dx, 0.13 + k * 0.02, 2.3), 0.13, 0.04, 0.35, M["PAJA"], rot=(math.pi + 0.15, -0.35, 0), v=20))
    for s, k in ((-1, "I"), (1, "D")):
        p = G["pierna" + k]
        p += capsula((s * 0.12, 0, 0.5), (s * 0.13, 0, 0.17), 0.09, M["JEAN"], "pierna")
        p.append(esfera((s * 0.13, -0.06, 0.07), (0.1, 0.16, 0.07), M["ZAPA"], "zapa", 24))
        p.append(caja((s * 0.13, -0.06, 0.015), (0.1, 0.16, 0.015), M["ROJO"], "suela", bev=0.01))
    raiz = vacio("Jorgito")
    piv = {"cabeza": vacio("pCab", (0, 0, 1.18), raiz), "brazoI": vacio("pBI", (-0.34, 0, 0.98), raiz),
           "brazoD": vacio("pBD", (0.34, 0, 0.98), raiz), "piernaI": vacio("pPI", (-0.12, 0, 0.5), raiz),
           "piernaD": vacio("pPD", (0.12, 0, 0.5), raiz)}
    colgar(G["cuerpo"], raiz)
    for k, v in piv.items(): colgar(G[k], v)
    if coleccion:
        for o in [raiz] + list(piv.values()) + sum(G.values(), []):
            for col in list(o.users_collection): col.objects.unlink(o)
            coleccion.objects.link(o)
    raiz.location = base
    return Figura(raiz, piv)

def persona(base=(0, 0, 0), camisa=(0.2, 0.5, 0.8), piel=(0.55, 0.35, 0.22), alto=1.0, gorra=None, audifonos=False, mic=False, capucha=False):
    """Persona de juguete genérica (sin parecido con nadie real)."""
    pm = mat("piel%d" % rnd.randint(0, 99999), piel, 0.55, sss=0.2)
    cm = mat("cam%d" % rnd.randint(0, 99999), camisa, 0.8, bump=(100, 0.15))
    G = {k: [] for k in ("cuerpo", "cabeza", "brazoI", "brazoD", "piernaI", "piernaD")}
    h = alto
    G["cabeza"].append(esfera((0, 0, 1.55 * h), (0.24, 0.23, 0.27), pm, "cab", 32))
    for s in (-1, 1):
        G["cabeza"].append(esfera((s * 0.085, -0.205, 1.58 * h), (0.045, 0.03, 0.05), M["BLANCO"], "ojo", 16))
        G["cabeza"].append(esfera((s * 0.085, -0.232, 1.578 * h), (0.022, 0.012, 0.027), M["NEGRO"], "pup", 12))
    G["cabeza"].append(esfera((0, -0.2, 1.47 * h), (0.08, 0.03, 0.025), M["BOCA"], "boca", 16))
    if gorra:
        gm = mat("gorra", gorra, 0.6)
        G["cabeza"].append(esfera((0, 0.0, 1.66 * h), (0.25, 0.24, 0.16), gm, "gorra", 24))
        G["cabeza"].append(caja((0, -0.25, 1.7 * h), (0.14, 0.12, 0.012), gm, rot=(-0.15, 0, 0)))
    else:
        G["cabeza"].append(esfera((0, 0.02, 1.64 * h), (0.25, 0.24, 0.2), M["PELO"], "pelo", 24))
    if capucha:
        G["cabeza"].append(esfera((0, 0.05, 1.56 * h), (0.29, 0.28, 0.3), cm, "capucha", 24))
    if audifonos:
        am = M["NEGRO"]
        G["cabeza"].append(toro((0, 0.0, 1.62 * h), 0.27, 0.025, am, rot=(0, math.pi / 2, 0)))
        for s in (-1, 1): G["cabeza"].append(cil((s * 0.26, 0, 1.52 * h), 0.08, 0.06, am, rot=(0, math.pi / 2, 0), v=16))
    G["cuerpo"].append(suave(esfera((0, 0, 1.0 * h), (0.3, 0.2, 0.36 * h), cm, "torso", 32)))
    G["cuerpo"].append(esfera((0, 0, 0.62 * h), (0.25, 0.18, 0.12), M["JEAN"], "cadera", 24))
    for s, k in ((-1, "I"), (1, "D")):
        G["brazo" + k] += capsula((s * 0.32, 0, 1.18 * h), (s * 0.38, -0.03, 0.75 * h), 0.07, cm, "br")
        G["brazo" + k].append(esfera((s * 0.39, -0.04, 0.68 * h), (0.07, 0.07, 0.07), pm, "mano", 16))
        G["pierna" + k] += capsula((s * 0.11, 0, 0.58 * h), (s * 0.12, 0, 0.16), 0.09, M["JEAN"], "pi")
        G["pierna" + k].append(esfera((s * 0.12, -0.05, 0.07), (0.1, 0.15, 0.07), M["ZAPA"], "zapa", 16))
    if mic:
        G["brazoD"].append(cil((0.4, -0.16, 0.75 * h), 0.025, 0.25, M["NEGRO"], rot=(math.pi / 2.4, 0, 0), v=12))
        G["brazoD"].append(esfera((0.4, -0.29, 0.79 * h), (0.05, 0.05, 0.05), mat("micro", (0.5, 0.5, 0.52), 0.3, metal=0.8), "mic", 16))
    raiz = vacio("persona")
    piv = {"cabeza": vacio("pc", (0, 0, 1.3 * h), raiz), "brazoI": vacio("pbi", (-0.32, 0, 1.18 * h), raiz),
           "brazoD": vacio("pbd", (0.32, 0, 1.18 * h), raiz), "piernaI": vacio("ppi", (-0.11, 0, 0.58 * h), raiz),
           "piernaD": vacio("ppd", (0.11, 0, 0.58 * h), raiz)}
    colgar(G["cuerpo"], raiz)
    for k, v in piv.items(): colgar(G[k], v)
    raiz.location = base
    return Figura(raiz, piv)

def caminar(f, t, vel=7.0, amp=0.45):
    a = math.sin(t * vel) * amp
    f.pierna("I", a); f.pierna("D", -a)
    f.piv["brazoI"].rotation_euler = (-a * 0.6, 0.12, 0)

# ---------------- escenarios ----------------
def barrio():
    caja((0, 4, -0.05), (40, 40, 0.05), mat("asfalto", (0.12, 0.12, 0.13), 0.85, bump=(30, 0.3)))
    caja((0, 3.2, 0.06), (40, 0.9, 0.06), mat("vereda", (0.55, 0.53, 0.5), 0.9, bump=(40, 0.4)))
    linea = mat("linea", (0.95, 0.85, 0.3), 0.6)
    for i in range(-10, 11): caja((i * 2.2, 0.2, 0.005), (0.5, 0.05, 0.005), linea)
    zinc = mat("zinc", (0.6, 0.62, 0.65), 0.35, metal=0.8, bump=(4, 0.5))
    reja = mat("reja", (0.08, 0.08, 0.09), 0.4, metal=0.5)
    M["VIDRIO"] = vidrio = mat("ventana", (0.05, 0.07, 0.1), 0.1, emis=(1.0, 0.7, 0.35), ei=0.0)
    puerta = mat("puerta", (0.3, 0.15, 0.08), 0.6)
    x = -18
    while x < 18:
        w = rnd.uniform(2.6, 3.6); h = rnd.uniform(2.6, 5.0)
        caja((x + w / 2, 5.6, h / 2), (w / 2 - 0.05, 2.0, h / 2), rnd.choice(M["COL"]), bev=0.04)
        caja((x + w / 2, 5.3, h + 0.08), (w / 2 + 0.15, 2.4, 0.04), zinc, rot=(rnd.uniform(-0.08, 0.08), 0, 0))
        for k in range(int(h // 1.6)):
            caja((x + w / 2 - 0.6, 3.58, 1.2 + k * 1.5), (0.4, 0.03, 0.45), vidrio)
            for b in range(4): cil((x + w / 2 - 0.9 + b * 0.2, 3.55, 1.2 + k * 1.5), 0.012, 0.9, reja, v=6)
        caja((x + w / 2 + 0.7, 3.58, 0.9), (0.4, 0.03, 0.9), puerta)
        x += w + rnd.uniform(0.0, 0.2)
    poste = mat("poste", (0.6, 0.58, 0.55), 0.8)
    for px in (-9, -2, 5, 12):
        cil((px, 3.0, 3.5), 0.09, 7, poste, v=12); caja((px, 3.0, 6.6), (0.8, 0.05, 0.05), poste)
    cable = mat("cable", (0.02, 0.02, 0.02), 0.5)
    for zz in (6.5, 6.2, 5.9):
        cv = bpy.data.curves.new("cable", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = 0.012
        sp = cv.splines.new("POLY"); pts = [(-9, 3, zz)]
        for a, b in ((-9, -2), (-2, 5), (5, 12)): pts += [((a + b) / 2, 3, zz - 0.5), (b, 3, zz)]
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new("cable", cv); o.data.materials.append(cable); S.collection.objects.link(o)
    esfera((3, 40, -8), (22, 12, 20), mat("cerro", (0.25, 0.45, 0.22), 0.9, bump=(3, 0.6)), "cerro", 56)
    cas = [mat("cas%d" % i, c, 0.8) for i, c in enumerate(COLORES)]
    for i in range(260):
        th = rnd.uniform(-1.0, 1.0); ph = rnd.uniform(0.05, 1.35)
        px = 3 + 22.2 * math.cos(ph) * math.sin(th); py = 40 - 12.2 * math.cos(ph) * math.cos(th); pz = -8 + 20.2 * math.sin(ph)
        if pz > 0.5: caja((px, py, pz), (0.45, 0.35, 0.35), rnd.choice(cas), rot=(0, 0, th * 0.5))
    bl = mat("faroB", (0.95, 0.95, 0.95), 0.5); az = mat("faroA", (0.15, 0.4, 0.8), 0.5)
    for k in range(5): cil((3, 40, 11.8 + k * 0.6), 0.45 - k * 0.03, 0.6, bl if k % 2 == 0 else az)
    M["FARO"] = cil((3, 40, 15.0), 0.35, 0.5, mat("luzfaro", (1, 0.9, 0.6), 0.2, emis=(1, 0.85, 0.5), ei=8))
    cel = mat("celeste", (0.3, 0.7, 0.92), 0.6)
    for i in range(30):
        t = i / 29; x = -10 + 20 * t; z = 5.4 - 0.9 * math.sin(math.pi * t)
        cono((x, 2.0, z - 0.2), 0.2, 0, 0.02, cel if i % 2 else M["BLANCO"], rot=(math.pi / 2, 0, math.pi), v=3)

def cielo(c0=(1.0, 0.45, 0.15), c1=(0.95, 0.6, 0.45), c2=(0.12, 0.3, 0.75), fuerza=1.0):
    w = bpy.data.worlds.new("cielo"); S.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*c0, 1); e[1].position = 0.45; e[1].color = (*c2, 1)
    m = ramp.color_ramp.elements.new(0.12); m.color = (*c1, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = fuerza
    return ramp, bg

def luz(tipo, loc, rot, energia, col, tam=1.0, nombre="luz", spot=None):
    ld = bpy.data.lights.new(nombre, tipo); ld.energy = energia; ld.color = col
    if tipo == "SUN": ld.angle = math.radians(3)
    elif tipo == "AREA": ld.size = tam
    elif tipo == "SPOT": ld.spot_size = spot or math.radians(30); ld.spot_blend = 0.4; ld.shadow_soft_size = tam
    elif tipo == "POINT": ld.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, ld); o.location = loc; o.rotation_euler = rot; S.collection.objects.link(o); return o

def luces_barrio(sol=4.5):
    s = luz("SUN", (0, 0, 10), (math.radians(65), 0, math.radians(-35)), sol, (1.0, 0.75, 0.5))
    luz("AREA", (-2.5, -1.5, 2.2), (math.radians(70), 0, math.radians(-50)), 120, (0.7, 0.85, 1.0), 2.5, "relleno")
    luz("AREA", (1.8, 3.5, 2.6), (math.radians(-60), 0, math.radians(160)), 250, (1.0, 0.7, 0.4), 1.5, "contraluz")
    return s

class Cam:
    def __init__(self, lente=35, f=2.8):
        cd = bpy.data.cameras.new("cam"); cd.lens = lente; cd.sensor_width = 36
        self.o = bpy.data.objects.new("cam", cd); S.collection.objects.link(self.o); S.camera = self.o
        cd.dof.use_dof = True; cd.dof.aperture_fstop = f
    def pon(self, loc, mira, lente=None, f=None, roll=0.0):
        self.o.location = loc; d = Vector(mira) - Vector(loc)
        q = d.to_track_quat("-Z", "Y"); e = q.to_euler(); e.rotate_axis("Z", roll); self.o.rotation_euler = e
        self.o.data.dof.focus_distance = d.length
        if lente: self.o.data.lens = lente
        if f: self.o.data.dof.aperture_fstop = f

def celular(loc, pantalla):
    cuerpo = caja(loc, (0.09, 0.012, 0.18), M["NEGRO"], "cel", bev=0.03)
    pan = caja(Vector(loc) + Vector((0, -0.0135, 0)), (0.078, 0.002, 0.165), pantalla, "pan")
    raiz = vacio("celR", loc); colgar([cuerpo, pan], raiz); return raiz

# ---------------- planos ----------------
# Cada plano: arma() -> estado; pose(st, u, t, d) coloca todo para la fracción u del plano (t segundos, d duración).
def P1_arma():
    barrio(); cielo(); luces_barrio()
    st = {"j": jorgito((-2.4, 1.6, 0)), "cam": Cam(26, 4.0)}
    return st
def P1_pose(st, u, t, d):
    j = st["j"]; w = ease(tramo(u, 0.0, 0.72))
    x = lerp(-2.4, 0.2, w); j.raiz.location = (x, 1.6, abs(math.sin(t * 7)) * 0.03 * (1 - tramo(u, 0.68, 0.75)))
    girar = ease(tramo(u, 0.7, 0.85)); j.raiz.rotation_euler = (0, 0, lerp(math.radians(55), 0, girar))
    if u < 0.74: caminar(j, t)
    else:
        j.pierna("I", 0); j.pierna("D", 0)
        j.brazo("I", lerp(0.1, 2.3, ease(tramo(u, 0.78, 0.86))) + 0.3 * math.sin(t * 12) * tramo(u, 0.86, 0.9))
    j.cabeza(z=0.1 * math.sin(t * 2))
    c = ease(u)
    st["cam"].pon(lerpv((-3.8, -5.6, 2.4), (-0.7, -3.2, 1.3), c), (x * 0.9, 1.9, lerp(1.6, 1.35, c)), lente=lerp(26, 32, c))

def P2_arma():
    barrio(); cielo(); luces_barrio()
    st = {"j": jorgito((0, 1.6, 0)), "y": persona((-3.2, 1.1, 0), camisa=(0.95, 0.55, 0.12), gorra=(0.1, 0.1, 0.12), mic=True), "cam": Cam(40, 2.4)}
    return st
def P2_pose(st, u, t, d):
    j, y = st["j"], st["y"]; ch = st.get("ch", (0.8, 1.0))
    w = ease(tramo(u, 0.0, 0.35)); y.raiz.location = (lerp(-3.2, -0.95, w), 1.15, 0)
    y.raiz.rotation_euler = (0, 0, math.radians(lerp(90, 70, w)))
    if w < 1: caminar(y, t, 8, 0.4)
    else: y.pierna("I", 0); y.pierna("D", 0)
    y.brazo("D", lerp(0.2, 0.9, ease(tramo(u, 0.3, 0.45))), adelante=-0.4 * ease(tramo(u, 0.3, 0.45)))
    j.raiz.rotation_euler = (0, 0, math.radians(lerp(0, -35, ease(tramo(u, 0.25, 0.45)))))
    j.cabeza(x=0.08 * math.sin(t * 3), z=0.1 * ease(tramo(u, 0.4, 0.6)))
    if u < ch[0]:
        c = ease(tramo(u, 0, ch[0]))
        st["cam"].pon(lerpv((-2.6, -1.0, 1.7), (-1.9, 0.0, 1.65), c), (0, 1.6, 1.45), lente=lerp(34, 42, c), f=2.4)
        j.raiz.location = (0, 1.6, 0); j.brazo("I", 0.1)
    else:  # "¡CHÚPALO!": acercamiento rápido a su cara, salto y brazo arriba
        c = ease(tramo(u, ch[0], ch[0] + (ch[1] - ch[0]) * 0.3))
        st["cam"].pon(lerpv((-1.9, 0.0, 1.65), (-0.75, -0.15, 1.55), c), (0, 1.6, 1.45), lente=lerp(42, 40, c), f=2.0,
                      roll=0.06 * math.sin(t * 40) * (1 - c * 0.5))
        k = tramo(u, ch[0], ch[1]); j.raiz.location = (0, 1.6, 0.18 * math.sin(math.pi * min(1, k * 1.6)))
        j.brazo("I", lerp(0.1, 2.7, ease(k * 2)))

def P3_arma():
    barrio(); r, bg = cielo((0.95, 0.35, 0.2), (0.7, 0.4, 0.5), (0.08, 0.12, 0.4)); luces_barrio(3.0)
    M["VIDRIO"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3
    st = {"j": jorgito((0, 1.6, 0)), "cam": Cam(35, 2.2), "cels": []}
    pm = [mat("pan%d" % i, (0.1, 0.1, 0.1), 0.2, emis=c, ei=2.2) for i, c in enumerate([(0.3, 0.75, 1), (1, 0.3, 0.45), (0.4, 1, 0.55), (1, 0.8, 0.3)])]
    rr = random.Random(11)
    for i in range(22):
        st["cels"].append((celular((0, 1.6, 1), rr.choice(pm)), rr.uniform(0, 6.28), rr.uniform(0.85, 1.6), rr.uniform(0.6, 2.5), rr.uniform(0.5, 1.1) * rr.choice((-1, 1))))
    return st
def P3_pose(st, u, t, d):
    j = st["j"]
    ca = math.radians(lerp(-40, 40, ease(u))); cr = lerp(3.8, 2.9, ease(u))
    cp = Vector((cr * math.sin(ca), 1.6 - cr * math.cos(ca), lerp(1.0, 1.5, u)))
    for i, (c, a0, rad, z, vel) in enumerate(st["cels"]):
        sal = ease(tramo(u, 0.02 + i * 0.012, 0.25 + i * 0.012))  # salen de su mano y se van alrededor
        a = a0 + vel * t
        p = lerpv((0.45, 1.5, 1.35), (rad * math.cos(a), 1.6 + rad * math.sin(a), z + 0.1 * math.sin(t * 2 + i)), sal)
        c.location = p; c.scale = [lerp(0.5, 1.25, sal)] * 3
        c.rotation_mode = "QUATERNION"  # la pantalla mira a la cámara, con un bamboleo
        c.rotation_quaternion = (cp - p).to_track_quat("-Y", "Z") @ Euler((0.25 * math.sin(t * 2 + i), 0, 0.3 * math.sin(t * 1.5 + i))).to_quaternion()
    j.brazo("I", 2.3 + 0.35 * math.sin(t * 10) * tramo(u, 0.5, 0.55))
    j.raiz.location = (0, 1.6, 0.04 * abs(math.sin(t * 5)))
    j.cabeza(z=0.15 * math.sin(t * 1.3))
    st["cam"].pon(cp, (0, 1.6, 1.3), lente=32)

def P4_arma():
    cielo((0.85, 0.9, 1.0), (0.6, 0.78, 0.98), (0.2, 0.45, 0.9), 1.2)
    luz("SUN", (0, 0, 10), (math.radians(40), 0, math.radians(-25)), 5.0, (1.0, 0.95, 0.85))
    luz("AREA", (-3, -3, 3), (math.radians(60), 0, math.radians(-45)), 150, (0.8, 0.9, 1.0), 3)
    caja((0, 0, -0.05), (60, 60, 0.05), mat("plaza", (0.5, 0.47, 0.42), 0.9, bump=(20, 0.3)))
    verde = mat("monte", (0.2, 0.42, 0.2), 0.9, bump=(2, 0.7)); cafe = mat("monte2", (0.35, 0.38, 0.22), 0.9, bump=(2, 0.7))
    for x, y, sx, sz, m in ((-20, 45, 26, 22, verde), (14, 55, 30, 30, cafe), (40, 40, 20, 16, verde), (-45, 50, 22, 18, cafe)):
        esfera((x, y, -4), (sx, 12, sz), m, "monte", 40)
    nube = mat("nube", (1, 1, 1), 0.9)
    for i in range(6): esfera((rnd.uniform(-30, 30), 50, rnd.uniform(18, 26)), (rnd.uniform(3, 6), 2, rnd.uniform(1, 1.6)), nube, "nube", 20)
    # teleférico: cables y cabina roja que sube
    cab_m = mat("cable2", (0.05, 0.05, 0.05), 0.5)
    p0, p1 = Vector((6, 6, 4)), Vector((-14, 46, 26))
    for dx in (0, 0.5):
        o = cil((p0 + p1) / 2 + Vector((dx, 0, 0)), 0.025, (p1 - p0).length, cab_m, v=6)
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (p1 - p0).to_track_quat("Z", "Y")
    cil((6, 6, 2), 0.25, 4, mat("torre", (0.7, 0.7, 0.72), 0.5, metal=0.5))
    cabina = caja((0, 0, 0), (0.9, 0.7, 0.7), mat("cabina", (0.85, 0.12, 0.1), 0.35), bev=0.15)
    vid = caja((0, -0.71, 0.15), (0.7, 0.02, 0.3), mat("vidcab", (0.15, 0.2, 0.25), 0.05, metal=0.3))
    cr = vacio("cabinaR"); colgar([cabina, vid], cr)
    st = {"cab": (cr, p0, p1), "cam": Cam(28, 3.2)}
    st["s"] = persona((0, 1.6, 0), camisa=(0.15, 0.17, 0.22), piel=(0.32, 0.2, 0.13), alto=1.15, audifonos=True, capucha=True)
    st["j"] = jorgito((0, 1.6, 0), escobas=False); st["j"].raiz.scale = (0.72, 0.72, 0.72)
    st["g"] = []
    rr = random.Random(5)
    for i in range(34):
        a = rr.uniform(0, 6.28); r = rr.uniform(1.6, 5.5)
        x, y = r * math.cos(a), 1.6 + abs(r * math.sin(a)) * (1 if rr.random() < 0.8 else -0.4)
        if abs(x) < 1.3 and y < 1.2: continue
        g = persona((x, y, 0), camisa=rr.choice(COLORES), piel=rr.choice([(0.55, 0.35, 0.22), (0.4, 0.25, 0.15), (0.7, 0.5, 0.35)]),
                    alto=rr.uniform(0.9, 1.1), gorra=rr.choice([None, None, (0.9, 0.8, 0.1), (0.1, 0.2, 0.7)]))
        g.raiz.rotation_euler = (0, 0, math.atan2(1.6 - y, -x) + math.pi / 2)
        st["g"].append((g, rr.uniform(0, 6.28), rr.uniform(0.6, 1.4)))
    return st
def P4_pose(st, u, t, d):
    cr, p0, p1 = st["cab"]; k = 0.25 + 0.3 * u; cr.location = p0.lerp(p1, k) + Vector((0.25, 0, -1.0))
    s, j = st["s"], st["j"]
    sube = ease(tramo(u, 0.05, 0.3)); rebote = 0.08 * abs(math.sin(t * 5)) * sube
    s.raiz.location = (0, 1.6, rebote)
    for lado in ("I", "D"): s.brazo(lado, lerp(0.2, 2.6, sube))
    j.raiz.location = (0, 1.62, lerp(0.0, 1.38 * 1.15 - 0.36, sube) + rebote * 1.2)
    j.raiz.rotation_euler = (0, 0, 0.1 * math.sin(t * 1.5))
    j.pierna("I", -1.2 * sube); j.pierna("D", -1.2 * sube)
    j.brazo("I", 2.4 + 0.4 * math.sin(t * 11)); j.brazo("D", 2.0 + 0.3 * math.sin(t * 9 + 1))
    j.cabeza(z=0.2 * math.sin(t * 2))
    if u < 0.3:  # antes de subirlo: Jorgito al lado
        j.raiz.location = (lerp(0.7, 0, sube), lerp(1.4, 1.62, sube), j.raiz.location.z)
    for g, ph, vel in st["g"]:
        g.raiz.location.z = 0.12 * abs(math.sin(t * 6 * vel + ph)); g.brazo("I", 2.4 + 0.3 * math.sin(t * 8 + ph)); g.brazo("D", 2.2 + 0.3 * math.sin(t * 7 + ph))
    a = math.radians(lerp(-30, 15, ease(u)))
    st["cam"].pon((5.2 * math.sin(a), 1.6 - 5.2 * math.cos(a), 0.6), (0, 1.6, 1.8), lente=lerp(26, 30, u))

def P5_arma():
    barrio()
    r, bg = cielo((0.35, 0.35, 0.38), (0.3, 0.3, 0.33), (0.18, 0.2, 0.25), 0.6)
    sol = luces_barrio(0.4)
    gris = mat("nubeg", (0.12, 0.12, 0.14), 0.9, bump=(1.5, 0.5))
    nubes = [esfera((x, rnd.uniform(14, 22), rnd.uniform(8, 11)), (rnd.uniform(5, 8), 4, rnd.uniform(1.5, 2.5)), gris, "nube", 24) for x in range(-24, 26, 6)]
    agua = mat("gota", (0.7, 0.8, 0.95), 0.05)
    gotas = []
    rr = random.Random(9)
    for i in range(220):
        g = cil((rr.uniform(-4, 4), rr.uniform(-1, 4), 0), 0.006, 0.25, agua, v=5); gotas.append((g, rr.uniform(0, 7), rr.uniform(9, 12)))
    st = {"j": jorgito((0, 1.6, 0)), "cam": Cam(45, 2.0), "nubes": [(n, n.location.copy()) for n in nubes], "gotas": gotas,
          "ramp": r, "bg": bg, "sol": sol}
    return st
def P5_pose(st, u, t, d):
    k = ease(tramo(u, 0.45, 0.85))
    for n, p0 in st["nubes"]: n.location = (p0.x + (1 if p0.x > 0 else -1) * 18 * k, p0.y, p0.z + 4 * k)
    lluvia = 1 - ease(tramo(u, 0.4, 0.6))
    for g, ph, v in st["gotas"]:
        g.location.z = 7 - ((t * v + ph) % 7); g.hide_render = lluvia < 0.02 or (hash(g.name) % 100) / 100 > lluvia
    st["sol"].data.energy = lerp(0.4, 4.5, k); st["bg"].inputs["Strength"].default_value = lerp(0.6, 1.0, k)
    e = st["ramp"].color_ramp.elements
    for el, a, b in ((e[0], (0.35, 0.35, 0.38), (1.0, 0.45, 0.15)), (e[1], (0.18, 0.2, 0.25), (0.12, 0.3, 0.75))):
        el.color = (*[lerp(x, y, k) for x, y in zip(a, b)], 1)
    j = st["j"]
    j.cabeza(x=lerp(0.35, -0.08, ease(tramo(u, 0.5, 0.75))))  # cabeza gacha y luego mira arriba
    j.brazo("I", lerp(0.05, 2.5, ease(tramo(u, 0.72, 0.85))) + 0.3 * math.sin(t * 11) * tramo(u, 0.85, 0.9))
    c = ease(u)
    st["cam"].pon(lerpv((0.9, -2.2, 0.9), (0.45, -1.0, 1.25), c), (0, 1.6, 1.35), lente=lerp(40, 45, c))

def P6_arma():
    w = bpy.data.worlds.new("negro"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.008, 0.02, 1)
    caja((0, 0, -0.05), (20, 20, 0.05), mat("piso", (0.05, 0.04, 0.08), 0.15, metal=0.3))
    caja((0, 6, 4), (20, 0.1, 6), mat("fondo", (0.04, 0.03, 0.09), 0.6))
    bomb = mat("bombillo", (1, 0.8, 0.4), 0.2, emis=(1, 0.78, 0.4), ei=25)
    pat = {"5": ["111", "100", "111", "001", "111"], "9": ["111", "101", "111", "001", "111"], "3": ["111", "001", "111", "001", "111"]}
    bs = []
    for dd, ch in enumerate("593"):
        for r, fila in enumerate(pat[ch]):
            for cc, v in enumerate(fila):
                if v == "1": bs.append(esfera((-1.6 + dd * 1.3 + cc * 0.32, 5.8, 4.6 - r * 0.32), (0.09, 0.09, 0.09), bomb, "b", 10))
    focos = [luz("SPOT", (x, -3, 7), (math.radians(40), 0, math.radians(30 if x > 0 else -30)), 2500, (0.6, 0.8, 1.0), 0.3, spot=math.radians(28)) for x in (-4, 4)]
    luz("SPOT", (0, -4, 6), (math.radians(45), 0, 0), 1800, (1, 0.85, 0.6), 0.5, spot=math.radians(20))
    luz("AREA", (-2, -2, 2), (math.radians(70), 0, math.radians(-40)), 80, (0.8, 0.6, 1.0), 2)
    conf = [mat("cf%d" % i, c, 0.4) for i, c in enumerate([(1, 0.8, 0.2), (0.3, 0.7, 0.95), (1, 1, 1), (0.9, 0.2, 0.3)])]
    rr = random.Random(4)
    cf = [(caja((0, 0, 0), (0.04, 0.012, 0.025), rr.choice(conf)), rr.uniform(-3, 3), rr.uniform(-2.5, 3), rr.uniform(0, 5), rr.uniform(0.6, 1.2), rr.random() * 6) for i in range(160)]
    st = {"j": jorgito((0, 0, 0), escobas=False), "cam": Cam(40, 2.0), "focos": focos, "cf": cf, "bomb": bomb}
    return st
def P6_pose(st, u, t, d):
    for o, x, y, z0, v, r in st["cf"]:
        o.location = (x + 0.2 * math.sin(t * 2 + r), y, 5 - ((z0 + t * v) % 5)); o.rotation_euler = (t * 3 + r, t * 2 + r, r)
    for i, f in enumerate(st["focos"]): f.rotation_euler = (math.radians(40), 0, math.radians((30 if i else -30) + 15 * math.sin(t * 1.4 + i)))
    st["bomb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18 + 10 * (math.sin(t * 9) > 0)
    j = st["j"]; sal = abs(math.sin(t * 4.2))
    j.raiz.location = (0, 0, 0.16 * sal); j.brazo("I", 2.6 + 0.2 * sal); j.brazo("D", 2.6 + 0.2 * sal, adelante=0.0)
    j.pierna("I", 0.25 * sal); j.pierna("D", -0.15 * sal); j.cabeza(x=-0.1 * sal)
    c = ease(u)
    st["cam"].pon(lerpv((-1.2, -5.2, 0.7), (0.4, -3.3, 1.0), c), (0, 0, 1.25), lente=lerp(34, 40, c))

def P7_arma():
    w = bpy.data.worlds.new("int"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.04, 0.035, 1)
    caja((0, 0, -0.05), (12, 12, 0.05), mat("pisot", (0.35, 0.22, 0.12), 0.5, bump=(8, 0.2)))
    caja((0, 2.6, 2.5), (8, 0.1, 2.6), mat("pared", (0.95, 0.85, 0.3), 0.8, bump=(20, 0.2)))  # amarillo de su marca
    madera = mat("madera", (0.5, 0.3, 0.15), 0.5, bump=(15, 0.3))
    for z in (0.9, 1.7, 2.5): caja((0, 2.3, z), (3.2, 0.25, 0.03), madera, bev=0.01)
    # figuritas: copias pequeñas de Jorgito con instancias de colección
    figc = bpy.data.collections.new("FIG"); S.collection.children.link(figc)
    jorgito((0, 0, 0), escobas=True, coleccion=figc)
    bpy.context.view_layer.layer_collection.children["FIG"].exclude = True
    for z in (0.93, 1.73):
        for x in (-2.7, -1.6, -0.5, 0.6, 1.7, 2.8):
            e = bpy.data.objects.new("fig", None); e.instance_type = "COLLECTION"; e.instance_collection = figc
            e.location = (x, 2.3, z); e.scale = (0.3, 0.3, 0.3); e.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3)); S.collection.objects.link(e)
    gor = [mat("gor%d" % i, c, 0.6) for i, c in enumerate([(0.05, 0.05, 0.05), (0.8, 0.05, 0.08), (0.95, 0.8, 0.2)])]
    taza = mat("taza", (0.97, 0.97, 0.95), 0.2)
    for x in (-2.6, -1.4, -0.2, 1.0, 2.2):
        g = rnd.choice(gor); esfera((x, 2.3, 2.6), (0.22, 0.2, 0.13), g, "gorra", 24); caja((x, 2.05, 2.56), (0.13, 0.1, 0.01), g)
        cil((x + 0.5, 2.3, 2.66), 0.1, 0.25, taza)
    luz("AREA", (0, -1, 4.2), (0, 0, 0), 500, (1, 0.85, 0.6), 4)
    luz("AREA", (-3, -2.5, 2.2), (math.radians(70), 0, math.radians(-50)), 220, (0.8, 0.85, 1.0), 2.5)
    luz("SPOT", (2.5, -2.5, 3.5), (math.radians(50), 0, math.radians(40)), 700, (1, 0.7, 0.4), 0.3, spot=math.radians(35))
    st = {"j": jorgito((0.9, 0.6, 0), escobas=False), "cam": Cam(35, 2.2)}
    return st
def P7_pose(st, u, t, d):
    j = st["j"]; j.raiz.rotation_euler = (0, 0, -0.25)
    j.brazo("I", lerp(0.1, 2.2, ease(tramo(u, 0.2, 0.4))) + 0.3 * math.sin(t * 10) * tramo(u, 0.4, 0.5)); j.brazo("D", 0.15)
    j.raiz.location = (0.9, 0.6, 0.03 * abs(math.sin(t * 4))); j.cabeza(z=0.15 * math.sin(t * 1.7))
    c = ease(u)
    st["cam"].pon(lerpv((-2.6, -1.6, 1.6), (0.3, -2.1, 1.35), c), lerpv((-1.0, 2.2, 1.4), (0.8, 0.6, 1.3), c), lente=lerp(30, 36, c))

def P8_arma():
    barrio(); cielo((1.0, 0.38, 0.12), (0.95, 0.5, 0.4), (0.1, 0.22, 0.6)); luces_barrio(4.0)
    M["VIDRIO"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2
    st = {"j": jorgito((0, 1.6, 0)), "cam": Cam(30, 4.0)}
    return st
def P8_pose(st, u, t, d):
    j = st["j"]; j.brazo("I", 2.3 + 0.35 * math.sin(t * 9)); j.cabeza(z=0.08 * math.sin(t * 2))
    j.raiz.location = (0, 1.6, 0.03 * abs(math.sin(t * 4)))
    c = ease(tramo(u, 0.05, 1.0))
    st["cam"].pon(lerpv((0.2, -2.4, 1.3), (0.0, -16, 9), c), lerpv((0, 1.6, 1.35), (1.5, 12, 4), c), lente=lerp(32, 24, c), f=lerp(2.8, 8, c))

PLANOS = {k: (globals()[k + "_arma"], globals()[k + "_pose"]) for k in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8")}

def ajustes(res, muestras):
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"
    S.cycles.samples = muestras; S.cycles.use_denoising = True
    try: S.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    S.cycles.max_bounces = 5; S.render.use_persistent_data = True
    S.render.resolution_x = res; S.render.resolution_y = int(res * 16 / 9); S.render.resolution_percentage = 100
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"
    S.render.image_settings.file_format = "PNG"

def dibujar(pid, cuadros, ini, dur, fps, chupalo=None):
    """cuadros: lista de números de cuadro global a dibujar de este plano."""
    t0 = time.time(); nuevo(); arma, pose = PLANOS[pid]; st = arma(); print("armado", pid, "%.1f s" % (time.time() - t0), flush=True)
    if chupalo and pid == "P2": st["ch"] = ((chupalo[0] - ini) / dur, (chupalo[1] - ini) / dur)
    ajustes(A.res, A.muestras)
    for f in cuadros:
        t = (f - 1) / fps - ini; u = min(1, max(0, t / dur))
        pose(st, u, t, dur); bpy.context.view_layer.update()
        t0 = time.time(); S.render.filepath = os.path.join(A.out, "f%05d.png" % f); bpy.ops.render.render(write_still=True)
        print("cuadro", f, pid, "%.1f s" % (time.time() - t0), flush=True)

if A.prueba:
    nuevo(); arma, pose = PLANOS[A.prueba]; st = arma(); ajustes(A.res, A.muestras)
    pose(st, A.u, A.u * A.dur, A.dur); bpy.context.view_layer.update()
    S.render.filepath = A.out; bpy.ops.render.render(write_still=True); print("prueba lista", A.out)
else:
    T = json.load(open(A.tiempos)); fps = T.get("fps", A.fps); os.makedirs(A.out, exist_ok=True)
    total = int(round(T["planos"][-1]["fin"] * fps))
    k, n = map(int, A.tramo.split("/"))
    todos = list(range(1, total + 1)); mios = todos[k::n]  # intercalados: cada máquina toma cuadros de todo el corto
    for p in T["planos"]:
        cs = [f for f in mios if p["ini"] <= (f - 1) / fps < p["fin"]]
        if cs: dibujar(p["id"], cs, p["ini"], p["fin"] - p["ini"], fps, T.get("chupalo"))
    print("tramo listo", A.tramo, len(mios), "cuadros")
