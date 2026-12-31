#!/usr/bin/env python3
"""Tu voz grabada entra sola al corto (Mui eligió "Las 6", 31/12/2026).

Antes eran 4 pasos a mano (RECURSOS, "Voz real de Mui en Guineo Animación", 24/12): limpiar con VOZ_REDES, cortar por
silencios, transcribir con Whisper y pasar los tiempos a guion.json. Ahora:

  python3 voz_real.py <grabacion> <carpeta> [--frases 0,3,5,7,9] [--modelo large-v3-turbo]

- <grabacion>: el audio que mandó Mui (m4a, mp3, wav…), con las frases en el orden del guion.
- <carpeta>: la de voces.py (guion.json + 0.wav, 1.wav…).
- --frases: qué frases del guion grabó, en orden. Sin esto las busca solas comparando lo que dice con cada frase.

Deja N.wav limpio de cada frase que encontró (empieza justo en la primera palabra: sin respiración, el gancho entra de golpe),
y en guion.json sus "palabras" (tiempos de Whisper, uno por palabra del texto) y "gana": 2.5 (su voz va por encima de Andrea).
Guarda guion.antes-voz-real.json por si hay que volver. Después se corre voces.py como siempre.
Necesita faster-whisper (en GitHub está en la Action; en esta computadora no se baja el modelo)."""
import argparse, difflib, json, os, re, shutil, subprocess, sys, unicodedata
import numpy as np

S = 48000
VOZ_REDES = ("highpass=f=90,lowpass=f=11000,afftdn=nf=-28:tn=1,"
             "agate=threshold=0.025:ratio=2.5:attack=3:release=90,"
             "equalizer=f=250:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1.0:g=3,equalizer=f=7500:t=q:w=1.5:g=-2,"
             "acompressor=threshold=-22dB:ratio=4:attack=4:release=70:makeup=6,"
             "loudnorm=I=-16:TP=-1.5:LRA=9")


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = re.sub(r"c(?=[ei])", "s", w).replace("z", "s").replace("ll", "i").replace("y", "i").replace("h", "")
    return re.sub(r"[^a-zñ0-9]", "", w)


def leer(ruta, filtro=None):
    af = ["-af", filtro] if filtro else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, *af, "-ac", "1", "-ar", str(S), "-f", "f32le", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, "f4").copy()


def escribir(ruta, v):
    from scipy.io import wavfile
    wavfile.write(ruta, S, (np.clip(v, -1, 1) * 32767).astype("int16"))


