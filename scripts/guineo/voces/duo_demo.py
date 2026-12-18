#!/usr/bin/env python3
"""Demo del relato a dos voces de El Profe (Mui 18/12 04:29).
Reglas de Mui: el narrador (voz sintética: Chatterbox con Kokoro Alex) relata; el comentarista (voz de Mui) habla de
táctica y estrategia. El gol es UN solo grito largo y contenido ("GOOOOOOOOOOL", nunca "gol, gol, gol"), con el equipo
que marcó; si fue un buen gol el narrador dice con admiración "¡qué golazo!" y nombra al comentarista, y el comentarista
entra con el mismo tono alto y da su lectura táctica.
Uso: duo_demo.py narrador <ref.wav> <carpeta>   (wav por frase y 3 tomas del grito; el grito se alarga después)
     duo_demo.py comentarista <carpeta>          (voz de Mui; la carpeta se cifra antes de guardarse, el repo es público)"""
import os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
NARRADOR = [  # (archivo, frase, exageración, cfg, temperatura, velocidad)
    ("n0", "Toca Ecuador, la pide el diez, levanta la cabeza.", 0.55, 0.50, 0.70, 1.10),
    ("n1", "¡Abre por derecha, desborda, se mete, se mete!", 0.80, 0.35, 0.75, 1.15),
    ("n2", "¡Remata!... ¡Uy, la sacó el arquero!", 1.10, 0.25, 0.80, 1.15),
    ("n3", "Córner para Ecuador, todos al área.", 0.55, 0.50, 0.70, 1.10),
    ("n4", "¡Centro, segundo palo, cabecea!", 1.10, 0.25, 0.80, 1.15),
    ("n5", "¡De Ecuador!", 1.00, 0.30, 0.75, 1.00),
    ("n6", "¡Qué golazo! ¿Qué te pareció, Mui?", 1.00, 0.30, 0.80, 1.05),
]
GRITO = "¡Goooooooooooool!"
COMENTARISTA = [  # (archivo, frase, emoción alta)
    ("c0", "Fíjate cómo Ecuador junta gente por la izquierda para dejar libre al lateral derecho.", False),
    ("c1", "Buena la del arquero, pero el central quedó mal parado: hay espacio a la espalda de la defensa.", False),
    ("c2", "¡Golazo! Jugada de pizarra: bloqueo en el primer palo y el nueve entrando solo por el segundo.", True),
]


def narrador(ref, out):
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    for i, (n, t, exa, cfg, temp, vel) in enumerate(NARRADOR):
        torch.manual_seed(4000 + i)
        w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=exa, cfg_weight=cfg, temperature=temp)
        crudo = os.path.join(out, n + ".crudo.wav"); ta.save(crudo, w, m.sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af", (f"atempo={vel}," if vel != 1 else "")
                        + "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "24000", os.path.join(out, n + ".wav")], check=True)
        os.remove(crudo); print("ok", n, t, flush=True)
    for k in range(3):  # grito contenido: emoción media-alta, no a tope, para que no se rompa
        torch.manual_seed(5000 + k)
        w = m.generate(GRITO, language_id="es", audio_prompt_path=ref, exaggeration=0.8, cfg_weight=0.4, temperature=0.7)
        ta.save(os.path.join(out, f"grito_{k}.wav"), w, m.sr); print("ok grito", k, flush=True)


def comentarista(out):
    sys.path.insert(0, os.path.dirname(AQUI))
    import torch, torchaudio as ta
    import voz_clon as V
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    # misma cadena de voz que el relato de El Profe del 17/12 (5 % más grave con formantes, ecualizada)
    eq = ("rubberband=pitch=0.95:formant=preserved:pitchq=quality,highpass=f=80,lowpass=f=14500,"
          "equalizer=f=180:t=q:w=0.9:g=1.5,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=2600:t=q:w=0.8:g=2,"
          "equalizer=f=6800:t=q:w=2:g=-1.5,treble=g=1:f=11000,deesser=i=0.25,"
          "acompressor=threshold=-18dB:ratio=2:attack=15:release=150,aecho=0.85:0.6:23|41:0.05|0.03,"
          "loudnorm=I=-16:TP=-1.5:LRA=9")
    for n, t, alta in COMENTARISTA:
        habla = V.seseo(t.strip()); tomas = []
        for k in range(3):
            torch.manual_seed(6000 + k)
            w = V.recortar_cola(m.generate(habla, language_id="es", audio_prompt_path=V.REF,
                                           exaggeration=0.8 if alta else 0.5, cfg_weight=0.5 if alta else 0.75,
                                           temperature=0.65), m.sr, habla)
            p, info = V.puntaje(w, m.sr, habla.replace("!", "."))
            c_, sim, oido = V.revisar_toma(w, m.sr, t); p += c_
            print(f"  {n} toma {k+1}: {info} parecido {sim:.2f} [{oido}] -> {p:.2f}", flush=True)
            tomas.append((p, k, w))
            if min(x[0] for x in tomas) < 0.8:
                break
        p, k, w = min(tomas, key=lambda x: x[0])
        crudo = os.path.join(out, n + ".crudo.wav"); ta.save(crudo, w, m.sr)
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af", eq, "-ac", "1", "-ar", "24000",
                            os.path.join(out, n + ".wav")])
        if r.returncode:  # sin rubberband
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af", eq.split(",", 1)[1], "-ac", "1",
                            "-ar", "24000", os.path.join(out, n + ".wav")], check=True)
        os.remove(crudo); print("ok", n, f"toma {k+1}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "narrador":
        narrador(sys.argv[2], sys.argv[3])
    else:
        comentarista(sys.argv[2])
