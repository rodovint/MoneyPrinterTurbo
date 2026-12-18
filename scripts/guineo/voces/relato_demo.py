#!/usr/bin/env python3
"""Demo de narrador para El Profe (Mui 18/12): Chatterbox con la voz sintética de Kokoro Alex (no copia a nadie).
Dos versiones de la misma jugada para comparar:
  plano  = mismos ajustes en todas las frases
  estilo = la emoción, el ritmo y la soltura cambian según la jugada (calma, se arma, peligro, gol),
           como sube un relato de radio, con el guion escrito en frases cortas y repetidas.
Uso: relato_demo.py <ref.wav> <carpeta>. Deja <carpeta>/<version>_<n>.mp3, una frase por archivo."""
import os, subprocess, sys

# (frase, nivel) nivel 0 calma, 1 se arma, 2 peligro, 3 gol
JUGADA = [
    ("Toca Ecuador en la mitad de la cancha. La pide el diez, levanta la cabeza.", 0),
    ("Abre por la derecha... desborda... se mete al área...", 1),
    ("¡Remata, remata!... ¡La sacó el arquero!", 2),
    ("Tiro de esquina para Ecuador. Se acomodan todos en el área.", 0),
    ("Centro pasado, al segundo palo... ¡cabecea!", 2),
    ("¡Gooool! ¡Gol de Ecuador! ¡Gol, gol, gol de Ecuador!", 3),
]
# exageración, cfg (más bajo = más suelto y rápido), temperatura, velocidad final
NIVEL = {0: (0.40, 0.70, 0.60, 1.00), 1: (0.60, 0.50, 0.70, 1.06), 2: (0.85, 0.35, 0.75, 1.10), 3: (1.00, 0.30, 0.80, 1.04)}
PLANO = (0.50, 0.50, 0.65, 1.00)
# Mui 18/12 04:18 "más ritmo y emoción": guion más corto y seguido, todo más rápido y suelto
JUGADA_MAS = [
    ("Toca Ecuador, la pide el diez, levanta la cabeza.", 0),
    ("¡Abre por derecha, desborda, se mete, se mete!", 1),
    ("¡Remata, remata!... ¡Uy, la sacó el arquero!", 2),
    ("Córner para Ecuador, todos al área.", 0),
    ("¡Centro, segundo palo, cabecea!", 2),
    ("¡Goooooool! ¡Gol de Ecuador! ¡Gol, gol, gol, gol de Ecuador!", 3),
]
NIVEL_MAS = {0: (0.55, 0.50, 0.70, 1.10), 1: (0.80, 0.35, 0.75, 1.15), 2: (1.10, 0.25, 0.80, 1.18), 3: (1.30, 0.25, 0.85, 1.08)}


def main(ref, out):
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    versiones = sys.argv[3].split(",") if len(sys.argv) > 3 else ["plano", "estilo"]
    for version in versiones:
        for i, (t, nivel) in enumerate(JUGADA_MAS if version == "mas" else JUGADA):
            exa, cfg, temp, vel = {"plano": PLANO}.get(version) or (NIVEL_MAS if version == "mas" else NIVEL)[nivel]
            torch.manual_seed(3000 + i)
            w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=exa, cfg_weight=cfg, temperature=temp)
            crudo = os.path.join(out, f"{version}_{i}.wav")
            ta.save(crudo, w, m.sr)
            filtro = f"atempo={vel}," if vel != 1.0 else ""
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af",
                            filtro + "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "24000",
                            "-c:a", "libmp3lame", "-b:a", "96k", crudo[:-4] + ".mp3"], check=True)
            os.remove(crudo)
            print("ok", version, i, t, flush=True)


main(sys.argv[1], sys.argv[2])  # 3er argumento opcional: versiones, ej. "mas"
