"""Línea de tiempo del corto 3D de Jorgito desde la voz real.
Escribe: tiempos3d.json (planos para Blender, 24 fps), tiempos.json (marcas para audio y textos), voz.wav (frases en su lugar,
cadena VOZ_REDES) y capa3d.json (subtítulos karaoke, SÍ/NO y botón con Remotion).
Uso: python3 -I armar3d.py carpeta_voz salida_dir   (carpeta_voz tiene mui1..9.wav y palabras.json)"""
import json, os, re, subprocess, sys, unicodedata, difflib, wave
import numpy as np

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SR = 48000
TEXTOS = [
    "Vendía escobas en el suburbio, y una sola palabra lo volvió famoso.",
    "Un youtuber lo paró en plena calle y le hizo una pregunta.",
    "Su respuesta voló de celular en celular.",
    "Hasta James Rodríguez y Marcelo le mandaron saludos.",
    "En 2025, IShowSpeed vino a Quito, paseó con él y hasta lo cargó en hombros.",
    "Tuvo polémicas, pero él mismo dice que eso ya es cosa del pasado.",
    "Llegó a la tele con Cholito Forever y fue el más viral de La Casa 593.",
    "Hoy tiene su propia marca y casi 1 millón de seguidores.",
    "De las escobas al mundo: ¿Jorgito merece su propia película? ¿SÍ o NO?",
]
VOZ_REDES = ("highpass=f=90,lowpass=f=11000,afftdn=nf=-28:tn=1,agate=threshold=0.025:ratio=2.5:attack=3:release=90,"
             "equalizer=f=250:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1.0:g=3,equalizer=f=7500:t=q:w=1.5:g=-2,"
             "acompressor=threshold=-22dB:ratio=4:attack=4:release=70:makeup=6,loudnorm=I=-15:TP=-1.5:LRA=5")
ANTES = [0.35, 0.45, 1.3, 0.45, 0.6, 0.65, 0.55, 0.5, 0.6]  # 1,15 s antes de la 3: "¡CHÚPALO!" sale escrito en ese silencio


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-zñ0-9]", "", "".join(ch for ch in w if unicodedata.category(ch) != "Mn"))


def leer(p):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(a, np.float32).copy()


def recorte(a):
    e = np.convolve(np.abs(a), np.ones(480) / 480, "same"); on = np.where(e > 0.01)[0]
    if not len(on): return a, 0.0
    i0, i1 = max(0, on[0] - int(0.06 * SR)), min(len(a), on[-1] + int(0.08 * SR))
    return a[i0:i1], i0 / SR


pal = json.load(open(os.path.join(src, "palabras.json")))
voz, t, frases, words = [], 0.0, [], []
for i, txt in enumerate(TEXTOS):
    a, off = recorte(leer(os.path.join(src, f"mui{i + 1}.wav")))
    t += ANTES[i]
    ini, dur = t, len(a) / SR
    voz.append((ini, a)); frases.append([round(ini, 3), round(ini + dur, 3)])
    esc = txt.split(); oy = pal[i]
    sm = difflib.SequenceMatcher(None, [norm(w) for w in esc], [norm(w["w"]) for w in oy], autojunk=False)
    tt = [None] * len(esc)
    for b in sm.get_matching_blocks():
        for k in range(b.size): tt[b.a + k] = oy[b.b + k]["s"] - off
    tt[0] = tt[0] if tt[0] is not None else 0.02
    known = [k for k, v in enumerate(tt) if v is not None]
    end = dur - 0.1
    for k in range(len(esc)):
        if tt[k] is None:
            p = max(j for j in known if j < k); n = next((j for j in known if j > k), None)
            tn = tt[n] if n is not None else end; kn = n if n is not None else len(esc)
            L = [len(w) + 1 for w in esc[p:kn]]
            tt[k] = tt[p] + (tn - tt[p]) * sum(L[: k - p]) / sum(L)
    for k, w in enumerate(esc): words.append({"f": i, "w": w, "t": round(ini + max(0, min(tt[k], dur)), 3)})
    print(f"frase {i + 1}: {ini:.2f}–{ini + dur:.2f}  casadas {len(known)}/{len(esc)}  | {' '.join(w['w'] for w in oy)}")
    t = ini + dur


def T(f, w, nth=1, alt=None):
    hits = [x["t"] for x in words if x["f"] == f - 1 and norm(x["w"]) == norm(w)]
    if len(hits) >= nth: return hits[nth - 1]
    return frases[f - 1][0] + (alt if alt is not None else 0.0)