def transcribir(v, modelo):
    from faster_whisper import WhisperModel
    import tempfile
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    tmp = tempfile.mktemp(suffix=".wav")
    escribir(tmp, v)
    segs, _ = m.transcribe(tmp, language="es", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    pal = []
    for s in segs:
        for w in s.words:
            n = norm(w.word)
            if n:
                pal.append((n, float(w.start), float(w.end), w.word.strip()))
    os.remove(tmp)
    return pal


def ajustar_inicios(v, pal):
    """Whisper alarga hacia atrás la primera palabra después de una pausa (se come la respiración: "Se" de 0,0 a 0,8 s).
    Se corre el inicio de esas palabras al primer momento en que de verdad suena la voz."""
    n = int(0.01 * S)
    rms = np.array([np.sqrt(np.mean(v[i:i + n] ** 2)) for i in range(0, len(v) - n, n)])
    umbral = 0.18 * np.percentile(rms, 95)
    out = []
    for k, (w, a, b, txt) in enumerate(pal):
        pausa = k == 0 or a - pal[k - 1][2] > 0.05 or b - a > 0.6
        if pausa:
            i0, i1 = int(a / 0.01), max(int(a / 0.01) + 1, int((b - 0.05) / 0.01))
            sobre = np.flatnonzero(rms[i0:i1] > umbral)
            if len(sobre):
                a = max(a, (i0 + sobre[0]) * 0.01 - 0.01)
        out.append((w, a, b, txt))
    return out


def buscar(frase, pal, desde):
    """Mejor tramo de palabras oídas (desde el índice 'desde') para una frase. Devuelve (parecido, i, j)."""
    obj = [norm(w) for w in frase.split() if norm(w)]
    mejor = (0.0, desde, desde)
    for i in range(desde, min(len(pal), desde + 60)):
        for j in range(i + max(1, len(obj) - 4), min(len(pal), i + len(obj) + 4) + 1):
            r = difflib.SequenceMatcher(None, obj, [p[0] for p in pal[i:j]]).ratio()
            if r > mejor[0]:
                mejor = (r, i, j)
    return mejor


def tiempos_por_palabra(dicho, oidas):
    """Un [ini, fin] por palabra de 'dicho' a partir de las palabras oídas (las que faltan se reparten entre vecinas)."""
    D = [norm(w) for w in dicho.split()]
    sm = difflib.SequenceMatcher(None, D, [o[0] for o in oidas])
    t = [None] * len(D)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            t[a + k] = [oidas[b + k][1], oidas[b + k][2]]
    for tag, a1, a2, b1, b2 in sm.get_opcodes():  # palabras cambiadas: reparte el tramo oído entre ellas
        if tag == "replace":
            ini, fin = oidas[b1][1], oidas[b2 - 1][2]
            for k in range(a1, a2):
                t[k] = [ini + (fin - ini) * (k - a1) / (a2 - a1), ini + (fin - ini) * (k - a1 + 1) / (a2 - a1)]
    ini0, fin0 = oidas[0][1], oidas[-1][2]
    for k in range(len(t)):  # huecos: entre la anterior y la siguiente
        if t[k] is None:
            prev = next((t[x][1] for x in range(k - 1, -1, -1) if t[x]), ini0)
            nxt = next((t[x][0] for x in range(k + 1, len(t)) if t[x]), fin0)
            t[k] = [prev, max(prev, nxt)]
    return t


def a_texto(texto, dicho, td):
    """Pasa los tiempos de las palabras de 'dicho' a las de 'texto' (una cifra como 1914 junta varias palabras dichas)."""
    P, D = texto.split(), dicho.split()
    if len(P) == len(D):
        return td
    lim = lambda z: norm(z)
    out, q = [], 0
    for m, w in enumerate(P):
        n = 1
        if re.search(r"\d", w):
            sig = next((lim(z) for z in P[m + 1:] if not re.search(r"\d", z)), None)
            fin = next((k for k in range(q + 1, len(D)) if lim(D[k]) == sig), len(D)) if sig else len(D)
            n = max(1, fin - q)
        g = td[q:q + n] or [td[-1]]
        out.append([g[0][0], g[-1][1]])
        q += n
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("grabacion"); ap.add_argument("carpeta")
    ap.add_argument("--frases", default=""); ap.add_argument("--modelo", default="large-v3-turbo")
    ap.add_argument("--gana", type=float, default=2.5)
    a = ap.parse_args()
    gj = os.path.join(a.carpeta, "guion.json")
    G = json.load(open(gj, encoding="utf-8"))
    v = leer(a.grabacion, VOZ_REDES)
    pal = ajustar_inicios(v, transcribir(v, a.modelo))
    print(f"Oído ({len(pal)} palabras): {' '.join(p[3] for p in pal)}", flush=True)
    cand = [int(x) for x in a.frases.split(",") if x.strip()] if a.frases else list(range(len(G)))
    hechas, desde = [], 0
    for i in cand:
        g = G[i]
        dicho = g.get("dicho", g["texto"])
        r, x, y = buscar(dicho, pal, desde)
        if r < (0.55 if a.frases else 0.75):  # sin --frases solo toma las que de verdad están en la grabación
            if a.frases:
                print(f"::warning::frase {i} no aparece clara en la grabación (parecido {r:.2f}): queda como estaba", flush=True)
            continue
        oidas = pal[x:y]
        ini = max(0.0, oidas[0][1] - 0.02)  # sin respiración antes de la primera palabra
        fin = min(len(v) / S, oidas[-1][2] + 0.35)
        if y < len(pal):
            fin = min(fin, pal[y][1] - 0.03)
        clip = v[int(ini * S):int(fin * S)].copy()
        clip[:96] *= np.linspace(0, 1, 96)
        clip[-1200:] *= np.linspace(1, 0, min(1200, len(clip)))
        destino = os.path.join(a.carpeta, f"{i}.wav")
        escribir(destino, clip)
        td = [[round(s0 - ini, 2), round(s1 - ini, 2)] for s0, s1 in tiempos_por_palabra(dicho, oidas)]
        g["palabras"] = a_texto(g["texto"], dicho, td)
        g["gana"] = a.gana
        hechas.append((i, r, round(fin - ini, 2)))
        desde = y
        print(f"frase {i}: parecido {r:.2f}, {fin - ini:.2f} s · «{' '.join(o[3] for o in oidas)}»", flush=True)
    if not hechas:
        sys.exit("No encontré ninguna frase del guion en la grabación.")
    shutil.copy(gj, os.path.join(a.carpeta, "guion.antes-voz-real.json"))
    json.dump(G, open(gj, "w", encoding="utf-8"), ensure_ascii=False, indent=None)
    print(f"Listo: {len(hechas)} frases con tu voz ({', '.join(str(h[0]) for h in hechas)}). Ahora: python3 voces.py <historia> {a.carpeta}")


if __name__ == "__main__":
    main()
