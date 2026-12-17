"""Paso 1 del entrenamiento de la voz de Mui (Mui 17/12: "usa todos esos audios que he usado de mi voz").
Corta sus grabaciones de reels en frases de 1,5-14 s con su texto (faster-whisper large-v3-turbo) y las deja
listas para entrenar a Chatterbox: tokens de voz (S3), tokens de texto y huella de voz (VoiceEncoder).

Uso: python preparar.py DATOS [max_archivos]
Deja DATOS/frases.pt y DATOS/informe-datos.txt. Si DATOS/frases.pt ya existe, no hace nada."""
import glob, json, os, re, subprocess, sys, time
import numpy as np, torch

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
# fuera: un clon (no es su voz real), mezclas con música y copias de otro audio
SALTAR = {"mano-suarez-clon.wav", "final-1930-mezcla.m4a", "Clasificación2001.m4a", "bsc-quito.m4a"}


def cargar(f, sr):
    a = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(a, np.float32).copy()


def numeros_en_letras(t):
    from num2words import num2words
    t = re.sub(r"(\d+)%", lambda m: m.group(1) + " por ciento", t)
    return re.sub(r"\d+", lambda m: num2words(int(m.group(0)), lang="es"), t)


def main(datos, max_archivos=None):
    os.makedirs(datos, exist_ok=True)
    if os.path.exists(f"{datos}/frases.pt"):
        print("datos ya preparados"); return
    files = sorted(glob.glob(f"{REPO}/lotes/audio/*") + glob.glob(f"{REPO}/cinecode/voz/*.m4a")
                   + glob.glob(f"{REPO}/scripts/guineo/voz/*.opus"))
    files = [f for f in files if os.path.isfile(f) and os.path.basename(f) not in SALTAR]
    if max_archivos:
        files = files[:max_archivos]
    from faster_whisper import WhisperModel
    t0 = time.time()
    wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
    crudas = []
    for f in files:
        a16 = cargar(f, 16000)
        if len(a16) < 16000:
            continue
        segs, _ = wm.transcribe(a16, language="es", beam_size=5, vad_filter=True, condition_on_previous_text=False)
        segs = [s for s in segs if s.no_speech_prob < 0.5]
        grupos, cur = [], []
        for s in segs:
            if cur and (s.end - cur[0].start > 12 or s.start - cur[-1].end > 0.8):
                grupos.append(cur); cur = []
            cur.append(s)
        if cur:
            grupos.append(cur)
        for g in grupos:
            ini, fin = max(0.0, g[0].start - 0.1), g[-1].end + 0.15
            texto = numeros_en_letras(" ".join(s.text.strip() for s in g)).strip()
            lp = float(np.mean([s.avg_logprob for s in g]))
            if not (1.5 <= fin - ini <= 14) or lp < -0.6 or re.search(r"\d", texto) or len(texto) < 8:
                continue
            crudas.append({"fuente": os.path.relpath(f, REPO), "ini": ini, "fin": fin, "texto": texto, "logprob": lp,
                           "wav16": a16[int(ini * 16000):int(fin * 16000)]})
        print(f"{os.path.basename(f)}: {len(grupos)} tramos ({time.time() - t0:.0f} s)", flush=True)
    del wm
    print(f"Transcripción lista: {len(crudas)} frases en {time.time() - t0:.0f} s", flush=True)

    from chatterbox.mtl_tts import ChatterboxMultilingualTTS, punc_norm
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    emb = m.ve.embeds_from_wavs([c["wav16"] for c in crudas], sample_rate=16000)  # (N, 256), normalizados
    media = emb.mean(0); media /= np.linalg.norm(media)
    sim = emb @ media
    print("parecido con su voz media: p5 %.2f p50 %.2f min %.2f" % (np.percentile(sim, 5), np.median(sim), sim.min()), flush=True)
    hp = m.t3.hp
    frases = []
    for c, s, e in zip(crudas, sim, emb):
        if s < 0.70:  # otra voz (entrevista, video ajeno) o mucho ruido
            print(f"  fuera por voz distinta ({s:.2f}): {c['fuente']} {c['ini']:.0f}s {c['texto'][:50]}", flush=True)
            continue
        tt = m.tokenizer.text_to_tokens(punc_norm(c["texto"]), language_id="es")[0].long()
        st, _ = m.s3gen.tokenizer.forward([c["wav16"]])
        st = st[0].long()
        frases.append({"fuente": c["fuente"], "ini": c["ini"], "texto": c["texto"], "sim": float(s),
                       "texto_tok": torch.cat([torch.tensor([hp.start_text_token]), tt, torch.tensor([hp.stop_text_token])]),
                       "voz_tok": st, "emb": torch.from_numpy(e)})
    torch.save({"frases": frases, "voz_media": torch.from_numpy(media).float()}, f"{datos}/frases.pt")
    dur = sum(len(f["voz_tok"]) for f in frases) / 25 / 60
    with open(f"{datos}/informe-datos.txt", "w", encoding="utf-8") as fh:
        fh.write(f"{len(frases)} frases, {dur:.1f} min de su voz para entrenar (de {len(files)} grabaciones)\n")
        for f in frases:
            fh.write(f"{f['fuente']} {f['ini']:.1f}s [{f['sim']:.2f}] {f['texto']}\n")
    print(f"Listo: {len(frases)} frases, {dur:.1f} min ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)