F = lambda i: frases[i - 1][0]
fin_voz = frases[-1][1]
K = {
    "p2": F(2) - 0.12, "chu": frases[1][1] + 0.1, "p3": F(3) - 0.12, "james": T(4, "james", alt=0.4) - 0.1,
    "marcelo": T(4, "marcelo", alt=1.5) - 0.1, "p4": F(5) - 0.12, "speed": T(5, "ishowspeed", alt=1.2) - 0.1,
    "p5": F(6) - 0.12, "pasado": T(6, "cosa", alt=2.5) - 0.1, "p6": F(7) - 0.12, "cholito": T(7, "cholito", alt=1.0) - 0.1,
    "casa": T(7, "casa", alt=3.0) - 0.15, "p7": F(8) - 0.12, "millon": T(8, "millón", alt=2.0) - 0.4, "p8": F(9) - 0.12,
    "pregunta": T(9, "¿jorgito", alt=1.4) - 0.1, "end": fin_voz + 0.6,
}
TOT = round(K["end"] + 3.5, 2)
K = {k: round(v, 3) for k, v in K.items()}
planos = [("P1", 0.0, K["p2"]), ("P2", K["p2"], K["p3"]), ("P3", K["p3"], K["p4"]), ("P4", K["p4"], K["p5"]),
          ("P5", K["p5"], K["p6"]), ("P6", K["p6"], K["p7"]), ("P7", K["p7"], K["p8"]), ("P8", K["p8"], TOT)]
json.dump({"fps": 24, "planos": [{"id": a, "ini": b, "fin": c} for a, b, c in planos], "chupalo": [K["chu"], K["p3"]]},
          open(os.path.join(out, "tiempos3d.json"), "w"), indent=1)
json.dump({"total": TOT, "k": K, "frases": frases}, open(os.path.join(out, "tiempos.json"), "w"), indent=1)
print("marcas:", K, "total", TOT)

pista = np.zeros(int(TOT * SR), np.float32)
for ini, a in voz: i = int(ini * SR); pista[i:i + len(a)] += a[: len(pista) - i]
raw = os.path.join(out, "voz_raw.wav")
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", VOZ_REDES, "-ar", str(SR), "-ac", "1", os.path.join(out, "voz.wav")], check=True)

CLAVES = ("escobas", "palabra", "famoso", "pregunta", "celular", "james", "marcelo", "2025", "ishowspeed", "quito", "hombros",
          "pasado", "cholito", "forever", "593", "marca", "1", "millón", "mundo", "película", "sí", "no")
NF = len(TEXTOS)
subs = []
for f in range(NF):
    ws = [x for x in words if x["f"] == f]; grupos, cur = [], []
    for x in ws:
        cur.append(x)
        if len(cur) >= 5 or (len(cur) >= 2 and x["w"][-1] in ",:;.…?"): grupos.append(cur); cur = []
    if cur:
        if len(cur) == 1 and grupos: grupos[-1] += cur
        else: grupos.append(cur)
    for g, gr in enumerate(grupos):
        fin = grupos[g + 1][0]["t"] if g + 1 < len(grupos) else min(frases[f][1] + 0.3, (frases[f + 1][0] if f < NF - 1 else K["end"]))
        subs.append({"ini": round(gr[0]["t"] - 0.05, 3), "fin": round(fin - 0.02, 3), "y": 1440, "gancho": f == 0 and g == 0,
                     "palabras": [{"w": x["w"].replace("…", ""), "t": x["t"], "clave": norm(x["w"]) in [norm(c) for c in CLAVES]} for x in gr]})
capa = {"frames": int(round(TOT * 30)),
        "colores": {"acento": "#5BC2E7", "acentoTexto": "#0A0A0A", "acentoClaro": "#9BE0F7", "ink": "#FFFFFF", "oscuro": "#0D2B45"},
        "subs": subs, "horas": [], "opciones": [{"ini": round(K["pregunta"] + 0.3, 3), "fin": round(K["end"] - 0.05, 3), "y": 760, "items": ["SÍ", "NO"]}],
        "boton": {"t0": round(K["end"] + 0.4, 3), "texto": "SÍGUENOS"}}
json.dump(capa, open(os.path.join(out, "capa3d.json"), "w"), ensure_ascii=False, indent=1)
print("capa:", len(subs), "subtítulos,", capa["frames"], "cuadros")
