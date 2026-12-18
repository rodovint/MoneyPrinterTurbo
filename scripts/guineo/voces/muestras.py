#!/usr/bin/env python3
"""Muestras de voces sintéticas de uso libre para acompañar a Mui en el relato de El Profe (18/12).
Todas dicen las mismas 4 frases. Uso: muestras.py <motor> <carpeta>
motores: kokoro | piper | parler | chatterbox (este último clona la voz de Kokoro Alex, que es sintética).
Cada voz queda en <carpeta>/<nn>_<motor>_<voz>.mp3 (frases seguidas, pausa corta, volumen parejo)."""
import os, subprocess, sys, tempfile, urllib.request, wave

FRASES = [
    "Buenas noches, Ecuador. Arranca el partido en el Atahualpa, estadio lleno y mucho frío.",
    "Centro al área, cabecea el nueve... ¡la saca el arquero! ¡Qué atajada!",
    "Ojo ahí, compañera, esa entrada merecía tarjeta amarilla.",
    "¡Gooool! ¡Gol de Ecuador! ¡Golazo en el último minuto!",
]
REF_TXT = ("Muy buenas noches, amigos del fútbol. Hoy tenemos un partido muy importante, "
           "con dos equipos que salen a ganar desde el primer minuto.")
TMP = tempfile.mkdtemp()


def guardar_wav(path, audio, sr):
    import numpy as np
    a = np.clip(np.asarray(audio, dtype="float32").reshape(-1), -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(sr))
        w.writeframes((a * 32767).astype("<i2").tobytes())


def unir(wavs, dest):
    """Frases seguidas con 0,6 s de pausa, volumen normalizado, mp3 mono."""
    lst = os.path.join(TMP, "lista.txt")
    sil = os.path.join(TMP, "sil.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", "0.6", sil], check=True)
    norm = []
    for i, w in enumerate(wavs):
        n = os.path.join(TMP, f"n{i}.wav")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-ac", "1", "-ar", "24000", n], check=True)
        norm += [n, sil]
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in norm)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "24000",
                    "-c:a", "libmp3lame", "-b:a", "96k", dest], check=True)
    print("ok", dest, flush=True)


def bajar(url, dest):
    if not os.path.exists(dest):
        print("bajando", url, flush=True)
        urllib.request.urlretrieve(url, dest)
    return dest


def kokoro(out):
    from kokoro_onnx import Kokoro
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    k = Kokoro(bajar(base + "kokoro-v1.0.onnx", os.path.join(TMP, "k.onnx")),
               bajar(base + "voices-v1.0.bin", os.path.join(TMP, "v.bin")))
    voces = [("em_alex", 1.05), ("em_santa", 1.05), ("ef_dora", 1.05)]
    disp = set(k.get_voices())
    for n, (voz, vel) in enumerate(voces, 1):
        if voz not in disp:
            print("::warning::falta la voz", voz, flush=True); continue
        wavs = []
        for i, t in enumerate(FRASES):
            a, sr = k.create(t, voice=voz, speed=vel, lang="es-419")
            p = os.path.join(TMP, f"{voz}_{i}.wav"); guardar_wav(p, a, sr); wavs.append(p)
        unir(wavs, os.path.join(out, f"0{n}_kokoro_{voz.split('_')[1]}.mp3"))
    a, sr = k.create(REF_TXT, voice="em_alex", speed=1.0, lang="es-419")  # referencia para Chatterbox
    guardar_wav(os.path.join(out, "ref_kokoro_alex.wav"), a, sr)


PIPER = [("es/es_MX/ald/medium", "es_MX-ald-medium", "mexico_ald"),
         ("es/es_MX/claude/high", "es_MX-claude-high", "mexico_claude"),
         ("es/es_ES/davefx/medium", "es_ES-davefx-medium", "espana_davefx"),
         ("es/es_AR/daniela/high", "es_AR-daniela-high", "argentina_daniela")]


def piper(out):
    from piper import PiperVoice
    hf = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
    lic = []
    for n, (ruta, nombre, corto) in enumerate(PIPER, 4):
        try:
            m = bajar(f"{hf}{ruta}/{nombre}.onnx", os.path.join(TMP, nombre + ".onnx"))
            bajar(f"{hf}{ruta}/{nombre}.onnx.json", os.path.join(TMP, nombre + ".onnx.json"))
            card = bajar(f"{hf}{ruta}/MODEL_CARD", os.path.join(TMP, nombre + ".card"))
            lic.append(f"## {nombre}\n\n" + open(card, encoding="utf-8").read().strip() + "\n")
            v = PiperVoice.load(m)
            wavs = []
            for i, t in enumerate(FRASES):
                p = os.path.join(TMP, f"{nombre}_{i}.wav")
                with wave.open(p, "wb") as wf:
                    (v.synthesize_wav if hasattr(v, "synthesize_wav") else v.synthesize)(t, wf)
                wavs.append(p)
            unir(wavs, os.path.join(out, f"{n:02d}_piper_{corto}.mp3"))
        except Exception as e:
            print(f"::warning::piper {nombre}: {e}", flush=True)
    open(os.path.join(out, "LICENCIAS_piper.md"), "w", encoding="utf-8").write("\n".join(lic))


def parler(out):
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    repo = "parler-tts/parler-tts-mini-multilingual-v1.1"
    model = ParlerTTSForConditionalGeneration.from_pretrained(repo)
    tok = AutoTokenizer.from_pretrained(repo)
    dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    desc = {
        "hombre": "A male speaker with a warm, slightly deep voice delivers lively Spanish sports commentary "
                  "at a moderately fast pace with expressive intonation. The recording is very clear with no background noise.",
        "mujer": "A female speaker delivers lively Spanish sports commentary at a moderately fast pace with an "
                 "expressive, animated tone. The recording is very clear with no background noise.",
    }
    for n, (corto, d) in enumerate(desc.items(), 8):
        wavs = []
        for i, t in enumerate(FRASES):
            torch.manual_seed(100 + i)
            g = model.generate(input_ids=dtok(d, return_tensors="pt").input_ids,
                               prompt_input_ids=tok(t, return_tensors="pt").input_ids)
            p = os.path.join(TMP, f"parler_{corto}_{i}.wav")
            guardar_wav(p, g.cpu().numpy().squeeze(), model.config.sampling_rate); wavs.append(p)
        unir(wavs, os.path.join(out, f"{n:02d}_parler_{corto}.mp3"))


def chatterbox(out, ref):
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for n, (corto, exa) in enumerate([("alex_emocion", 0.75)], 10):
        wavs = []
        for i, t in enumerate(FRASES):
            torch.manual_seed(2000 + i)
            emo = "!" in t
            w = m.generate(t, language_id="es", audio_prompt_path=ref,
                           exaggeration=exa if emo else 0.5, cfg_weight=0.5 if emo else 0.7, temperature=0.65)
            p = os.path.join(TMP, f"cb_{i}.wav"); ta.save(p, w, m.sr); wavs.append(p)
        unir(wavs, os.path.join(out, f"{n:02d}_chatterbox_{corto}.mp3"))


if __name__ == "__main__":
    motor, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if motor == "chatterbox":
        chatterbox(out, sys.argv[3])
    else:
        globals()[motor](out)
