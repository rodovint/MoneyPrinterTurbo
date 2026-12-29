"""Recopilación semanal "Machala esta semana": pega clips verticales con narración.

Uso: python3 scripts/guineo/machala/recopilar.py edicion.json salida.mp4

edicion.json (rutas relativas al propio JSON; los clips NUNCA van al repo):
{
  "etiqueta": "MACHALA ESTA SEMANA",
  "gancho": "NO ERA UNA MULTA",           texto grande de los primeros 3 s
  "audio": "narracion.m4a",               opcional: la voz de Mui
  "piezas": [
    {"archivo": "clips/1.mp4", "credito": "@cuenta · TikTok",
     "texto": "Lo que se narra en esta parte.",
     "seg": 6.2,                          opcional: duración exacta
     "tramos": [[0.0, 1.0, 0.5, 0.5], [3.0, 1.8, 0.6, 0.3]]},
    {"cierre": true, "texto": "Frase de cierre."}
  ]
}
tramo = [segundo de inicio, zoom, centro x (0-1), centro y (0-1)].
Sin "audio" sale el corte guía (mudo) con duraciones a ~165 palabras/min.
Con "audio" y sin "seg", reparte el audio según las palabras: comprobar siempre
contra la transcripción y poner "seg" donde no calce.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

W, H, FPS = 1080, 1920, 30
AQUI = Path(__file__).resolve().parent
FUENTES, LOGO = AQUI.parent / "fonts", AQUI.parent / "logo-guineo.png"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def duracion(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "csv=p=0", str(f)]))


def hms(t):
    c = round(t * 100)
    return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"


def trozos(texto, maximo=5):
    """Subtítulos cortos: corta en la puntuación y cada `maximo` palabras."""
    fuera = []
    for frase in re.findall(r"[^.,:;?!…]+[.,:;?!…]*", texto):
        p = frase.split()
        while p:
            n = maximo if len(p) > maximo + 1 else len(p)
            fuera.append(" ".join(p[:n])); p = p[n:]
    unidos = []
    for x in fuera:   # un trozo de 1-2 palabras se pega al anterior si caben y no cierra frase
        if unidos and not re.search(r"[.?!:]$", unidos[-1]) and min(len(x.split()), len(unidos[-1].split())) < 3 \
                and len((unidos[-1] + x).split()) < 7:
            unidos[-1] += " " + x
        else:
            unidos.append(x)
    return unidos


def main():
    ed_f, salida = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    ed, base = json.loads(ed_f.read_text()), ed_f.parent
    piezas = ed["piezas"]
    pal = [len(p["texto"].split()) for p in piezas]
    audio = base / ed["audio"] if ed.get("audio") else None
    if audio:
        libre = duracion(audio) - sum(p.get("seg", 0) for p in piezas)
        n = sum(w for w, p in zip(pal, piezas) if "seg" not in p)
        if n and libre <= 0:
            sys.exit("Los 'seg' suman más que el audio")
        durs = [p.get("seg") or libre * w / n for w, p in zip(pal, piezas)]
        durs[-1] += 1.2
    else:
        durs = [p.get("seg") or w / 2.75 + 0.4 for w, p in zip(pal, piezas)]

    ev, t = [], 0.0
    def linea(a, b, estilo, txt):
        ev.append(f"Dialogue: 0,{hms(a)},{hms(b)},{estilo},,0,0,0,,{txt}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp, partes = Path(tmp), []
        for i, (p, d) in enumerate(zip(piezas, durs)):
            if p.get("cierre"):
                f = tmp / f"{i}.mp4"
                ff("-f", "lavfi", "-i", f"color=0xFFD21F:s={W}x{H}:r={FPS}:d={d}", "-loop", 1, "-i", LOGO,
                   "-filter_complex", f"[1]scale=620:-1[l];[0][l]overlay=(W-w)/2:560-24*sin(t*2):shortest=1,format=yuv420p",
                   "-t", d, "-c:v", "libx264", "-crf", 18, f)
                partes.append(f)
            else:
                clip, n = base / p["archivo"], len(p["tramos"])
                total = duracion(clip)
                for j, (ini, z, cx, cy) in enumerate(p["tramos"]):
                    s, f = d / n, tmp / f"{i}-{j}.mp4"
                    if ini + s > total + 0.05:
                        sys.exit(f"{clip.name}: el tramo {j+1} pasa del final ({ini}+{s:.1f} > {total:.1f})")
                    esc = f"(1+0.05*t/{s})" if j % 2 == 0 else f"(1.05-0.05*t/{s})"
                    ff("-ss", ini, "-t", s, "-i", clip, "-an", "-vf",
                       f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                       f"scale=w='trunc(iw*{z}*{esc}/2)*2':h='trunc(ih*{z}*{esc}/2)*2':eval=frame,"
                       f"crop={W}:{H}:x='max(0,min(iw-{W},iw*{cx}-{W}/2))':y='max(0,min(ih-{H},ih*{cy}-{H}/2))',"
                       "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", 18, f)
                    partes.append(f)
                linea(t, t + d, "Etiqueta", ed.get("etiqueta", "MACHALA ESTA SEMANA"))
                linea(t, t + d, "Credito", "Video: " + p["credito"])
            tz = trozos(p["texto"]); np = sum(len(x.split()) for x in tz)
            util, a = d - (0.25 if i < len(piezas) - 1 else 1.2), t
            for x in tz:
                b = a + util * len(x.split()) / np
                linea(a, b, "SubCierre" if p.get("cierre") else "Sub", x); a = b
            t += d
        if ed.get("gancho"):
            linea(0, 3, "Gancho", r"{\fscx60\fscy60\t(0,180,\fscx100\fscy100)}" + ed["gancho"])
        est = "Style: {},Anton,{},{},&H00FFFFFF,{},{},0,0,0,0,100,100,1,0,{},{},0,{},70,70,{},1"
        neg, ama, bla = "&H00000000", "&H001FD2FF", "&H00FFFFFF"
        (tmp / "t.ass").write_text("\n".join([
            "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
            "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            est.format("Etiqueta", 46, neg, ama, ama, 3, 14, 7, 130),
            est.format("Credito", 42, bla, neg, neg, 1, 4, 7, 222),
            est.format("Sub", 100, bla, neg, neg, 1, 7, 2, 400),
            est.format("SubCierre", 96, neg, ama, ama, 1, 0, 2, 480),
            est.format("Gancho", 128, ama, neg, neg, 1, 10, 8, 330), "",
            "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text", *ev]))
        (tmp / "l.txt").write_text("".join(f"file '{f}'\n" for f in partes))
        ent = ["-f", "concat", "-safe", 0, "-i", tmp / "l.txt"]
        ent += ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        af = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11,apad"] if audio else []
        ff(*ent, "-map", "0:v", "-map", "1:a", "-vf", f"ass={tmp}/t.ass:fontsdir={FUENTES}", *af,
           "-t", f"{t:.2f}", "-c:v", "libx264", "-crf", 20, "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-ar", 48000, "-b:a", "160k", "-movflags", "+faststart", salida)
    print(f"{salida}: {t:.1f} s, {sum(pal)} palabras")
    a = 0
    for p, d in zip(piezas, durs):
        print(f"  {a:5.1f}-{a+d:5.1f}  {p.get('credito', 'cierre')}"); a += d


main()
