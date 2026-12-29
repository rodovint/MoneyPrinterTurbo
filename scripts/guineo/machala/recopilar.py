"""Recopilación semanal "Machala esta semana": pega clips verticales con narración.

Uso: python3 scripts/guineo/machala/recopilar.py edicion.json salida.mp4

edicion.json (rutas relativas al propio JSON; los clips NUNCA van al repo):
{
  "etiqueta": "MACHALA ESTA SEMANA",
  "gancho": "No era una multa",           tarjeta grande de los primeros 3 s
  "audio": "narracion.m4a",               opcional: la voz de Mui
  "piezas": [
    {"archivo": "clips/1.mp4", "credito": "@cuenta · TikTok",
     "texto": "Lo que se narra; *esto* sale en celeste.",
     "titulo": "El regalo del amigo secreto",  tarjeta de los primeros 2,6 s
     "seg": 6.2,                          opcional: duración exacta
     "tramos": [[0.0, 1.0, 0.5, 0.5], [3.0, 1.8, 0.6, 0.3]]},
    {"cierre": true, "texto": "Frase de cierre."}
  ]
}
tramo = [segundo de inicio, zoom, centro x (0-1), centro y (0-1)].
Estilo "Postal" con los colores de la bandera de Machala (celeste, blanco, rojo y
verde), letras Charm + Poppins: todo está en ESTILO y tarjeta(). Necesita Chrome.
Sin "audio" sale el corte guía (mudo) con duraciones a ~165 palabras/min.
Con "audio" y sin "seg", reparte el audio según las palabras: comprobar siempre
contra la transcripción y poner "seg" donde no calce.
"""
import json, re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path

W, H, FPS = 1080, 1920, 30
AQUI = Path(__file__).resolve().parent
FUENTES, LOGO = AQUI.parent / "fonts", AQUI.parent / "logo-guineo.png"

CEL, ROJ, VER, MAR = "#0099FF", "#E8141C", "#0A9A2F", "#07294D"
AEREO = (f"repeating-linear-gradient(-45deg,{CEL} 0 44px,#fff 44px 72px,{ROJ} 72px 116px,#fff 116px 144px,"
         f"{VER} 144px 188px,#fff 188px 216px)")
ESTILO = f"""@font-face{{font-family:T;src:url(file://{FUENTES}/Charm-Bold.ttf)}}
@font-face{{font-family:P;src:url(file://{FUENTES}/Poppins-Bold.ttf)}}
*{{margin:0;box-sizing:border-box;text-wrap:balance}}body{{width:{W}px;height:{H}px;position:relative;font-family:P;color:{MAR};overflow:hidden}}
.et{{position:absolute;left:52px;top:92px;padding:12px;background:{AEREO}}}.et b{{display:block;background:#fff;font:400 66px/1.15 T;padding:0 34px 12px}}
.cr{{position:absolute;left:60px;top:218px;color:#fff;font-size:36px;text-shadow:0 3px 8px #000,0 0 5px #000}}
.ta{{position:absolute;left:70px;right:70px;top:276px;padding:24px;background:{AEREO};box-shadow:0 16px 50px #0007;transform:rotate(-1.5deg)}}
.ta div{{background:#fff;padding:26px 44px 38px}}.ta p{{color:{CEL};font-size:42px}}.ta h1{{font:400 104px/1.05 T}}.ga div{{text-align:center;padding:34px 30px 52px}}.ga h1{{font-size:140px}}
.ci{{position:absolute;inset:0;background:{AEREO};padding:46px}}.ci div{{background:#fff;height:100%;text-align:center;padding-top:330px}}.ci img{{width:660px;display:block;margin:0 auto}}"""


