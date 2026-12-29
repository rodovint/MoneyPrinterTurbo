"""Música de fondo de "Machala esta semana": marimba, bajo y güira sintetizados (sin derechos).
Uso: python3 scripts/guineo/machala/marimba.py salida.wav   (bucle de 16 compases, ~38 s)"""
import sys, wave
import numpy as np

SR, BPM = 48000, 100
b = 60 / BPM                      # duración de un tiempo
N = int(16 * 4 * b * SR)
buf, rs = np.zeros(N), np.random.default_rng(5)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def pon(s, t, g):
    i = int(t * SR) % N
    idx = (i + np.arange(len(s))) % N   # lo que pasa del final vuelve al inicio: bucle sin corte
    np.add.at(buf, idx, s * g)


def marimba(m, d=0.9):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t)*np.exp(-t/.3) + .3*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/.05)) * np.minimum(1, t/.002)


def bajo(m, d=0.5):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t)) * np.exp(-t/.28) * np.minimum(1, t/.006)


def guira(d=0.07):
    n = int(d * SR); x = np.diff(rs.standard_normal(n + 1))
    return x * np.exp(-np.arange(n) / SR / .025)


ACORDES = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)]      # C  Am  F  G
MELODIA = [[(0, 76), (1, 79), (1.5, 76), (2.5, 72)], [(0, 72), (.5, 74), (1.5, 76), (3, 69)],
           [(0, 77), (1, 76), (1.5, 74), (2.5, 72)], [(0, 74), (1, 71), (2, 74), (3, 79)]]
for c in range(16):
    ac, t0 = ACORDES[c % 4], c * 4 * b
    for k, n in ((0, ac[0] - 24), (1.5, ac[2] - 24), (2, ac[0] - 24), (3, ac[2] - 24)):
        pon(bajo(n), t0 + k * b, .5)
    for k in range(8):                                                   # arpegio en corcheas
        pon(marimba(ac[(0, 2, 1, 2)[k % 4]], .5), t0 + k * b / 2, .16 if k % 2 else .22)
    if c % 8 >= 4:                                                       # la melodía entra la mitad del tiempo
        for k, n in MELODIA[c % 4]:
            pon(marimba(n), t0 + k * b, .3)
    for k in (0, 1, 1.5, 2, 3, 3.5):
        pon(guira(.09 if k % 1 == 0 else .05), t0 + k * b, .045)
x = (buf / np.abs(buf).max() * .7 * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
