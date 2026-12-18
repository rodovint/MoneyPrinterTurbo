"""Paso 3: antes y después. Genera las mismas frases de reel con la voz clonada de hoy (ec-v5) y con el LoRA
entrenado, con el mismo proceso de voz_clon.py (tomas, revisión con whisper, 5 % más grave, ecualización).
Mide cuánto se entiende (whisper) y cuánto se parece a su voz media (VoiceEncoder).

Uso: python muestras.py DATOS SALIDA N_FRASES(0 = todas) LORA.pt [LORA2.pt ...]  (una versión por LoRA)"""
import json, os, sys, time
import numpy as np, torch

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, os.path.dirname(AQUI))
import lora, voz_clon

FRASES = [
    "Y reírse antes de que te gane el susto.",
    "Es el Tin Tin, un duende juguetón al que le encanta hacerte dar vueltas en el mismo lugar.",
    "A Delfín le quedan dos partidos, y lo puede hundir un equipo de Machala.",
    "La Conmebol confirmó que la final se juega en Guayaquil, y no en Cuenca.",
    "El perro de Ramón corrió por la carretera hasta que llegó la lluvia.",
    "Barcelona ganó tres a cero, y Emelec se quedó sin opciones.",
    "¿Se salva Delfín, o Manabí se queda sin Serie A?",
    "Esto fue Guineo Comunicaciones, síguenos para más historias como esta.",
]


def main(datos, salida, n, loras):
    torch.set_num_threads(os.cpu_count())
    frases = FRASES[:n] if n else FRASES
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    import librosa
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    voz_media = torch.load(f"{datos}/frases.pt", weights_only=False)["voz_media"].numpy()
    t3_original = {k: v.clone() for k, v in m.t3.tfmr.state_dict().items()}
    filas = []
    versiones = [("antes", None)] + [(os.path.basename(l)[:-3], l) for l in loras]
    for version, lora_pt in versiones:
        if lora_pt:
            m.t3.tfmr.load_state_dict(t3_original)
            voz_clon.fijar_voz(m, torch.load(lora_pt))
        os.makedirs(f"{salida}/{version}", exist_ok=True)
        for i, t in enumerate(frases, 1):
            t1 = time.time()
            dest = f"{salida}/{version}/{i:02d}.wav"
            voz_clon.una_frase(m, t, dest, tomas_max=3)
            w, sr = librosa.load(dest, sr=None)
            _, parecido, oido = voz_clon.revisar_toma(torch.from_numpy(w)[None], sr, t)
            w16 = librosa.resample(w, orig_sr=sr, target_sr=16000)
            suya = float(m.ve.embeds_from_wavs([w16], sample_rate=16000)[0] @ voz_media)
            filas.append({"version": version, "n": i, "frase": t, "se_entiende": round(parecido, 3),
                          "parecido_a_su_voz": round(suya, 3), "whisper_oyo": oido, "s": round(time.time() - t1)})
            print(filas[-1], flush=True)
            os.system(f'ffmpeg -loglevel error -y -i {dest} -b:a 128k {dest[:-4]}.mp3 && rm {dest}')
    json.dump(filas, open(f"{salida}/medidas.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{salida}/resumen.txt", "w", encoding="utf-8") as fh:
        for v, _ in versiones:
            fs = [f for f in filas if f["version"] == v]
            fh.write(f"{v}: se entiende {np.mean([f['se_entiende'] for f in fs]):.3f}, "
                     f"parecido a su voz {np.mean([f['parecido_a_su_voz'] for f in fs]):.3f}\n")
        for f in filas:
            fh.write(f"{f['version']} {f['n']:02d} [{f['se_entiende']:.2f} | {f['parecido_a_su_voz']:.2f}] {f['frase']} -> {f['whisper_oyo']}\n")
    print(open(f"{salida}/resumen.txt").read())


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], int(a[2]) or None, [l for l in a[3:] if os.path.exists(l)])
