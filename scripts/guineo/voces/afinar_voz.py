#!/usr/bin/env python3
"""Afinado de la voz de Mui como comentarista de El Profe (Mui eligió esta versión el 18/12/2026 04:47).
Se aplica a cada frase DESPUÉS de la cadena de voz del relato (rubberband 0.95 + ecualización):
lleva la mediana del tono de cada frase a ~217 Hz (su voz de referencia 228.6 Hz, 5 % más grave), sin tocar formantes,
recorta silencios largos y normaliza a -16 LUFS. Así no hay frases que se van a 158 Hz ni a 256 Hz.
Uso: afinar_voz.py <entrada.wav> <salida.wav> [objetivo_hz]"""
import subprocess, sys
import numpy as np

SR = 24000


def cargar(p, sr=SR):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def tono(x, sr=SR, fr=0.04, hop=0.01):
    n, h, out = int(fr * sr), int(hop * sr), []
    for i in range(0, len(x) - n, h):
        s = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(s ** 2)) < 0.01:
            continue
        c = np.correlate(s, s, "full")[n - 1:]; c /= c[0] + 1e-9
        lo, hi = int(sr / 400), int(sr / 90); k = lo + np.argmax(c[lo:hi])
        if c[k] > 0.45:
            out.append(sr / k)
    return np.array(out)


def afinar(src, dst, objetivo=217.0):
    f = tono(cargar(src)); med = float(np.median(f)) if len(f) else objetivo
    r = min(max(objetivo / med, 0.8), 1.25)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af",
                    f"rubberband=pitch={r:.4f}:formant=preserved:pitchq=quality,"
                    "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.3:"
                    "stop_threshold=-42dB:stop_silence=0.18,loudnorm=I=-16:TP=-1.5:LRA=9",
                    "-ac", "1", "-ar", str(SR), dst], check=True)
    return med, r


if __name__ == "__main__":
    print(afinar(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 217.0))
