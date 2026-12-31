"""Índice con minutos para la descripción de YouTube de un informe especial (Mui eligió "Las 6", 31/12/2026).

Uso: python3 scripts/guineo/indice_youtube.py <guion.md> <palabras.json> [--desfase 6.5] [--titulos titulos.json]

- guion.md: el guion de voz, una sección "## " por parte (Fuentes, notas y pantallas no cuentan).
- palabras.json: la transcripción de la voz de Mui con tiempos por palabra (Action "Transcribir audio", rama transcripciones).
- --desfase: segundos que hay en el video antes de que empiece la voz (la apertura 3D, por ejemplo).
- --titulos: opcional, {"La billetera": "El dinero que nadie iguala", ...} para que cada parte lleve gancho.

Imprime las líneas listas para pegar ("0:00 …"). YouTube las muestra como marcas en la barra si hay al menos 3,
la primera en 0:00 y cada parte dura 10 s o más; si una no llega a 10 s, se junta con la siguiente.
Cada informe es una historia propia: el índice no lo presenta como serie (regla del 22/12)."""
import argparse, difflib, json, re, sys, unicodedata

NO_VOZ = re.compile(r"fuente|nota|pantalla|referencia|créditos|creditos|miniatura|portada|descripci", re.I)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zñ0-9]", "", w)


def secciones(texto):
    out = []
    for b in re.split(r"^## ", texto, flags=re.M)[1:]:
        h, _, c = b.partition("\n")
        if NO_VOZ.search(h):
            continue
        c = "\n".join(l for l in c.splitlines() if not l.strip().startswith(("[", "(", ">", "|", "<!--")))
        c = re.sub(r"[*_`]", "", c)
        titulo = re.sub(r"^\s*\d+[.)]\s*", "", h).strip()
        out.append((titulo, [w for w in c.split() if norm(w)]))
    return out


def mmss(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def indice(guion, palabras, desfase=0.0, titulos=None):
    sec = secciones(open(guion, encoding="utf-8").read())
    P = json.load(open(palabras, encoding="utf-8"))
    oido = [norm(p[0]) for p in P]
    marcas, desde = [], 0
    for k, (tit, ws) in enumerate(sec):
        obj = [norm(w) for w in ws[:8]]
        if k == 0:
            marcas.append((tit, 0.0, 1.0)); continue
        mejor = (0.0, None)
        for i in range(desde, len(oido)):
            r = difflib.SequenceMatcher(None, obj, oido[i:i + len(obj)]).ratio()
            if r > mejor[0]:
                mejor = (r, i)
            if r > 0.9:
                break
        if mejor[1] is None or mejor[0] < 0.5:
            print(f"(no encontré el inicio de «{tit}» en la voz; queda fuera del índice)", file=sys.stderr)
            continue
        desde = mejor[1] + 1
        marcas.append((tit, P[mejor[1]][1] + desfase, mejor[0]))
    fin = P[-1][2] + desfase
    # partes de menos de 10 s se juntan con la siguiente (YouTube no las acepta)
    lim = []
    for j, m in enumerate(marcas):
        sig = marcas[j + 1][1] if j + 1 < len(marcas) else fin
        if sig - m[1] < 10 and j + 1 < len(marcas):
            marcas[j + 1] = (m[0] + " · " + marcas[j + 1][0], m[1], marcas[j + 1][2])
            continue
        lim.append(m)
    titulos = titulos or {}
    return [f"{mmss(t)} {titulos.get(tit, tit)}" for tit, t, _ in lim], lim


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("palabras")
    ap.add_argument("--desfase", type=float, default=0.0); ap.add_argument("--titulos")
    a = ap.parse_args()
    tt = json.load(open(a.titulos, encoding="utf-8")) if a.titulos else None
    lineas, lim = indice(a.guion, a.palabras, a.desfase, tt)
    if len(lineas) < 3:
        print("(menos de 3 partes: YouTube no muestra el índice)", file=sys.stderr)
    print("\n".join(lineas))