def tarjeta(pagina, cuerpo, f):
    """Dibuja un PNG transparente de 1080x1920 con el estilo Postal."""
    h = f.with_suffix(".html")
    h.write_text(f"<!doctype html><meta charset=utf-8><style>{ESTILO}</style>{cuerpo}")
    pagina.goto(f"file://{h}"); pagina.evaluate("document.fonts.ready")
    pagina.screenshot(path=str(f), omit_background=True)
    return f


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
    for p in piezas:   # *dos palabras* -> *dos* *palabras*, para que el corte no parta la marca
        p["texto"] = re.sub(r"\*(.+?)\*", lambda m: " ".join(f"*{x}*" for x in m[1].split()), p["texto"])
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

    # duraciones en cuadros exactos: si no, imagen y subtítulos se van separando
    durs = [round(d / m * FPS) * m / FPS for d, m in ((d, len(p.get("tramos", [0]))) for p, d in zip(piezas, durs))]
    ev, t = [], 0.0
    def linea(a, b, estilo, txt):
        ev.append(f"Dialogue: 0,{hms(a)},{hms(b)},{estilo},,0,0,0,,{txt}")
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        tmp, partes = Path(tmp), []
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        nav = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pag = nav.new_page(viewport={"width": W, "height": H})
        etiqueta = escape(ed.get("etiqueta", "Machala esta semana"))
        for i, (p, d) in enumerate(zip(piezas, durs)):
            f = tmp / f"{i}.mp4"
            if p.get("cierre"):
                fondo = tarjeta(pag, f'<div class=ci><div><img src="file://{LOGO}"></div></div>', tmp / f"{i}.png")
                ff("-loop", 1, "-framerate", FPS, "-i", fondo, "-frames:v", round(d * FPS), "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", 18, f)
            else:
                clip, n, cortes = base / p["archivo"], len(p["tramos"]), []
                total = duracion(clip)
                for j, (ini, z, cx, cy) in enumerate(p["tramos"]):
                    s, c = d / n, tmp / f"{i}-{j}.mp4"
                    if ini + s > total + 0.05:
                        sys.exit(f"{clip.name}: el tramo {j+1} pasa del final ({ini}+{s:.1f} > {total:.1f})")
                    esc = f"(1+0.05*min(t,{s})/{s})" if j % 2 == 0 else f"(1.05-0.05*min(t,{s})/{s})"
                    ff("-ss", ini, "-t", s + 0.2, "-i", clip, "-an", "-vf",
                       f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                       f"scale=w='trunc(iw*{z}*{esc}/2)*2':h='trunc(ih*{z}*{esc}/2)*2':eval=frame,"
                       f"crop={W}:{H}:x='max(0,min(iw-{W},iw*{cx}-{W}/2))':y='max(0,min(ih-{H},ih*{cy}-{H}/2))',"
                       "setsar=1,format=yuv420p", "-frames:v", round(s * FPS), "-c:v", "libx264", "-crf", 18, c)
                    cortes.append(c)
                (tmp / f"{i}.txt").write_text("".join(f"file '{c}'\n" for c in cortes))
                fijo = tarjeta(pag, f'<div class=et><b>{etiqueta}</b></div><div class=cr>Video: {escape(p["credito"])}</div>', tmp / f"{i}f.png")
                gancho = ed.get("gancho") if i == 0 else None
                ent, fil = ["-f", "concat", "-safe", 0, "-i", tmp / f"{i}.txt", "-i", fijo], "[0][1]overlay"
                if gancho or p.get("titulo"):
                    cuerpo = (f'<div class="ta ga"><div><h1>{escape(gancho)}</h1></div></div>' if gancho else
                              f'<div class=ta><div><p>{escape(p.get("dato", p["credito"]))}</p><h1>{escape(p["titulo"])}</h1></div></div>')
                    ent += ["-i", tarjeta(pag, cuerpo, tmp / f"{i}t.png")]
                    dura = 3 if gancho else 2.6
                    # el gancho ya está puesto en el primer cuadro; las demás entran deslizando, alternando lado
                    x = "0" if gancho else f"'{'-' if i % 2 else ''}W*pow(max(0,1-t/0.35),3)'"
                    fil += f"[a];[a][2]overlay=x={x}:enable='lt(t,{min(dura, d)})'"
                ff(*ent, "-filter_complex", fil + ",format=yuv420p", "-frames:v", round(d * FPS), "-c:v", "libx264", "-crf", 18, f)
            partes.append(f)
            tz = trozos(p["texto"]); np = sum(len(x.split()) for x in tz)
            util, a = d - (0.25 if i < len(piezas) - 1 else 1.2), t
            for x in tz:
                b = a + util * len(x.split()) / np
                linea(a, b, "SubCierre" if p.get("cierre") else "Sub",
                      re.sub(r"\*(.+?)\*", r"{\\c&HFFD38F&}\1{\\r}", x)); a = b
            t += d
        nav.close()
        mar, bla = "&H004D2907", "&H00FFFFFF"
        est = "Style: {},Poppins,88,{},&H00FFFFFF,{},{},-1,0,0,0,100,100,0,0,1,{},0,2,70,70,{},1"
        (tmp / "t.ass").write_text("\n".join([
            "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
            "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            est.format("Sub", bla, mar, mar, 9, 400), est.format("SubCierre", mar, bla, bla, 0, 480), "",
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
