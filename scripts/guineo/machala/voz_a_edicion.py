"""Mete la voz clonada en una edición: recorta colas, une las frases y pone tiempos por palabra.
Uso: python3 scripts/guineo/machala/voz_a_edicion.py edicion.json salida.json carpeta_voces [otra_carpeta...]
Cada carpeta es la que deja Cinecode (clon.json + clon/*.wav, ver lotes/voces/machala-2026.json).
Las frases van en orden y, juntas, tienen que decir lo mismo que el "texto" de las piezas."""
import json, re, subprocess, sys
from difflib import SequenceMatcher
from pathlib import Path

FPS, no = 30, lambda s: re.sub(r"\W", "", s.lower())
ed_f, sal = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
frases = [dict(x, ruta=Path(c) / "clon" / x["wav"]) for c in sys.argv[3:] for x in json.loads((Path(c) / "clon.json").read_text())]
ed = json.loads(ed_f.read_text())


def tiempos(x):
    """Pone a cada palabra del guion el tiempo de la palabra oída; lo que no calza se interpola."""
    guion, oido = x["texto"].split(), x["palabras"]
    if len(guion) == len(oido):
        return [[a, y[1], y[2]] for a, y in zip(guion, oido)]
    r = [None] * len(guion)
    for m in SequenceMatcher(None, [no(a) for a in guion], [no(y[0]) for y in oido], autojunk=False).get_matching_blocks():
        for h in range(m.size):
            r[m.a + h] = oido[m.b + h][1:]
    i = 0
    while i < len(r):
        if r[i] is None:
            j = next((k for k in range(i, len(r)) if r[k]), len(r))
            a, b = (r[i-1][1] if i else 0), (r[j][0] if j < len(r) else oido[-1][2])
            for h in range(i, j):
                r[h] = [a + (b-a)*(h-i)/(j-i), a + (b-a)*(h-i+1)/(j-i)]
            i = j
        i += 1
    return [[a, *y] for a, y in zip(guion, r)]


ent, fil, n = [], [], 0
for p in ed["piezas"]:
    meta, t, pal, cortes = [no(w) for w in p["texto"].replace("*", "").split()], 0, [], []
    while len(pal) < len(meta):
        if not frases:
            sys.exit(f"Faltan frases de voz para: {p['texto']}")
        x = frases.pop(0)
        fin = min(x["dur"], x["palabras"][-1][2] + 0.22)   # fuera el murmullo que deja el clon al final
        pal += [[a, round(t + s, 2), round(t + e, 2)] for a, s, e in tiempos(x)]
        largo = fin + (0.34 if len(pal) >= len(meta) else 0.28)
        cortes.append([x["ruta"], fin, largo]); t += largo
    if [no(w[0]) for w in pal] != meta:
        sys.exit(f"La voz y el texto no dicen lo mismo: {p['texto']}")
    if p.get("original"):   # ella presenta y después suena el video solo
        p["voz_seg"] = round(t * FPS) / FPS
        p["seg"] = p["voz_seg"] + round(p["original"] * FPS) / FPS
    else:
        k = len(p.get("tramos", [0]))
        p["seg"] = round(t / k * FPS) * k / FPS
    cortes[-1][2] += p["seg"] - t
    if not p.get("cierre"):
        p["palabras"] = pal
    for ruta, fin, largo in cortes:
        ent += ["-i", str(ruta)]
        fil.append(f"[{n}]atrim=0:{fin},afade=t=out:st={fin-0.12}:d=0.12,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,apad,atrim=0:{largo},asetpts=N/SR/TB[a{n}]")
        n += 1
if frases:
    sys.exit(f"Sobran {len(frases)} frases de voz")
narr = sal.with_suffix(".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fil) + ";" + "".join(f"[a{i}]" for i in range(n))
                + f"concat=n={n}:v=0:a=1[o]", "-map", "[o]", str(narr)], check=True)
ed["audio"] = narr.name
sal.write_text(json.dumps(ed, ensure_ascii=False, indent=1))
print(f"{sal}: {sum(p['seg'] for p in ed['piezas']):.1f} s")
