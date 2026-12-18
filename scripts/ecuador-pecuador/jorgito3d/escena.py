"""Jorgito el Guayaco en 3D (Blender, Cycles). Muestra de estilo: personaje de juguete/plastilina, barrio de Guayaquil al atardecer y escenario de fama.
Uso: python escena.py --toma heroe|calle|fama|giro --out salida.png [--res 720] [--muestras 48] [--cuadros 0]
Con --cuadros N renderiza una animación de N cuadros (png numerados en la carpeta de --out)."""
import bpy, math, sys, argparse, random
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--toma", default="heroe"); ap.add_argument("--out", default="/tmp/j3d.png")
ap.add_argument("--res", type=int, default=720); ap.add_argument("--muestras", type=int, default=48)
ap.add_argument("--cuadros", type=int, default=0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
rnd = random.Random(7)

# ---------------- materiales ----------------
def mat(nombre, col, rough=0.5, metal=0.0, sss=0.0, emis=None, ei=0.0, alpha=1.0, bump=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.05
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = ei
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if bump:  # textura de ruido para que parezca plastilina / tela
        tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = bump[0]
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump[1]
        nt.links.new(tx.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m

PIEL = mat("piel", (0.42, 0.24, 0.14), 0.55, sss=0.25, bump=(60, 0.08))
PELO = mat("pelo", (0.02, 0.018, 0.016), 0.45, bump=(200, 0.3))
RAPADO = mat("rapado", (0.12, 0.08, 0.06), 0.8, bump=(300, 0.4))
BLANCO = mat("blanco", (0.95, 0.95, 0.93), 0.25)
NEGRO = mat("negro", (0.01, 0.01, 0.012), 0.2)
BOCA = mat("boca", (0.25, 0.03, 0.04), 0.5)
DIENTES = mat("dientes", (0.97, 0.96, 0.9), 0.2)
ORO = mat("oro", (1.0, 0.72, 0.28), 0.2, metal=1.0)
PLATA = mat("plata", (0.9, 0.9, 0.92), 0.15, metal=1.0)
CAMISETA = mat("camiseta", (0.025, 0.025, 0.03), 0.8, bump=(120, 0.15))
ROJO = mat("rojo", (0.75, 0.04, 0.06), 0.45)
JEAN = mat("jean", (0.06, 0.1, 0.22), 0.8, bump=(150, 0.25))
ZAPA = mat("zapa", (0.92, 0.92, 0.9), 0.4)
PAJA = mat("paja", (0.85, 0.6, 0.2), 0.7, bump=(40, 0.6))
PALO = mat("palo", (0.45, 0.25, 0.1), 0.5)

def obj_activo(): return bpy.context.active_object
def suave(o, niv=2):
    m = o.modifiers.new("s", "SUBSURF"); m.levels = niv; m.render_levels = niv
    bpy.ops.object.shade_smooth() if bpy.context.active_object == o else None
    for p in o.data.polygons: p.use_smooth = True
    return o
def esfera(loc, esc, m, nombre="e", seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = obj_activo(); o.name = nombre; o.scale = esc; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def cil(loc, r, h, m, rot=(0, 0, 0), nombre="c", v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = obj_activo(); o.name = nombre; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def caja(loc, esc, m, nombre="b", bev=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = obj_activo(); o.name = nombre; o.scale = esc; o.data.materials.append(m)
    if bev:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = 3
    return o
def capsula(p0, p1, r, m, nombre="cap"):  # brazo/pierna redondeado entre dos puntos
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cil((p0 + p1) / 2, r, d.length, m, nombre=nombre)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    esfera(p0, (r, r, r), m, nombre + "_a", 24); esfera(p1, (r, r, r), m, nombre + "_b", 24)
    return o
def padre(hijos, nombre):
    e = bpy.data.objects.new(nombre, None); S.collection.objects.link(e)
    for h in hijos: h.parent = e
    return e

# ---------------- Jorgito (de juguete, proporciones de caricatura, con su peinado, cadena, aretes) ----------------
def jorgito(base=(0, 0, 0), escobas=True):
    P = []
    x0, y0, z0 = base
    # cabeza grande
    cab = esfera((x0, y0, z0 + 1.55), (0.36, 0.33, 0.38), PIEL, "cabeza", 64); P.append(cab)
    P.append(esfera((x0, y0 - 0.02, z0 + 1.38), (0.3, 0.28, 0.2), PIEL, "mejillas", 48))  # quijada/mejillas
    # orejas + aretes de oro
    for s in (-1, 1):
        P.append(esfera((x0 + s * 0.35, y0 + 0.02, z0 + 1.55), (0.05, 0.08, 0.1), PIEL, "oreja"))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.008, location=(x0 + s * 0.37, y0 - 0.01, z0 + 1.45), rotation=(0, math.pi / 2, 0))
        t = obj_activo(); t.data.materials.append(ORO); P.append(t)
    # pelo: lados rapados + cresta de puntas (su peinado)
    rap = esfera((x0, y0 + 0.02, z0 + 1.62), (0.365, 0.335, 0.33), RAPADO, "rapado", 48)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in rap.data.vertices:  # deja solo el casquete de arriba y atrás
        v.select = (v.co.z < -0.1) or (v.co.y < -0.6 and v.co.z < 0.6)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    P.append(rap)
    cen = Vector((x0, y0, z0 + 1.55))
    for i in range(13):
        ang = math.radians(48 + 125 * i / 12)  # desde lo alto de la frente hacia la nuca
        for dx in (-0.06, 0.0, 0.06):
            p = cen + Vector((dx, -0.33 * math.cos(ang) * 0.97, 0.38 * math.sin(ang) * 0.97 + 0.02))
            d = (p - cen).normalized() + Vector((dx * 4, 0, 0.35)); d.normalize()
            h = (0.2 if dx == 0 else 0.15) + 0.07 * math.sin(i / 12 * math.pi) + rnd.uniform(-0.02, 0.02)
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.05, radius2=0.003, depth=h, location=p + d * h * 0.4)
            c = obj_activo(); c.data.materials.append(PELO)
            c.rotation_mode = "QUATERNION"; c.rotation_quaternion = d.to_track_quat("Z", "Y")
            for pp in c.data.polygons: pp.use_smooth = True
            P.append(c)
    # ojos (expresivos, con brillo) y cejas
    for s in (-1, 1):
        P.append(esfera((x0 + s * 0.13, y0 - 0.29, z0 + 1.6), (0.075, 0.05, 0.085), BLANCO, "ojo"))
        P.append(esfera((x0 + s * 0.125, y0 - 0.335, z0 + 1.595), (0.038, 0.02, 0.045), NEGRO, "pupila"))
        P.append(esfera((x0 + s * 0.112, y0 - 0.352, z0 + 1.615), (0.012, 0.006, 0.012), BLANCO, "brillo", 12))
        cj = cil((x0 + s * 0.14, y0 - 0.31, z0 + 1.715), 0.018, 0.13, PELO, rot=(0, math.pi / 2, s * -0.25), nombre="ceja"); P.append(cj)
    # nariz
    P.append(esfera((x0, y0 - 0.36, z0 + 1.5), (0.06, 0.05, 0.05), PIEL, "nariz"))
    # sonrisa grande con dientes (su marca)
    bo = esfera((x0, y0 - 0.3, z0 + 1.385), (0.15, 0.05, 0.065), BOCA, "boca"); P.append(bo)
    P.append(caja((x0, y0 - 0.333, z0 + 1.405), (0.115, 0.02, 0.026), DIENTES, "dientes", bev=0.012))
    P.append(esfera((x0, y0 - 0.3, z0 + 1.445), (0.16, 0.06, 0.03), PIEL, "labio"))
    # cuello y torso con camiseta negra y estampado rojo
    P.append(cil((x0, y0, z0 + 1.14), 0.1, 0.12, PIEL, nombre="cuello"))
    tor = esfera((x0, y0, z0 + 0.85), (0.32, 0.24, 0.34), CAMISETA, "torso", 48); P.append(tor)
    est = esfera((x0 - 0.05, y0 - 0.215, z0 + 0.8), (0.17, 0.035, 0.13), ROJO, "estampado"); P.append(est)
    # cadena de plata con medalla roja
    for i in range(26):
        a = math.pi * (0.1 + 0.8 * i / 25)
        x = x0 + 0.21 * math.cos(a); y = y0 - 0.16 - 0.08 * math.sin(a); z = z0 + 1.1 - 0.32 * math.sin(a) ** 1.6
        bpy.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.006, location=(x, y, z), rotation=(math.pi / 2 * (i % 2), 0.3, a))
        t = obj_activo(); t.data.materials.append(PLATA); P.append(t)
    P.append(cil((x0, y0 - 0.265, z0 + 0.72), 0.06, 0.02, PLATA, rot=(math.pi / 2, 0, 0), nombre="medalla"))
    P.append(cil((x0, y0 - 0.277, z0 + 0.72), 0.045, 0.01, ROJO, rot=(math.pi / 2, 0, 0), nombre="medalla_r"))
    # mangas, brazos y manos (izquierdo abajo con pulsera, derecho arriba sosteniendo escobas)
    for s in (-1, 1):
        P.append(esfera((x0 + s * 0.3, y0, z0 + 1.0), (0.12, 0.12, 0.12), CAMISETA, "manga"))
    P.append(capsula((x0 - 0.36, y0, z0 + 0.95), (x0 - 0.42, y0 - 0.05, z0 + 0.62), 0.065, PIEL, "brazoI"))
    P.append(esfera((x0 - 0.43, y0 - 0.06, z0 + 0.55), (0.08, 0.07, 0.085), PIEL, "manoI"))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.072, minor_radius=0.012, location=(x0 - 0.42, y0 - 0.05, z0 + 0.66))
    t = obj_activo(); t.data.materials.append(PLATA); P.append(t)
    P.append(capsula((x0 + 0.36, y0, z0 + 0.98), (x0 + 0.46, y0 - 0.05, z0 + 1.3), 0.065, PIEL, "brazoD"))
    P.append(esfera((x0 + 0.47, y0 - 0.06, z0 + 1.36), (0.08, 0.07, 0.085), PIEL, "manoD"))
    # cadera y piernas cortas en jean, zapatillas blancas
    P.append(esfera((x0, y0, z0 + 0.55), (0.27, 0.21, 0.13), JEAN, "cadera"))
    for s in (-1, 1):
        P.append(capsula((x0 + s * 0.12, y0, z0 + 0.5), (x0 + s * 0.13, y0, z0 + 0.17), 0.09, JEAN, "pierna"))
        z = esfera((x0 + s * 0.13, y0 - 0.06, z0 + 0.07), (0.1, 0.16, 0.07), ZAPA, "zapa"); P.append(z)
        P.append(caja((x0 + s * 0.13, y0 - 0.06, z0 + 0.015), (0.1, 0.16, 0.015), ROJO, "suela", bev=0.01))
    # atado de escobas al hombro
    if escobas:
        for k in range(4):
            dx = (k - 1.5) * 0.06
            P.append(cil((x0 + 0.5 + dx, y0 + 0.02 + k * 0.02, z0 + 1.6), 0.018, 1.5, PALO, rot=(0.15, -0.35, 0), nombre="palo"))
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.13, radius2=0.04, depth=0.35,
                                            location=(x0 + 0.78 + dx, y0 + 0.13 + k * 0.02, z0 + 2.3), rotation=(math.pi + 0.15, -0.35, 0))
            c = obj_activo(); c.data.materials.append(PAJA)
            for p in c.data.polygons: p.use_smooth = True
            P.append(c)
    for o in P:
        if o.type == "MESH" and o.name.startswith(("cabeza", "torso", "cadera", "mejillas")):
            suave(o, 1)
    return padre(P, "Jorgito")

# ---------------- barrio de Guayaquil (suburbio con cerro Santa Ana y faro) ----------------
COLORES = [(0.95, 0.45, 0.25), (0.25, 0.6, 0.85), (0.98, 0.8, 0.3), (0.45, 0.75, 0.4), (0.9, 0.55, 0.7), (0.95, 0.93, 0.85), (0.4, 0.8, 0.85)]
def barrio():
    suelo = caja((0, 4, -0.05), (30, 30, 0.05), mat("asfalto", (0.12, 0.12, 0.13), 0.85, bump=(30, 0.3)))
    vereda = caja((0, 3.2, 0.06), (30, 0.9, 0.06), mat("vereda", (0.55, 0.53, 0.5), 0.9, bump=(40, 0.4)))
    linea = mat("linea", (0.95, 0.85, 0.3), 0.6)
    for i in range(-8, 9): caja((i * 2.2, 0.2, 0.005), (0.5, 0.05, 0.005), linea)
    zinc = mat("zinc", (0.6, 0.62, 0.65), 0.35, metal=0.8, bump=(4, 0.5))
    reja = mat("reja", (0.08, 0.08, 0.09), 0.4, metal=0.5)
    vidrio = mat("ventana", (0.05, 0.07, 0.1), 0.1, emis=(1.0, 0.7, 0.35), ei=0.0)
    x = -14
    while x < 14:
        w = rnd.uniform(2.6, 3.6); h = rnd.uniform(2.6, 5.0); c = rnd.choice(COLORES)
        caja((x + w / 2, 5.6, h / 2), (w / 2 - 0.05, 2.0, h / 2), mat("casa", c, 0.75, bump=(25, 0.25)), bev=0.04)
        caja((x + w / 2, 5.3, h + 0.08), (w / 2 + 0.15, 2.4, 0.04), zinc, rot=(rnd.uniform(-0.08, 0.08), 0, 0))
        for k in range(int(h // 1.6)):
            caja((x + w / 2 - 0.6, 3.58, 1.2 + k * 1.5), (0.4, 0.03, 0.45), vidrio)
            for b in range(4): cil((x + w / 2 - 0.9 + b * 0.2, 3.55, 1.2 + k * 1.5), 0.012, 0.9, reja)
        caja((x + w / 2 + 0.7, 3.58, 0.9), (0.4, 0.03, 0.9), mat("puerta", (0.3, 0.15, 0.08), 0.6))
        x += w + rnd.uniform(0.0, 0.2)
    # postes y cables
    poste = mat("poste", (0.6, 0.58, 0.55), 0.8)
    for px in (-9, -2, 5, 12):
        cil((px, 3.0, 3.5), 0.09, 7, poste); caja((px, 3.0, 6.6), (0.8, 0.05, 0.05), poste)
    cable = mat("cable", (0.02, 0.02, 0.02), 0.5)
    for zz in (6.5, 6.2, 5.9):
        cv = bpy.data.curves.new("cable", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = 0.012
        sp = cv.splines.new("POLY"); pts = [(-9, 3, zz)]
        for a, b in ((-9, -2), (-2, 5), (5, 12)):
            pts += [((a + b) / 2, 3, zz - 0.5), (b, 3, zz)]
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new("cable", cv); o.data.materials.append(cable); S.collection.objects.link(o)
    # cerro Santa Ana con casitas de colores y el faro arriba
    cerro = esfera((3, 40, -8), (22, 12, 20), mat("cerro", (0.25, 0.45, 0.22), 0.9, bump=(3, 0.6)), "cerro", 64)
    for i in range(260):
        th = rnd.uniform(-1.0, 1.0); ph = rnd.uniform(0.05, 1.35)
        px = 3 + 22.2 * math.cos(ph) * math.sin(th); py = 40 - 12.2 * math.cos(ph) * math.cos(th); pz = -8 + 20.2 * math.sin(ph)
        if pz > 0.5: caja((px, py, pz), (0.45, 0.35, 0.35), mat("cas", rnd.choice(COLORES), 0.8), rot=(0, 0, th * 0.5))
    blanco = mat("faroB", (0.95, 0.95, 0.95), 0.5); azul = mat("faroA", (0.15, 0.4, 0.8), 0.5)
    for k in range(5): cil((3, 40, 11.8 + k * 0.6), 0.45 - k * 0.03, 0.6, blanco if k % 2 == 0 else azul)
    cil((3, 40, 15.0), 0.35, 0.5, mat("luzfaro", (1, 0.9, 0.6), 0.2, emis=(1, 0.85, 0.5), ei=8))
    # banderines celeste y blanco cruzando la calle
    cel = mat("celeste", (0.3, 0.7, 0.92), 0.6)
    for i in range(30):
        t = i / 29; x = -10 + 20 * t; z = 5.4 - 0.9 * math.sin(math.pi * t)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.2, depth=0.02, location=(x, 2.0, z - 0.2), rotation=(math.pi / 2, 0, math.pi))
        c = obj_activo(); c.data.materials.append(cel if i % 2 else BLANCO)

def cielo(atardecer=True):
    w = bpy.data.worlds.new("cielo"); S.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    if atardecer:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
        e = ramp.color_ramp.elements
        e[0].position = 0.0; e[0].color = (1.0, 0.45, 0.15, 1); e[1].position = 0.45; e[1].color = (0.12, 0.3, 0.75, 1)
        m = ramp.color_ramp.elements.new(0.12); m.color = (0.95, 0.6, 0.45, 1)
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
    else:
        bg.inputs["Color"].default_value = (0.01, 0.008, 0.02, 1); bg.inputs["Strength"].default_value = 1

def luz(tipo, loc, rot, energia, col, tam=1.0, nombre="luz", spot=None):
    ld = bpy.data.lights.new(nombre, tipo); ld.energy = energia; ld.color = col
    if tipo == "SUN": ld.angle = math.radians(3)
    elif tipo == "AREA": ld.size = tam
    elif tipo == "SPOT": ld.spot_size = spot or math.radians(30); ld.spot_blend = 0.4; ld.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, ld); o.location = loc; o.rotation_euler = rot; S.collection.objects.link(o); return o

def camara(loc, mira, lente=50, foco=None, f=2.8):
    cd = bpy.data.cameras.new("cam"); cd.lens = lente; cd.sensor_width = 36
    o = bpy.data.objects.new("cam", cd); S.collection.objects.link(o); o.location = loc
    d = Vector(mira) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if foco is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = foco; cd.dof.aperture_fstop = f
    S.camera = o; return o

def escenario_fama():
    piso = caja((0, 0, -0.05), (20, 20, 0.05), mat("piso", (0.05, 0.04, 0.08), 0.15, metal=0.3))
    caja((0, 6, 4), (20, 0.1, 6), mat("fondo", (0.04, 0.03, 0.09), 0.6))
    # letrero de luces "593" de bombillos y luces de escenario
    bomb = mat("bombillo", (1, 0.8, 0.4), 0.2, emis=(1, 0.78, 0.4), ei=25)
    pat = {"5": ["111", "100", "111", "001", "111"], "9": ["111", "101", "111", "001", "111"], "3": ["111", "001", "111", "001", "111"]}
    for d, ch in enumerate("593"):
        for r, fila in enumerate(pat[ch]):
            for cc, v in enumerate(fila):
                if v == "1": esfera((-1.6 + d * 1.3 + cc * 0.32, 5.8, 4.6 - r * 0.32), (0.09, 0.09, 0.09), bomb, "b", 12)
    for i, x in enumerate((-4, 4)):
        luz("SPOT", (x, -3, 7), (math.radians(40), 0, math.radians(30 if x > 0 else -30)), 2500, (0.6, 0.8, 1.0), 0.3, spot=math.radians(28))
    luz("SPOT", (0, -4, 6), (math.radians(45), 0, 0), 1800, (1, 0.85, 0.6), 0.5, spot=math.radians(20))
    conf = [mat("cf%d" % i, c, 0.4) for i, c in enumerate([(1, 0.8, 0.2), (0.3, 0.7, 0.95), (1, 1, 1), (0.9, 0.2, 0.3)])]
    for i in range(120):
        caja((rnd.uniform(-3, 3), rnd.uniform(-2, 3), rnd.uniform(0.3, 4)), (0.04, 0.012, 0.025), rnd.choice(conf), rot=(rnd.random() * 6, rnd.random() * 6, rnd.random() * 6))

# ---------------- tomas ----------------
J = None
if A.toma in ("heroe", "calle", "giro"):
    barrio(); cielo(True)
    J = jorgito((0, 1.6, 0))
    luz("SUN", (0, 0, 10), (math.radians(65), 0, math.radians(-35)), 4.5, (1.0, 0.75, 0.5))
    luz("AREA", (-2.5, -1.5, 2.2), (math.radians(70), 0, math.radians(-50)), 120, (0.7, 0.85, 1.0), 2.5, "relleno")
    luz("AREA", (1.8, 3.5, 2.6), (math.radians(-60), 0, math.radians(160)), 250, (1.0, 0.7, 0.4), 1.5, "contraluz")
    if A.toma == "heroe":
        camara((0.55, -1.2, 1.05), (0.15, 1.6, 1.3), lente=38, foco=2.9, f=2.0)
    elif A.toma == "calle":
        camara((-3.5, -6.5, 2.6), (0.2, 2.5, 1.6), lente=28, foco=8.6, f=5.6)
    else:  # giro: travelling que rodea a Jorgito
        cam = camara((0, -2, 1.3), (0, 1.6, 1.2), lente=35, foco=3.4, f=2.2)
        n = max(1, A.cuadros); S.frame_start = 1; S.frame_end = n
        piv = bpy.data.objects.new("piv", None); piv.location = (0, 1.6, 1.25); S.collection.objects.link(piv)
        tr = cam.constraints.new("TRACK_TO"); tr.target = piv; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
        for f in range(1, n + 1):
            t = (f - 1) / max(1, n - 1); a = math.radians(-35 + 70 * t)
            r = 3.6 - 0.9 * t
            cam.location = (r * math.sin(a), 1.6 - r * math.cos(a), 1.0 + 0.3 * t); cam.keyframe_insert("location", frame=f)
            J.rotation_euler = (0, 0, math.sin(t * math.pi * 2) * 0.05); J.keyframe_insert("rotation_euler", frame=f)
elif A.toma == "fama":
    escenario_fama(); cielo(False)
    J = jorgito((0, 0, 0), escobas=False)
    luz("AREA", (-2, -2, 2), (math.radians(70), 0, math.radians(-40)), 80, (0.8, 0.6, 1.0), 2)
    camara((0, -3.6, 0.9), (0, 0, 1.25), lente=40, foco=3.7, f=2.0)

# ---------------- render ----------------
S.render.engine = "CYCLES"; S.cycles.device = "CPU"
S.cycles.samples = A.muestras; S.cycles.use_denoising = True
try: S.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
S.cycles.max_bounces = 6
S.render.resolution_x = A.res; S.render.resolution_y = int(A.res * 16 / 9); S.render.resolution_percentage = 100
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"
S.render.image_settings.file_format = "PNG"
if A.cuadros:
    S.render.filepath = A.out; bpy.ops.render.render(animation=True)
else:
    S.render.filepath = A.out; bpy.ops.render.render(write_still=True)
print("render listo", A.out)
