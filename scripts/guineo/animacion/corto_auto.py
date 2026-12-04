"""Guineo Animación en MODO AUTOMÁTICO (Mui 04/12): un solo corto.json con la voz clonada de Mui.

Mui sube SOLO scripts/guineo/animacion/<id>/corto.json y la Action "Guineo Animación" hace todo:
  1) dibujos   -> si faltan las ilustraciones de lotes/img/<id>/, las pide a Cloudflare con el bloque "dibujos".
  2) lote      -> escribe un lote temporal con las "frases" para que voz_clon.py genere la voz clonada de Mui.
  3) resolver  -> une las frases clonadas en lotes/audio/<id>-clon.wav y calcula solos los tramos, subtítulos
                  y el segundo de cada escena. Deja un corto.json "normal" para animar.py.

Campos nuevos del corto.json (además de los de siempre: titulo_fijo, color, ambiente, cierre...):
  "frases": [{"texto": "Frase con tildes.", "dicho": "(opcional) cómo se pronuncia", "pausa": 1.2}, ...]
            "pausa" = silencio dramático extra DESPUÉS de esa frase (máx. 1,5 s; se tapa con redoble).
  "dibujos": {"estilo": "...", "escenas": [{"id": "mano", "prompt": "...", "seed": 7}]}  (formato de dibujar.py)
  escenas:   {"frase": 0, "desfase": 1.5, "img": "mano", ...}  -> entra 1,5 s después del inicio de la frase 0.
             "img" sin "/" = lotes/img/<id>/<img>.png. "titulo_desfase": segundos tras la entrada de la escena.

Uso: python corto_auto.py dibujos|lote|resolver <corto.json> [salida]
"""
import json, os, subprocess, sys, wave

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
sys.path.insert(0, os.path.dirname(AQUI))
GAP = 0.45      # silencio entre frases en el audio unido (animar.py deja 0,25 s entre tramos)
INICIO = 0.3


def cargar(ruta):
    cfg = json.load(open(ruta, encoding="utf-8"))
    cid = os.path.basename(os.path.dirname(os.path.abspath(ruta)))
    return cfg, cid


def img_de(cid, nombre):
    return nombre if "/" in nombre else f"lotes/img/{cid}/{nombre}.png"


def cmd_dibujos(ruta):
    cfg, cid = cargar(ruta)
    spec = cfg.get("dibujos")
    if not spec:
        print("Sin bloque 'dibujos': se usan las imágenes que ya están en el repo"); return
    carpeta = os.path.join(ROOT, "lotes", "img", cid)
    faltan = [e for e in spec["escenas"] if not os.path.exists(os.path.join(carpeta, e["id"] + ".png"))]
    if not faltan:
        print("Las ilustraciones ya existen: no se gasta cupo de Cloudflare"); return
    if not os.environ.get("CF_ACCOUNT_ID") or not os.environ.get("CF_API_TOKEN"):
        sys.exit("::error::Faltan los secretos CF_ACCOUNT_ID y CF_API_TOKEN para dibujar")
    tmp = dict(spec, escenas=faltan)
    tmp.setdefault("ancho", 1080); tmp.setdefault("alto", 1920)
    ruta_tmp = os.path.join(ROOT, "out", f"{cid}-dibujos.json")
    os.makedirs(os.path.dirname(ruta_tmp), exist_ok=True)
    json.dump(tmp, open(ruta_tmp, "w", encoding="utf-8"), ensure_ascii=False)
    import dibujar
    dibujar.main(ruta_tmp, carpeta)
    sigue = [e["id"] for e in spec["escenas"] if not os.path.exists(os.path.join(carpeta, e["id"] + ".png"))]
    if sigue:
        sys.exit(f"::error::No se pudieron dibujar: {', '.join(sigue)} (¿cupo de Cloudflare agotado? se renueva a las 19:00 de Ecuador)")


def lote_path(cid):
    return os.path.join(ROOT, "lotes", f"_corto-{cid}.json")  # en lotes/ para que el clon quede en lotes/audio/clon/


def cmd_lote(ruta):
    cfg, cid = cargar(ruta)
    escenas = [{"texto": f["texto"], "voz": "mui", **({"dicho": f["dicho"]} if f.get("dicho") else {})} for f in cfg["frases"]]
    json.dump([{"titulo": cid, "escenas": escenas}], open(lote_path(cid), "w", encoding="utf-8"), ensure_ascii=False)
    print(lote_path(cid))


def leer_wav(ruta):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", "44100", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return raw


def cmd_resolver(ruta, salida):
    import voz_clon
    cfg, cid = cargar(ruta)
    SR, B = 44100, 2
    pcm, t, tramos, subs, silencios = bytearray(b"\0" * int(INICIO * SR) * B), INICIO, [], [], {}
    for i, f in enumerate(cfg["frases"]):
        w = voz_clon.ruta(lote_path(cid), f.get("dicho", f["texto"]))
        if not os.path.exists(w):
            sys.exit(f"::error::Falta la voz clonada de la frase {i + 1}: {f['texto']}")
        raw = leer_wav(w)
        dur = len(raw) / B / SR
        tramos.append([round(t - 0.05, 3), round(t + dur + 0.05, 3)])
        subs.append([round(t, 3), round(t + dur, 3), f["texto"]])
        if f.get("pausa"):
            silencios[str(round(t + dur, 3))] = min(1.5, float(f["pausa"]))
        pcm += raw + b"\0" * (int(GAP * SR) * B)
        t += dur + GAP
    voz = os.path.join(ROOT, "lotes", "audio", f"{cid}-clon.wav")
    with wave.open(voz, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(B); wv.setframerate(SR); wv.writeframes(bytes(pcm))
    out = {k: v for k, v in cfg.items() if k not in ("frases", "dibujos")}
    out.update(voz=os.path.relpath(voz, ROOT), tramos=tramos, subtitulos=subs, silencios=silencios)
    escenas = []
    for e in cfg["escenas"]:
        e = dict(e)
        if "frase" in e:
            e["t"] = round(subs[e.pop("frase")][0] + float(e.pop("desfase", 0)), 3)
        if "titulo_desfase" in e:
            e["titulo_en"] = round(e["t"] + float(e.pop("titulo_desfase")), 3)
        if e.get("efecto") == "apagon" and "apagon_desfase" in e:
            e["apagon_en"] = round(e["t"] + float(e.pop("apagon_desfase")), 3)
        if e.get("img"):
            e["img"] = img_de(cid, e["img"])
        escenas.append(e)
    out["escenas"] = sorted(escenas, key=lambda e: e["t"])
    json.dump(out, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Voz clonada unida: {voz} ({t:.1f} s) · {len(tramos)} frases · {len(escenas)} escenas -> {salida}")


if __name__ == "__main__":
    accion, ruta = sys.argv[1], sys.argv[2]
    {"dibujos": lambda: cmd_dibujos(ruta), "lote": lambda: cmd_lote(ruta),
     "resolver": lambda: cmd_resolver(ruta, sys.argv[3])}[accion]()