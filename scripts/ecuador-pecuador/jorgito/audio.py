"""Personajes virales · Jorgito el Guayaco: cumbia de barrio, ambiente y efectos sintetizados con código (sin derechos) + mezcla con la voz.
Uso: python3 -I audio.py tiempos.json voz.wav salida.wav
tiempos.json: {"total": s, "k": {...}, "frases": [[ini, fin], ...]}  (voz.wav ya montada en la línea de tiempo)"""
import json, sys, wave
import numpy as np

SR = 48000
T = json.load(open(sys.argv[1]))
K, TOT = T["k"], T["total"]
N = int(TOT * SR)
rs = np.random.default_rng(7)

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

def put(buf, sig, t, g=1.0):
    sig = sig.copy(); fl = min(len(sig) // 4, int(0.03 * SR))
    if fl > 1: sig[-fl:] *= np.linspace(1, 0, fl)
    i = int(t * SR)
    if i >= len(buf) or i + len(sig) <= 0: return
    s = sig[max(0, -i):]; i = max(0, i); s = s[:len(buf) - i]
    buf[i:i + len(s)] += s * g

def tone(f, d, harm=((1, 1),), a=0.004, r=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(w * np.sin(2 * np.pi * f * h * t) for h, w in harm) * env(n, a, r)

def marimba(f, d=1.0):  # madera: fundamental + 4.0 y 9.9 parciales que mueren rápido
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.35) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.06)
            + 0.12 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t / 0.02)) * np.minimum(1, t / 0.002)

def noise(d): return rs.standard_normal(int(d * SR))

def lp(x, a):  # pasa-bajos de un polo
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y

def bp_noise(d, f0, f1, q=0.02):  # ruido "filtrado" con barrido (whoosh) usando suma de senos aleatorios
    n = int(d * SR); t = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    out = np.zeros(n)
    for k in range(18):
        ff = f * (1 + rs.uniform(-0.25, 0.25)); ph = np.cumsum(2 * np.pi * ff / SR) + rs.uniform(0, 6.28)
        out += np.sin(ph) * rs.uniform(0.3, 1)
    return out / 18 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5

def nota(m): return 440 * 2 ** ((m - 69) / 12)

# ---------- SFX ----------
def ding():  # campanita de marca
    return tone(nota(88), 1.6, ((1, 1), (2.76, 0.4), (5.4, 0.15)), r=0.6) + tone(nota(95), 1.6, ((1, 0.6), (2.76, 0.2)), r=0.5)
def golpe():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (90 * np.exp(-t * 8) + 40) * t) * np.exp(-t / 0.12) + 0.3 * noise(0.4) * np.exp(-t / 0.03)
def whoosh(d=0.35, up=True): return bp_noise(d, 400 if up else 2400, 2400 if up else 400) * 0.8
def paso():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (lp(noise(0.12), 0.08) * 3 + np.sin(2 * np.pi * 70 * t) * 0.6) * np.exp(-t / 0.035)
def puf_s():
    n = int(0.7 * SR); t = np.arange(n) / SR
    return lp(noise(0.7), 0.12) * 2.2 * np.minimum(1, t / 0.01) * np.exp(-t / 0.18)
def boing():
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return np.sin(np.cumsum(2 * np.pi * f / SR)) * np.exp(-t / 0.25) * 0.8
def risita(n=4, base=880):  # "ji ji ji" de caricatura: golpes vocales cortos con dos formantes
    out = np.zeros(int((n * 0.13 + 0.2) * SR))
    for k in range(n):
        d = 0.1; m = int(d * SR); t = np.arange(m) / SR
        f = base * (1.0 + 0.08 * k) * (1 + 0.15 * np.exp(-t * 30))
        ph = np.cumsum(2 * np.pi * f / SR)
        s = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3.1 * ph)) * np.sin(np.pi * t / d) ** 2
        s *= 1 + 0.4 * np.sin(2 * np.pi * 28 * t)
        put(out, s * 0.5, k * 0.13)
    return out
def chispas(d=0.8):
    out = np.zeros(int((d + 0.6) * SR))
    for k in range(7): put(out, tone(nota(84 + [0, 4, 7, 11, 12, 16, 19][k]), 0.5, ((1, 1), (3, .2)), r=0.15) * 0.35, k * d / 7)
    return out
def rodar(d):
    n = int(d * SR); t = np.arange(n) / SR
    clicks = (np.sin(2 * np.pi * 14 * t * (1 + t)) > 0.95).astype(float)
    return lp(lp(noise(d), 0.15), 0.3) * 0.9 * (0.5 + 0.5 * np.convolve(clicks, np.hanning(200), 'same') / 100) * np.linspace(1, 0.2, n)
