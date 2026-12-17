#!/usr/bin/env python3
"""Frases de emoción del relator de El Profe con la voz clonada de Mui (Chatterbox, CPU).
Reusa las reglas de voz_clon.py: seseo, cola recortada, puntaje y revisión con whisper.
Mui 17/12: 5 % más grave, ecualizada para resaltar su voz sin que suene digital:
el tono se baja con rubberband conservando los formantes (el pitch_shift de torchaudio deja timbre metálico),
cuerpo suave en graves, menos caja en 420 Hz, presencia ancha en 2,6 kHz, se calma el brillo artificial en 6,8 kHz,
compresión suave y una sala muy leve. Deja salida_relato/<tipo>_<n>.mp3 (mono, 24 kHz)."""
import json, os, shutil, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import voz_clon as V

OUT = sys.argv[1] if len(sys.argv) > 1 else "salida_relato"
FR = json.load(open(os.path.join(AQUI, "frases.json"), encoding="utf-8"))
EMO = {"gol", "l3", "l2", "penal", "atajada", "palo", "travesano", "roja", "anulado", "afuera"}
EQ = ("highpass=f=80,lowpass=f=14500,equalizer=f=180:t=q:w=0.9:g=1.5,equalizer=f=420:t=q:w=1.2:g=-2,"
      "equalizer=f=2600:t=q:w=0.8:g=2,equalizer=f=6800:t=q:w=2:g=-1.5,treble=g=1:f=11000,deesser=i=0.25,"
      "acompressor=threshold=-18dB:ratio=2:attack=15:release=150,aecho=0.85:0.6:23|41:0.05|0.03,"
      "loudnorm=I=-16:TP=-1.5:LRA=9")

def afinar(src, dst):
    for pre in ("rubberband=pitch=0.95:formant=preserved:pitchq=quality,", None):
        if pre is None:  # sin rubberband: se baja el tono con torchaudio como en los reels
            import torchaudio as ta
            w, sr = ta.load(src)
            ta.save(src, ta.functional.pitch_shift(w, sr, n_steps=-0.89), sr)
            pre = ""
            print("::warning::rubberband no disponible, tono con torchaudio", flush=True)
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af", pre + EQ,
                            "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "64k", dst])
        if r.returncode == 0:
            return

def main():
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    os.makedirs(OUT, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time(); m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); print(f"modelo {time.time()-t0:.0f}s", flush=True)
    for kind, lista in FR.items():
        for i, t in enumerate(lista):
            dest = os.path.join(OUT, f"{kind}_{i}.mp3")
            if os.path.exists(dest):
                continue
            t1 = time.time(); emo = kind in EMO
            habla = V.seseo(t.strip())
            tomas = []
            for k in range(3):
                torch.manual_seed(2000 + k)
                w = V.recortar_cola(m.generate(habla, language_id="es", audio_prompt_path=V.REF,
                                               exaggeration=0.75 if emo else 0.5, cfg_weight=0.55 if emo else 0.75,
                                               temperature=0.65), m.sr, habla)
                p, info = V.puntaje(w, m.sr, habla.replace("!", "."))
                c_, sim, oido = V.revisar_toma(w, m.sr, t)
                p += c_
                print(f"  {kind}_{i} toma {k+1}: {info} parecido {sim:.2f} [{oido}] -> {p:.2f}", flush=True)
                tomas.append((p, k, w))
                if min(x[0] for x in tomas) < 0.8:
                    break
            p, k, wav = min(tomas, key=lambda x: x[0])
            crudo = dest[:-4] + ".crudo.wav"
            ta.save(crudo, wav, m.sr)
            afinar(crudo, dest)
            os.remove(crudo)
            print(f"ok {kind}_{i} ({time.time()-t1:.0f}s, toma {k+1}, puntaje {p:.2f}): {t}", flush=True)

main()
