#!/usr/bin/env python3
"""Relato a dos voces para TODAS las jugadas del partido de El Profe (Mui 18/12 15:15: "En todo el partido").
Reglas en REGLAS_RELATO.md: narrador = voz sintética libre (Chatterbox con Kokoro Alex); comentarista = voz de Mui
(afinada después con afinar_voz.py), habla de táctica y estrategia, frases de 8 a 15 palabras, sin nombres.
Gol: un solo grito sostenido (se arma aparte), luego el equipo (de casa o visitante) y, si fue golazo, "¡qué golazo!"
con pase al comentarista sin nombrarlo, todo en tono alto; recién el comentarista vuelve al tono normal.
Uso: partido_voces.py narrador <ref.wav> <carpeta> | partido_voces.py comentarista <carpeta> (se cifra antes de guardarse)"""
import os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CALMA, PELIGRO, GRANDE = (0.55, 0.50, 0.70), (0.90, 0.30, 0.78), (1.15, 0.25, 0.80)
NARRADOR = {  # tipo: [(frase, ajustes)]
    "l2": [("¡Se acerca al área, ojo!", PELIGRO), ("¡Peligro, viene el ataque!", PELIGRO), ("¡Encara y busca el espacio!", PELIGRO)],
    "l3": [("¡Está en el área, puede ser!", GRANDE), ("¡Se mete, se mete, cuidado!", GRANDE), ("¡Frente al arco, va, va!", GRANDE),
           ("¡Queda mano a mano!", GRANDE)],
    "afuera": [("¡Afuera, por poquito!", PELIGRO), ("¡Se fue desviado!", PELIGRO), ("¡Cerquita, pero afuera!", PELIGRO)],
    "atajada": [("¡Qué atajada!", GRANDE), ("¡Tapadón del arquero!", GRANDE), ("¡La sacó el arquero, increíble!", GRANDE)],
    "palo": [("¡Uyyy, en el palo!", GRANDE)],
    "travesano": [("¡Uyyy, en el travesaño!", GRANDE)],
    "corner": [("Tiro de esquina, todos al área.", CALMA), ("Córner, se acomodan en el área.", CALMA)],
    "penal": [("¡Penal! ¡El árbitro marca penal!", GRANDE), ("¡Penal, señalado el punto blanco!", GRANDE)],
    "anulado": [("¡No, no, no! Gol anulado.", GRANDE)],
    "offside": [("Bandera arriba: fuera de lugar.", CALMA)],
    "libre": [("Tiro libre, se arma la barrera.", CALMA)],
    "amarilla": [("Tarjeta amarilla.", CALMA)],
    "roja": [("¡Roja! Se va expulsado.", GRANDE)],
    "lesion": [("Se queda en el piso un jugador. Atención.", CALMA)],
    "st2": [("¡Arranca el segundo tiempo!", PELIGRO)],
    "fin": [("¡Terminó el partido!", PELIGRO)],
}
# después del grito: tono alto (se sube después y se elige la toma con más voz)
POSTGOL = {
    "gol_casa": "¡¡Del equipo de casa!!", "gol_visita": "¡¡Del equipo visitante!!",
    "golazo_casa": "¡¡Del equipo de casa!! ¡¡Qué golazo, qué golazo!! ¿¡Cómo lo viste!?",
    "golazo_visita": "¡¡Del equipo visitante!! ¡¡Qué golazo, qué golazo!! ¿¡Cómo lo viste!?",
}
COMENTARISTA = {  # tipo: [(frase, emoción alta)]
    "com_gol": [("¡Golazo! Nació en la presión alta: robaron arriba y atacaron rápido.", True),
                ("¡Qué gol! Encontraron el espacio entre central y lateral, y definieron sin dudar.", True),
                ("¡Golazo! Tuvieron paciencia con la pelota hasta que se abrió la defensa por el medio.", True)],
    "com_atajada": [("Buena respuesta del arquero, pero la defensa dejó rematar demasiado cómodo.", False),
                    ("El arquero salva, aunque el mediocampo perdió la marca en la segunda línea.", False)],
    "com_palo": [("Faltó muy poco: el remate llegó porque el lateral quedó lejos de su marca.", False)],
    "com_corner": [("En el córner hay que cuidar el primer palo y marcar al que entra solo.", False),
                   ("Jugada preparada: atención a los bloqueos dentro del área chica.", False)],
    "com_penal": [("Penal por llegar tarde a la marca: el defensor quedó mal perfilado.", False)],
    "com_roja": [("Con uno menos, el equipo tiene que cerrar líneas y jugar más junto.", False)],
    "com_st2": [("Para este segundo tiempo conviene adelantar la presión y abrir la cancha por las bandas.", False)],
    "com_fin": [("El partido se definió en el mediocampo: quien controló la pelota manejó el ritmo.", False)],
    "com_afuera": [("Buena intención, pero convenía un pase más antes de rematar de lejos.", False)],
}


def narrador(ref, out):
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    semilla = 8000
    for tipo, frases in NARRADOR.items():
        for i, (t, (exa, cfg, temp)) in enumerate(frases):
            semilla += 1; torch.manual_seed(semilla)
            w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=exa, cfg_weight=cfg, temperature=temp)
            ta.save(os.path.join(out, f"{tipo}{i}.wav"), w, m.sr); print("ok", tipo, i, t, flush=True)
    for n, t in POSTGOL.items():
        for k in range(3):
            semilla += 1; torch.manual_seed(semilla)
            w = m.generate(t, language_id="es", audio_prompt_path=ref, exaggeration=1.4, cfg_weight=0.2, temperature=0.85)
            ta.save(os.path.join(out, f"{n}_{k}.wav"), w, m.sr); print("ok", n, k, flush=True)


def comentarista(out):
    sys.path.insert(0, os.path.dirname(AQUI))
    import torch, torchaudio as ta
    import voz_clon as V
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(out, exist_ok=True)
    eq = ("rubberband=pitch=0.95:formant=preserved:pitchq=quality,highpass=f=80,lowpass=f=14500,"
          "equalizer=f=180:t=q:w=0.9:g=1.5,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=2600:t=q:w=0.8:g=2,"
          "equalizer=f=6800:t=q:w=2:g=-1.5,treble=g=1:f=11000,deesser=i=0.25,"
          "acompressor=threshold=-18dB:ratio=2:attack=15:release=150,aecho=0.85:0.6:23|41:0.05|0.03,"
          "loudnorm=I=-16:TP=-1.5:LRA=9")
    for tipo, frases in COMENTARISTA.items():
        for i, (t, alta) in enumerate(frases):
            n = f"{tipo}{i}"; habla = V.seseo(t.strip()); tomas = []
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
            if r.returncode:
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", crudo, "-af", eq.split(",", 1)[1], "-ac", "1",
                                "-ar", "24000", os.path.join(out, n + ".wav")], check=True)
            os.remove(crudo); print("ok", n, f"toma {k+1}", flush=True)


if __name__ == "__main__":
    narrador(sys.argv[2], sys.argv[3]) if sys.argv[1] == "narrador" else comentarista(sys.argv[2])