def plip(): return tone(1400, 0.15, ((1, 1),), r=0.04) * np.exp(-np.arange(int(0.15 * SR)) / SR * 10) + tone(900, 0.15, ((1, .5),), r=0.03)
def tic(): return tone(nota(81), 0.3, ((1, 1), (2, .3)), r=0.08)
def crujido(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(np.cumsum(2 * np.pi * (120 + 60 * np.sin(2 * np.pi * 3 * t)) / SR)) * (rs.random(n) < 0.02) * 0.0 + lp(noise(d), 0.05) * 1.5 * (np.sin(2 * np.pi * 22 * t) > 0.3) * np.exp(-t / 0.3)

def click():  # obturador de celular
    n = int(0.09 * SR); t = np.arange(n) / SR
    return noise(0.09) * (np.exp(-t / 0.006) + 0.6 * np.exp(-np.maximum(0, t - 0.045) / 0.008) * (t > 0.045))
def cling():  # moneda
    return tone(nota(96), 0.9, ((1, 1), (2.4, .5), (3.9, .3)), r=0.25) + tone(nota(100), 0.9, ((1, .6), (2.7, .3)), r=0.2) * 0.7
def ping(m=88):  # notificación
    return tone(nota(m), 0.5, ((1, 1), (2, .25)), r=0.12) + np.pad(tone(nota(m + 7), 0.5, ((1, 1),), r=0.15), (int(0.08 * SR), 0))[:int(0.5 * SR)]
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return np.sin(np.cumsum(2 * np.pi * (300 + 900 * np.exp(-t * 40)) / SR)) * np.exp(-t / 0.03)
def clap():  # claqueta
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (lp(noise(0.25), 0.6) * 1.6 + np.sin(2 * np.pi * 180 * t) * 0.6) * np.exp(-t / 0.025)
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 200 * (8 ** (t / d))
    return (np.sin(np.cumsum(2 * np.pi * f / SR)) * 0.5 + bp_noise(d, 300, 3000) * 0.8) * (t / d) ** 2
def aplausos(d, dens=60):
    out = np.zeros(int((d + 0.3) * SR))
    for k in range(int(d * dens)):
        put(out, click() * rs.uniform(0.3, 1), rs.uniform(0, d), 1)
    n = len(out); t = np.arange(n) / SR
    return out * np.minimum(1, t / 0.4) * np.minimum(1, np.maximum(0, d + 0.3 - t) / 0.6)
def crash():
    n = int(1.6 * SR); t = np.arange(n) / SR
    x = noise(1.6); x = x - lp(x, 0.3)
    return x * np.exp(-t / 0.5) * 0.7

fx = np.zeros(N)
for k in ["b1", "b2", "c1", "d1", "e1", "e2", "g1", "g2", "h1", "end"]:
    put(fx, whoosh(0.32), K[k] - 0.2, 0.4)
# pasos: gancho y barrido del barrio
t = 0.1
while t < K["b2"] - 0.1:
    put(fx, paso(), t, 0.45); t += 0.42 if t < K["b1"] else 0.4
# B2: fotos (obturador con cada flash) y la moneda que cae en la mano
d = K["c1"] - K["b2"]; t = K["b2"]
while t < K["c1"] - 0.1:
    put(fx, click(), t, 0.5); put(fx, click(), t + 0.35, 0.4); t += 0.7
put(fx, whoosh(0.4), K["b2"] + d * 0.35, 0.3); put(fx, cling(), K["b2"] + d * 0.35 + 0.5, 0.55); put(fx, chispas(0.5), K["b2"] + d * 0.35 + 0.55, 0.35)
# C: el youtuber entra y aparece la pregunta
put(fx, paso(), K["c1"] + 0.15, 0.4); put(fx, paso(), K["c1"] + 0.55, 0.4); put(fx, boing(), K["c1"] + 0.9, 0.45)
# D: tensión, el micrófono se acerca
put(fx, riser(K["pal"] - K["d1"] - 0.15), K["d1"], 0.35)
# ¡CHÚPALO!
put(fx, golpe(), K["pal"], 1.0); put(fx, crash(), K["pal"], 0.6); put(fx, whoosh(0.5, False), K["pal"] + 0.05, 0.4)
# E1: el clip vuela de celular en celular
d = K["e2"] - K["e1"]
for k in range(int(d / 0.28)): put(fx, pop() if k % 2 else ping(84 + (k * 5) % 12), K["e1"] + 0.1 + k * 0.28, 0.25)
put(fx, golpe(), K["e1"] + 0.42, 0.5)  # sticker VIRAL
# E2: saludos de James y Marcelo
d = K["f1"] - K["e2"]
put(fx, ping(91), K["e2"] + 0.12, 0.6); put(fx, ping(88), K["e2"] + d * 0.4 + 0.02, 0.6)
# F: nace Jorgito el Guayaco
put(fx, golpe(), K["f1"], 1.0); put(fx, crash(), K["f1"], 0.5); put(fx, chispas(0.8), K["f1"] + 0.3, 0.5); put(fx, ding(), K["f1"] + 0.5, 0.4)
put(fx, aplausos(K["g1"] - K["f1"] - 0.3), K["f1"] + 0.3, 0.25)
# G1: claqueta / G2: público del reality
put(fx, clap(), K["g1"] + 0.5, 0.9)
put(fx, aplausos(K["h1"] - K["g2"] - 0.2, 80), K["g2"] + 0.2, 0.35)
# H y placa final
put(fx, chispas(0.6), K["h1"] + 0.6, 0.35)
put(fx, golpe(), K["end"] + 0.4, 0.6); put(fx, chispas(1.0), K["end"] + 0.5, 0.5); put(fx, ding(), K["end"] + 0.6, 0.4)

# ---------- música: cumbia sintetizada (güira, bajo, órgano y lead), alegre de barrio ----------
mus = np.zeros(N)
bpm = 100; neg = 60 / bpm
def organo(f, d=0.18):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(w * np.sin(2 * np.pi * f * h * t) for h, w in ((1, 1), (2, .5), (3, .3), (4, .15))) * np.minimum(1, t / 0.004) * np.exp(-t / 0.12)
def lead(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.2)
    ph = np.cumsum(2 * np.pi * f * vib / SR)
    return (np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.65 + 0.3 * np.sin(2 * ph)) * env(n, 0.01, d * 0.9)
def guira(d):
    n = int(d * SR); t = np.arange(n) / SR
    x = noise(d); x = x - lp(x, 0.5)
    return x * np.minimum(1, t / 0.01) * np.exp(-t / (d * 0.5))
def bombo():
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.sin(np.cumsum(2 * np.pi * (55 + 90 * np.exp(-t * 30)) / SR)) * np.exp(-t / 0.12)
acordes = [[67, 71, 74], [67, 71, 74], [62, 66, 69], [62, 66, 69], [60, 64, 67], [62, 66, 69], [67, 71, 74], [62, 66, 69]]  # Sol mayor
raices = [43, 43, 38, 38, 36, 38, 43, 38]
melo = [(0, 79, 1), (1, 81, .5), (1.5, 83, .5), (2, 81, 1), (3, 79, 1), (4, 78, 1.5), (5.5, 76, .5), (6, 78, 1), (7, 81, 1),
        (8, 79, .5), (8.5, 78, .5), (9, 76, 1), (10, 74, 1), (11, 76, 1), (12, 78, 1), (13, 81, 1), (14, 79, 2)]
# silencio de cine: desde que el micrófono se acerca hasta el ¡CHÚPALO!; vuelve con todo en E1
corte_a, corte_b = K["d1"] + 0.3, K["e1"] - 0.05
c = 0  # compás
while c * 4 * neg < K["end"] + 2.6:
    t0 = c * 4 * neg; ac = acordes[c % 8]; r = raices[c % 8]
    for b in range(4):
        tb = t0 + b * neg
        if corte_a <= tb < corte_b: continue
        put(mus, guira(neg * 0.45), tb, 0.35); put(mus, guira(neg * 0.2), tb + neg * 0.5, 0.22); put(mus, guira(neg * 0.2), tb + neg * 0.75, 0.22)
        if b in (0, 2): put(mus, bombo(), tb, 0.55)
        put(mus, tone(nota(r + (7 if b in (1, 3) else 0)), neg * 0.9, ((1, 1), (2, .3)), a=0.005, r=0.25), tb, 0.55)
        for m in ac: put(mus, organo(nota(m)), tb + neg * 0.5, 0.13)
    if t0 >= K["e1"] - 0.01 or t0 + 4 * neg <= corte_a:
        for (pt, m, du) in melo:
            if int(pt) // 4 == c % 4 and not (corte_a <= t0 + (pt % 4) * neg < corte_b):
                put(mus, lead(nota(m), du * neg), t0 + (pt % 4) * neg, 0.14 if t0 < K["e1"] else 0.17)
    c += 1
# en D: solo un bajo grave que late (suspenso)
t = corte_a
while t < K["pal"] - 0.2:
    put(mus, tone(nota(31), 0.5, ((1, 1), (2, .2)), a=0.01, r=0.2), t, 0.5); t += neg
amb = np.zeros(N)
# barrio: murmullo lejano y algún pito de carro en la calle (A–C)
tt = np.arange(N) / SR
murm = lp(lp(noise(TOT), 0.02), 0.05) * 6
amb += murm * np.clip(1 - np.maximum(0, tt - K["d1"]) * 2, 0, 1) * 0.15
for t0 in [1.2, K["b1"] + 1.4]:
    put(amb, tone(nota(64), 0.35, ((1, 1), (2, .5), (3, .3)), a=0.01, r=0.4) + tone(nota(68), 0.35, ((1, 1), (2, .5)), a=0.01, r=0.4), t0, 0.06)

# ---------- voz ----------
def leer(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a
voz = leer(sys.argv[2])[:N]; voz = np.pad(voz, (0, N - len(voz)))
# la música baja cuando habla (ducking suave)
act = np.convolve(np.abs(voz) > 0.02, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.6 * np.clip(act * 3, 0, 1)
mix = voz * 1.0 + mus * 0.32 * duck + fx * 0.55 + amb * duck
# cola: la música sigue en la placa final
mix /= max(1.0, np.abs(mix).max() / 0.95)
fade = np.ones(N); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade
with wave.open(sys.argv[3], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("audio listo", sys.argv[3], round(TOT, 2), "s")
