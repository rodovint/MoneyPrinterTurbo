"""Arma la línea de tiempo del Tin Tin desde la voz real: tiempos.json (planos), voz.wav (frases en su lugar, cadena VOZ_REDES)
y capa.json (subtítulos karaoke, opciones SÍ/NO y botón con Remotion).
Uso: python3 -I armar.py carpeta_voz salida_dir   (carpeta_voz tiene mui1..6.wav y palabras.json)"""
import json, os, re, subprocess, sys, unicodedata, difflib, wave
import numpy as np

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SR = 48000
TEXTOS = [
    "Archivo de Pecuador: leyendas peculiares que en Ecuador todos juran que pasaron.",
    "Dicen que si vas caminando distraído y te topas con un sombrerito en el suelo… ojo con seguir de largo.",
    "Es el Tin Tin: un duende juguetón al que le encanta hacerte dar vueltas en el mismo lugar solo para ver tu cara de confusión.",
    "La tradición dice que, para despistarlo, hay que voltearse algo o cambiar el paso… y reírse antes de que te gane el susto.",
    "¿Te han contado esta historia en tu familia?",
    "Esto fue Ecuador Pecuador.",
]
VOZ_REDES = ("highpass=f=90,lowpass=f=11000,afftdn=nf=-28:tn=1,agate=threshold=0.025:ratio=2.5:attack=3:release=90,"
             "equalizer=f=250:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1.0:g=3,equalizer=f=7500:t=q:w=1.5:g=-2,"
             "acompressor=threshold=-22dB:ratio=4:attack=4:release=70:makeup=6,loudnorm=I=-15:TP=-1.5:LRA=5")
ANTES = [0.30, 0.38, 0.38, 0.38, 0.50, 0.30]  # silencio antes de cada frase


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-zñ0-9]", "", "".join(ch for ch in w if unicodedata.category(ch) != "Mn"))


def leer(p):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(a, np.float32).copy()


def recorte(a):  # quita silencios del borde (deja 60 ms)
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
    # alinear las palabras del guion con las que oyó whisper
    esc = txt.split(); oy = pal[i]
    sm = difflib.SequenceMatcher(None, [norm(w) for w in esc], [norm(w["w"]) for w in oy], autojunk=False)
    tt = [None] * len(esc)
    for b in sm.get_matching_blocks():
        for k in range(b.size): tt[b.a + k] = oy[b.b + k]["s"] - off
    # las que no casaron (ej. "Tin Tin" oído como "Tintín") se reparten entre vecinas por letras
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
    print(f"frase {i + 1}: {ini:.2f}–{ini + dur:.2f}  casadas {len(known)}/{len(esc)}")
    t = ini + dur

def T(f, w, nth=1):  # tiempo de la palabra w en la frase f (1..6)
    hits = [x["t"] for x in words if x["f"] == f - 1 and norm(x["w"]) == norm(w)]
    return hits[nth - 1]

fin_voz = frases[-1][1]
K = {
    "sello": T(1, "Pecuador:") - 0.22, "b1": frases[1][0] - 0.12, "b2": T(2, "sombrerito") - 0.35, "b3": T(2, "ojo") - 0.12,
    "c1": frases[2][0] - 0.12, "c2": T(3, "duende") - 0.1, "c3": T(3, "dar") - 0.1,
    "d1": frases[3][0] - 0.12, "d2": T(4, "voltearse") - 0.25, "d3": T(4, "reírse") - 0.2,
    "e1": frases[4][0] - 0.15, "selloFin": T(6, "Ecuador") - 0.22, "end": fin_voz + 0.55,
}
K["a2"] = min(K["sello"] + 1.0, K["b1"] - 1.2)
TOT = round(K["end"] + 3.2, 2)
K = {k: round(v, 3) for k, v in K.items()}
json.dump({"total": TOT, "k": K, "frases": frases}, open(os.path.join(out, "tiempos.json"), "w"), indent=1)
print("planos:", K, "total", TOT)

# voz en su lugar + cadena de redes
pista = np.zeros(int(TOT * SR), np.float32)
for ini, a in voz: i = int(ini * SR); pista[i:i + len(a)] += a[: len(pista) - i]
raw = os.path.join(out, "voz_raw.wav")
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", VOZ_REDES, "-ar", str(SR), "-ac", "1", os.path.join(out, "voz.wav")], check=True)

# capa Remotion: subtítulos karaoke (grupos de hasta 5 palabras, corte en puntuación)
subs = []
for f in range(6):
    ws = [x for x in words if x["f"] == f]; grupos, cur = [], []
    for x in ws:
        cur.append(x)
        if len(cur) >= 5 or (len(cur) >= 2 and x["w"][-1] in ",:;.…?"): grupos.append(cur); cur = []
    if cur:
        if len(cur) == 1 and grupos: grupos[-1] += cur
        else: grupos.append(cur)
    for g, gr in enumerate(grupos):
        fin = grupos[g + 1][0]["t"] if g + 1 < len(grupos) else min(frases[f][1] + 0.3, (frases[f + 1][0] if f < 5 else K["end"]))
        ini_s = gr[0]["t"] - 0.05
        y = 470 if K["c1"] - 0.2 <= ini_s < K["c3"] - 0.1 else 1440  # mientras el duende aparece (C1–C2) el texto va arriba, en el cielo, sin tapar su sombrero ni el letrero
        subs.append({"ini": round(ini_s, 3), "fin": round(fin - 0.02, 3), "y": y, "gancho": f == 0 and g == 0,
                     "palabras": [{"w": x["w"].replace("…", ""), "t": x["t"], "clave": norm(x["w"]) in ("pecuador", "tin", "sombrerito", "vueltas", "reirse")} for x in gr]})
capa = {"frames": int(round(TOT * 30)),
        "colores": {"acento": "#F2B705", "acentoTexto": "#0A0A0A", "acentoClaro": "#FFD23F", "ink": "#FFF3D6", "oscuro": "#1E1638"},
        "subs": subs, "horas": [], "opciones": [{"ini": round(frases[4][0] + 0.2, 3), "fin": round(K["selloFin"] - 0.1, 3), "y": 760, "items": ["SÍ", "NO"]}],
        "boton": {"t0": round(K["end"] + 0.4, 3), "texto": "SÍGUENOS"}}
json.dump(capa, open(os.path.join(out, "capa.json"), "w"), ensure_ascii=False, indent=1)
print("capa:", len(subs), "subtítulos,", capa["frames"], "cuadros")
