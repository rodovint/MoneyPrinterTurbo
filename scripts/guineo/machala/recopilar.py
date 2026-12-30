"""Recopilación semanal "Machala esta semana": pega clips verticales con narración.

Uso: python3 scripts/guineo/machala/recopilar.py edicion.json salida.mp4

edicion.json (rutas relativas al propio JSON; los clips NUNCA van al repo):
{
  "etiqueta": "Machala esta semana",      cinta verde fija de arriba
  "gancho": "¿Era una multa?",            cinta grande, ya puesta en el primer cuadro
  "musica": "fondo.wav",                  opcional: va muy baja y se agacha con la voz
  "audio": "narracion.m4a",               opcional: la voz de Mui
  "piezas": [
    {"archivo": "clips/1.mp4", "credito": "@cuenta · TikTok",
     "texto": "Lo que se narra; *esto* sale en celeste.",
     "titulo": "El amigo secreto", "nombre": "Gollo", "dato": "47 mil vistas",
                                          cintas celeste, blanca y roja (2,6 s)
     "cintas_y": 1000,                    altura de las cintas: que no tapen caras ni la acción
     "palabras": [["Lo", 0.1, 0.3], ...], opcional: tiempos exactos de la voz (uno por palabra)
     "seg": 6.2,                          opcional: duración exacta
     "tramos": [[0.0, 1.0, 0.5, 0.5], [3.0, 1.8, 0.6, 0.3]]},
    {"archivo": "clips/2.mp4", "credito": "@cuenta · TikTok", "titulo": "...",
     "texto": "Presentación de unos 3 s.",     FORMATO DE MUI (30/12/2026): ella presenta ~3 s
     "desde": 10.0, "original": 5.0,           y luego suena el video solo, 5 s o más si lo que dicen importa
     "encuadre_voz": [1.3, 0.5, 0.4],          zoom y centro mientras ella habla
     "encuadres": [[1, 0.5, 0.5], [1.15, 0.5, 0.5]],  se reparten el tiempo del original, sin cortarlo
     "dice": [[10.0, 12.3, "Lo que dicen"]],   subtítulo verde del original, en segundos del clip
     "voz_en": 8.0,                            opcional: otro momento del clip mientras ella habla
     "sonido": "musica"},                      solo si el clip lleva una canción: usa nuestra marimba
    {"cierre": true, "titulo": "Más historias", "texto": "Frase de cierre (solo voz)."}
  ]
}
tramo = [segundo de inicio, zoom, centro x (0-1), centro y (0-1)].
Estilo "Cintas en movimiento" (lo eligió Mui el 29/12/2026) con los colores de la
bandera de Machala: celeste = título, blanco = creador, rojo = vistas, verde = nombre
del programa. Letra Montserrat Black (fonts/MachalaBlack.ttf). Necesita Chrome.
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
ESTILO = f"""@font-face{{font-family:M;src:url(file://{FUENTES}/MachalaBlack.ttf)}}
*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;position:relative;font-family:M;color:#fff;overflow:hidden}}
.k{{position:absolute;left:-70px;transform:skewX(-12deg);padding:18px 58px 22px 134px;white-space:nowrap;line-height:1.05}}.k b{{display:block;font-weight:400;transform:skewX(12deg)}}
.cr{{position:absolute;left:64px;top:196px;font-size:32px;text-shadow:0 3px 8px #000,0 0 5px #000}}
.ci{{position:absolute;inset:0;background:{CEL}}}.ci i{{position:absolute;transform:skewY(-6deg)}}.ci h1,.ci h2{{position:absolute;left:64px;right:64px;font-weight:400;line-height:1.06;text-wrap:balance}}
.ci h1{{top:170px;font-size:112px}}.ci h2{{bottom:170px;font-size:78px;text-align:center}}.ci img{{position:absolute;width:580px;left:250px;top:735px}}"""


def cinta(texto, fondo, y, cuerpo, color="#fff"):
    return f'<div class=k style="top:{y}px;background:{fondo};color:{color};font-size:{cuerpo}px"><b>{escape(texto)}</b></div>'


def dibujo(pagina, cuerpo, f):
    """PNG transparente de 1080x1920 con el estilo de arriba. Avisa si algo se sale de la pantalla."""
    h = f.with_suffix(".html")
    h.write_text(f"<!doctype html><meta charset=utf-8><style>{ESTILO}</style>{cuerpo}")
    pagina.goto(f"file://{h}"); pagina.evaluate("document.fonts.ready.then(()=>1)")
    ancho = pagina.evaluate("Math.max(0,...[...document.querySelectorAll('.k b')].map(e=>e.getBoundingClientRect().right))")
    if ancho > W - 40:
        sys.exit(f"La cinta no cabe ({ancho:.0f} px): acorta el texto en {f.name}")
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
        durs[-1] += 0.8
    else:
        durs = [p.get("seg") or w / 2.75 + 0.4 for w, p in zip(pal, piezas)]

    for p, w, d in zip(piezas, pal, list(durs)):   # formato voz + sonido original
        if p.get("original"):
            v = round(p.get("voz_seg", w / 2.75 + 0.4) * FPS) / FPS
            o, enc = round(p["original"] * FPS) / FPS, p.get("encuadres", [[1, .5, .5]])
            cor = [round(o * FPS * j / len(enc)) / FPS for j in range(len(enc) + 1)]
            p["_v"], p["_o"] = v, o
            p["_ini"] = p.get("voz_en", p["desde"] - v)
            if p["_ini"] < 0:
                sys.exit(f"{p['archivo']}: no hay {v:.1f} s antes de 'desde'; usa 'voz_en'")
            p["tramos"] = [[p["_ini"], *p.get("encuadre_voz", enc[0]), v]] + [
                [p["desde"] + a, *e, b - a] for e, a, b in zip(enc, cor, cor[1:])]
    durs = [p["_v"] + p["_o"] if "_v" in p else d for p, d in zip(piezas, durs)]
    # duraciones en cuadros exactos: si no, imagen y subtítulos se van separando
    durs = [d if "_v" in p else round(d / m * FPS) * m / FPS for p, d, m in ((p, d, len(p.get("tramos", [0]))) for p, d in zip(piezas, durs))]
    ev, t = [], 0.0
    def linea(a, b, estilo, txt):
        ev.append(f"Dialogue: 0,{hms(a)},{hms(b)},{estilo},,0,0,0,,{txt}")
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        tmp, partes = Path(tmp), []
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        nav = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pag = nav.new_page(viewport={"width": W, "height": H})
        etiqueta, golpes, pistas, tramos_mus = ed.get("etiqueta", "Machala esta semana"), [], [], []
        for i, (p, d) in enumerate(zip(piezas, durs)):
            f = tmp / f"{i}.mp4"
            if p.get("cierre"):
                fondo = dibujo(pag, f'<div class=ci><i style="left:-80px;right:-80px;top:700px;height:660px;background:#fff"></i>'
                               f'<i style="left:-80px;width:620px;top:1380px;height:900px;background:{ROJ}"></i>'
                               f'<i style="right:-80px;width:620px;top:1315px;height:900px;background:{VER}"></i>'
                               f'<h1>{escape(p.get("titulo", "Más historias de gente como tú"))}</h1><img src="file://{LOGO}">'
                               f'<h2>Sigue a Guineo<br>Comunicaciones</h2></div>', tmp / f"{i}.png")
                ff("-loop", 1, "-framerate", FPS, "-i", fondo, "-frames:v", round(d * FPS), "-vf",
                   f"scale=w='trunc({W}*(1+0.045*t/{d})/2)*2':h='trunc({H}*(1+0.045*t/{d})/2)*2':eval=frame,crop={W}:{H},setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", 18, f)
            else:
                clip, n, cortes = base / p["archivo"], len(p["tramos"]), []
                total = duracion(clip)
                for j, (ini, z, cx, cy, *s) in enumerate(p["tramos"]):
                    s, c = s[0] if s else d / n, tmp / f"{i}-{j}.mp4"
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
                fijo = dibujo(pag, cinta(etiqueta, VER, 92, 50) + f'<div class=cr>Video: {escape(p["credito"])}</div>', tmp / f"{i}f.png")
                gancho, y = ed.get("gancho") if i == 0 else None, p.get("cintas_y", 1000)
                ent, fil = ["-f", "concat", "-safe", 0, "-i", tmp / f"{i}.txt", "-i", fijo], "[0][1]overlay"
                capas = ([cinta(gancho, CEL, y, 96)] if gancho else
                         [cinta(p["titulo"], CEL, y, 84)] + [cinta(p[k], c, y + dy, 54, col) for k, c, dy, col in
                          (("nombre", "#fff", 124, MAR), ("dato", ROJ, 220, "#fff")) if p.get(k)] if p.get("titulo") else [])
                sale = min(2.8 if gancho else 2.6, d - 0.3)
                for j, c in enumerate(capas):
                    ent += ["-i", dibujo(pag, c, tmp / f"{i}k{j}.png")]
                    # entran de a una desde la izquierda y se van igual; el gancho ya está en el primer cuadro
                    a, b = (-1 if gancho else 0.05 + 0.16 * j), sale + 0.07 * j
                    if not gancho:
                        golpes.append(t + a)
                    x = f"if(lt(t,{a}),-W,if(lt(t,{a}+0.3),-W*pow(1-(t-{a})/0.3,3),if(lt(t,{b}),0,-W*pow((t-{b})/0.2,2))))"
                    fil += f"[a{j}];[a{j}][{j+2}]overlay=x='{x}':enable='lt(t,{b}+0.2)'"
                ff(*ent, "-filter_complex", fil + ",format=yuv420p", "-frames:v", round(d * FPS), "-c:v", "libx264", "-crf", 18, f)
            partes.append(f)
            tz = trozos(p["texto"]); np = sum(len(x.split()) for x in tz)
            v = p.get("_v", d)
            util, a, voz, k = v - 0.25, t, p.get("palabras"), 0
            if voz and len(voz) != np:
                sys.exit(f"Pieza {i}: 'palabras' trae {len(voz)} y el texto tiene {np}")
            for x in () if p.get("cierre") else tz:   # el cierre ya lleva su texto dibujado
                k += len(x.split())
                b = t + (voz[k][1] if k < np else min(voz[-1][2] + 0.2, v)) if voz else a + util * len(x.split()) / np
                linea(a, b, "Sub", re.sub(r"\*(.+?)\*", r"{\\c&HFFD38F&}\1{\\r}", x)); a = b
            for ini, fin, x in p.get("dice", []):
                ta = trozos(x); nd, a = sum(len(y.split()) for y in ta), t + v + ini - p["desde"]
                for y in ta:
                    b = a + (fin - ini) * len(y.split()) / nd
                    linea(a, min(b, t + d), "Dice", y); a = b
            if "_v" in p and p.get("sonido") != "musica":
                pistas.append((base / p["archivo"], p["desde"], 0, d - v, t + v) if "voz_en" in p else   # otro momento: mudo mientras ella habla
                              (base / p["archivo"], p["_ini"], v, d, t))
            else:   # la marimba suena bajo la voz y sube cuando el clip queda solo
                tramos_mus.append((t, t + v, 1.0))
                if v < d:
                    tramos_mus.append((t + v, t + d, 2.6))
            t += d
        nav.close()
        mar, bla = "&H004D2907", "&H00FFFFFF"
        est = "Style: {},MachalaBlack,86,{},&H00FFFFFF,{},{},0,0,0,0,100,100,0,0,1,{},0,2,70,70,{},1"
        (tmp / "t.ass").write_text("\n".join([
            "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
            "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            est.format("Sub", bla, mar, mar, 9, 400), est.format("Dice", bla, "&H00246807", "&H00246807", 11, 400), "",
            "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text", *ev]))
        (tmp / "l.txt").write_text("".join(f"file '{f}'\n" for f in partes))
        ent = ["-f", "concat", "-safe", 0, "-i", tmp / "l.txt"]
        # sonido: voz + música muy baja que se agacha con la voz + un soplido por cada cinta
        silencio = f"anullsrc=r=48000:cl=stereo,atrim=0:{t}"
        ent += ["-i", audio] if audio else ["-f", "lavfi", "-i", silencio]
        mezcla, n = "[1]aresample=48000,loudnorm=I=-15:TP=-2:LRA=9,aformat=channel_layouts=stereo,apad,asplit[v][s];", 2
        if not audio:
            mezcla = "[1]asplit[v][s];"
        if ed.get("musica"):
            ent += ["-stream_loop", -1, "-i", base / ed["musica"]]
            sube = "+".join(f"{g}*between(t,{a:.3f},{b:.3f})*min(1,min((t-{a:.3f})/0.15+0.05,({b:.3f}-t)/0.15+0.05))" for a, b, g in tramos_mus) or "0"
            mezcla += (f"[{n}]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-27:TP=-6,atrim=0:{t},volume='{sube}':eval=frame,afade=t=out:st={t-1.2}:d=1.2[m0];"
                       "[m0][s]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[m];")
        else:
            mezcla += f"[s]anullsink;{silencio}[m];"
        extra = ""
        for j, (clip, ini, v, d, t0) in enumerate(pistas):   # sonido original: al fondo mientras ella habla, luego al frente
            w = tmp / f"o{j}.wav"
            med = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ini + v), "-t", str(d - v), "-i", str(clip), "-vn", "-af", "volumedetect",
                                  "-f", "null", "-"], capture_output=True, text=True).stderr
            gana = min(22, -18 - float(re.search(r"mean_volume: (\S+)", med)[1]))   # ganancia fija: loudnorm falla en trozos cortos
            ff("-ss", ini, "-t", d, "-i", clip, "-vn", "-af",
               f"aresample=48000,volume={gana:.1f}dB,alimiter=limit=0.75:level=0,volume='if(lt(t,{v}),0.13,min(1,0.13+(t-{v})/0.12))':eval=frame,"
               f"afade=t=in:d=0.08,apad,atrim=0:{d},afade=t=out:st={d-0.15}:d=0.15,aformat=channel_layouts=stereo", w)
            ent += ["-i", w]
            mezcla += f"[{n + bool(ed.get('musica')) + j}]adelay={round(t0*1000)}:all=1[o{j}];"; extra += f"[o{j}]"
        if golpes:
            mezcla += (f"anoisesrc=r=48000:c=pink:d=0.3:a=0.5,bandpass=f=1500:w=1300,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.18,"
                       f"volume=0.35,aformat=channel_layouts=stereo,asplit={len(golpes)}" + "".join(f"[g{j}]" for j in range(len(golpes))) + ";"
                       + "".join(f"[g{j}]adelay={int(g*1000)}:all=1[h{j}];" for j, g in enumerate(golpes)))
        mezcla += "[v][m]" + extra + "".join(f"[h{j}]" for j in range(len(golpes))) + f"amix=inputs={2+len(pistas)+len(golpes)}:normalize=0:duration=longest,alimiter=limit=0.84:level=0,atrim=0:{t}[a]"
        ff(*ent, "-filter_complex", mezcla, "-map", "0:v", "-map", "[a]", "-vf", f"ass={tmp}/t.ass:fontsdir={FUENTES}",
           "-t", f"{t:.2f}", "-c:v", "libx264", "-crf", 20, "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-ar", 48000, "-b:a", "160k", "-movflags", "+faststart", salida)
    print(f"{salida}: {t:.1f} s, {sum(pal)} palabras")
    a = 0
    for p, d in zip(piezas, durs):
        print(f"  {a:5.1f}-{a+d:5.1f}  {p.get('credito', 'cierre')}"); a += d


main()
