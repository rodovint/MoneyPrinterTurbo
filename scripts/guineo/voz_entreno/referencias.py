"""Plan B (18/12): en vez de entrenar, elegir el mejor trozo de su voz como referencia del clon.
Las rondas 1 y 2 de entrenamiento (LoRA) salieron peor que la voz de hoy, así que aquí se prueba otra cosa:
Chatterbox copia la voz de los primeros 10 s de la referencia, así que se buscan los trozos de 8-12 s más
claros y más parecidos a su voz media entre todas sus grabaciones, y con cada uno se generan las 8 frases.

Uso: python referencias.py DATOS SALIDA N_CANDIDATAS
Deja SALIDA/ref-XX.wav (cada referencia probada), SALIDA/XX/*.mp3, medidas.json y resumen.txt."""
import json, os, sys, time
import numpy as np, torch, soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, os.path.dirname(AQUI))
import voz_clon
from muestras import FRASES
from preparar import REPO, cargar


def candidatas(datos, n):
    d = torch.load(f"{datos}/frases.pt", weights_only=False)
    fs = [f for f in d["frases"] if 8 <= len(f["voz_tok"]) / 25 <= 12.5]
    fs.sort(key=lambda f: -f["sim"])
    elegidas, fuentes = [], set()
    for f in fs:  # una por grabación, para no probar 5 veces el mismo audio
        if f["fuente"] in fuentes:
            continue
        elegidas.append(f); fuentes.add(f["fuente"])
        if len(elegidas) == n:
            break
    return elegidas, d["voz_media"].numpy()


def main(datos, salida, n):
    torch.set_num_threads(os.cpu_count())
    os.makedirs(salida, exist_ok=True)
    elegidas, voz_media = candidatas(datos, n)
    refs = [("hoy", voz_clon.REF, "referencia de hoy (ec-v5)")]
    for i, f in enumerate(elegidas, 1):
        dur = len(f["voz_tok"]) / 25
        a = cargar(os.path.join(REPO, f["fuente"]), 24000)[int(f["ini"] * 24000):int((f["ini"] + dur + 0.2) * 24000)]
        a = a / max(1e-6, np.abs(a).max()) * 0.9
        p = f"{salida}/ref-{i:02d}.wav"
        sf.write(p, a, 24000)
        refs.append((f"{i:02d}", p, f"{f['fuente']} {f['ini']:.1f}s [{f['sim']:.2f}] {f['texto']}"))
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    import librosa
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    filas = []
    for nombre, ref, desc in refs:
        print(f"== {nombre}: {desc}", flush=True)
        os.makedirs(f"{salida}/{nombre}", exist_ok=True)
        for i, t in enumerate(FRASES, 1):
            t1 = time.time()
            dest = f"{salida}/{nombre}/{i:02d}.wav"
            voz_clon.una_frase(m, t, dest, tomas_max=3, ref=ref)
            w, sr = librosa.load(dest, sr=None)
            _, parecido, oido = voz_clon.revisar_toma(torch.from_numpy(w)[None], sr, t)
            w16 = librosa.resample(w, orig_sr=sr, target_sr=16000)
            suya = float(m.ve.embeds_from_wavs([w16], sample_rate=16000)[0] @ voz_media)
            filas.append({"version": nombre, "ref": desc, "n": i, "frase": t, "se_entiende": round(parecido, 3),
                          "parecido_a_su_voz": round(suya, 3), "duracion": round(len(w) / sr, 2),
                          "whisper_oyo": oido, "s": round(time.time() - t1)})
            print(filas[-1], flush=True)
            os.system(f'ffmpeg -loglevel error -y -i {dest} -b:a 128k {dest[:-4]}.mp3 && rm {dest}')
        json.dump(filas, open(f"{salida}/medidas.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{salida}/resumen.txt", "w", encoding="utf-8") as fh:
        for nombre, _, desc in refs:
            fs = [f for f in filas if f["version"] == nombre]
            fh.write(f"{nombre}: se entiende {np.mean([f['se_entiende'] for f in fs]):.3f}, parecido a su voz "
                     f"{np.mean([f['parecido_a_su_voz'] for f in fs]):.3f}, dura {sum(f['duracion'] for f in fs):.1f} s · {desc}\n")
        for f in filas:
            fh.write(f"{f['version']} {f['n']:02d} [{f['se_entiende']:.2f} | {f['parecido_a_su_voz']:.2f}] {f['frase']} -> {f['whisper_oyo']}\n")
    print(open(f"{salida}/resumen.txt").read())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
