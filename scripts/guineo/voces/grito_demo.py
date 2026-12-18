#!/usr/bin/env python3
"""Grito de gol y cierre del narrador de El Profe (correcciones de Mui, 18/12 04:47).
- Grito: "GOOOOOOOOOOOOOOLLLLLLLLLLLL!!!!!!!!": una O muy larga y después la L también sostenida, como un solo grito.
- El narrador no nombra al comentarista (en el juego rotan): cierre genérico.
Uso: grito_demo.py <ref.wav> <carpeta>  (varias tomas crudas; la O y la L se alargan después por separado)"""
import os, subprocess, sys

GRITOS = ["¡Goooooooooooooooollllllllllll!", "¡GOOOOOOOOOOOOOOLLLLLLLLLLLL!", "¡Gooooooool!"]
CIERRES = [("n6", "¡Qué golazo! ¿Cómo lo viste?"), ("n6b", "¡Qué golazo, qué golazo! ¿Qué me dices de esa jugada?")]
# Mui 18/12 15:03: después del grito el narrador SIGUE en tono alto; recién el comentarista vuelve al tono normal.
# Varias tomas con emoción alta; después se elige la más alta y se iguala al final del grito.
POSTGOL = [("pg_junto", "¡¡De Ecuador!! ¡¡Qué golazo, qué golazo!! ¿¡Cómo lo viste!?"),
           ("pg_equipo", "¡¡De Ecuador!!"),
           ("pg_golazo", "¡¡Qué golazo, qué golazo!! ¿¡Cómo lo viste!?")]


def main(ref, out):
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    for i, g in enumerate(GRITOS):
        for k in range(2):
            if os.path.exists(os.path.join(out, f"grito{i}_{k}.wav")):
                continue
            torch.manual_seed(7000 + 10 * i + k)
            w = m.generate(g, language_id="es", audio_prompt_path=ref, exaggeration=0.85, cfg_weight=0.35, temperature=0.7)
            ta.save(os.path.join(out, f"grito{i}_{k}.wav"), w, m.sr); print("ok", g, k, flush=True)
    for j, (n, t) in enumerate(POSTGOL):
        for k in range(3):
            if os.path.exists(os.path.join(out, f"{n}_{k}.wav")):
                continue
            torch.manual_seed(7200 + 10 * j + k)
            w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=1.4, cfg_weight=0.2, temperature=0.85)
            ta.save(os.path.join(out, f"{n}_{k}.wav"), w, m.sr); print("ok", n, k, flush=True)
    for j, (n, t) in enumerate(CIERRES):
        if os.path.exists(os.path.join(out, n + ".wav")):
            continue
        torch.manual_seed(7100 + j)
        w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=1.0, cfg_weight=0.30, temperature=0.8)
        crudo = os.path.join(out, n + ".crudo.wav"); ta.save(crudo, w, m.sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af", "atempo=1.05,loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ac", "1", "-ar", "24000", os.path.join(out, n + ".wav")], check=True)
        os.remove(crudo); print("ok", n, t, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
