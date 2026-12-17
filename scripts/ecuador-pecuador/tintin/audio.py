"""Ecuador Pecuador · El Tin Tin: música de marimba, ambiente y efectos sintetizados con código (sin derechos) + mezcla con la voz.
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

fx = np.zeros(N)
put(fx, golpe(), K["sello"] + 0.27, 0.9); put(fx, ding(), K["sello"] + 0.3, 0.55)
for k in ["a2", "b1", "b2", "b3", "c1", "c2", "c3", "d1", "d2", "d3", "e1"]:
    put(fx, whoosh(0.3), K[k] - 0.18, 0.35)
# pasos del caminante (B1, B2) y al final (E1)
for t0, t1, step in [(K["b1"], K["b3"], 60 / 7.5 * 0.5 * 2 * np.pi / (2 * np.pi)), (K["e1"], K["end"], 0.52)]:
    t = t0 + 0.05
    while t < t1:
        put(fx, paso(), t, 0.55 if t0 == K["b1"] else 0.3); t += 0.42 if t0 == K["b1"] else 0.52
put(fx, rodar(max(0.6, (K["b3"] - K["b2"]) * 0.8)), K["b2"] + 0.05, 0.5)
put(fx, boing(), K["b3"] + 0.02, 0.5)
put(fx, puf_s(), K["c1"] + 0.12, 0.8); put(fx, chispas(), K["c1"] + 0.2, 0.6)
put(fx, risita(4, 900), K["c1"] + 1.0, 0.5)
put(fx, whoosh(0.4, False), K["c2"] + (K["c3"] - K["c2"]) * 0.45, 0.6); put(fx, crujido(0.4), K["c2"] + (K["c3"] - K["c2"]) * 0.5, 0.4)
put(fx, risita(3, 1000), K["c2"] + (K["c3"] - K["c2"]) * 0.7, 0.45)
put(fx, risita(5, 820), K["c3"] + 0.5, 0.45)
# mareo: barrido que sube y baja
d = K["d1"] - K["c3"]; n = int(d * SR); tt = np.arange(n) / SR
put(fx, np.sin(np.cumsum(2 * np.pi * (500 + 250 * np.sin(2 * np.pi * 1 * tt)) / SR)) * 0.12 * np.sin(np.pi * tt / d), K["c3"])
# vueltas: tic en cada cambio + gotas
dd = K["d2"] - K["d1"]
for v in range(3):
    put(fx, tic(), K["d1"] + max(0, (v - 0.25) / 3) * dd + (0.05 if v == 0 else 0), 0.5)
for k in range(int(dd / 0.6)): put(fx, plip(), K["d1"] + 0.3 + k * 0.6, 0.25)
put(fx, risita(4, 950), K["d1"] + dd * 0.5, 0.4)
put(fx, whoosh(0.6), K["d2"] + 0.15, 0.6); put(fx, puf_s(), K["d2"] + 0.3, 0.6); put(fx, chispas(0.6), K["d2"] + 0.35, 0.5)
gone = K["d3"] + (K["e1"] - K["d3"]) * 0.45
put(fx, puf_s(), gone - 0.05, 0.7); put(fx, risita(3, 1150), gone - 0.35, 0.35); put(fx, chispas(0.5), gone, 0.45)
put(fx, golpe(), K["selloFin"] + 0.27, 0.8); put(fx, ding(), K["selloFin"] + 0.3, 0.55)
put(fx, golpe(), K["end"] + 0.27, 0.5); put(fx, chispas(1.0), K["end"] + 0.4, 0.5); put(fx, ding(), K["end"] + 0.6, 0.4)

# ---------- música: marimba juguetona (cálido) y versión encantada (morada) ----------
mus = np.zeros(N)
beat = 60 / 112 / 2  # corcheas a 112 bpm
tema = [72, None, 76, 79, 81, None, 79, 76, 74, None, 77, 81, 79, None, 76, 72]  # Do mayor, aire de juego
bajo = [48, 55, 52, 55, 50, 57, 53, 57]
encanto = [72, 74, 76, 78, 80, 82, 80, 78]  # escala de tonos enteros: misterio de cuento
t, i = 0.0, 0
enc_a, enc_b = K["c1"], K["d3"] + 0.6
while t < K["end"] + 0.1:
    m = (enc_a <= t < enc_b)
    if not m:
        nt = tema[i % 16]
        if nt: put(mus, marimba(nota(nt)), t, 0.45)
        if i % 2 == 0: put(mus, marimba(nota(bajo[(i // 2) % 8]), 0.9), t, 0.5)
        if i % 4 == 2: put(mus, lp(noise(0.05), 0.5) * np.exp(-np.arange(int(.05 * SR)) / SR * 60), t, 0.25)  # maraca
    else:
        put(mus, marimba(nota(encanto[i % 8] + (12 if i % 16 >= 8 else 0)), 0.9), t, 0.32)
        if i % 4 == 0: put(mus, tone(nota(42), 1.2, ((1, 1), (1.5, .5), (2.01, .3)), a=0.2, r=0.8), t, 0.18)
    t += beat; i += 1
# pad misterioso
d = enc_b - enc_a; n = int(d * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * nota(m) * tt * (1 + 0.003 * np.sin(2 * np.pi * 0.3 * tt + m))) for m in [54, 58, 62, 66]) / 4
put(mus, pad * np.minimum(1, tt / 0.8) * np.minimum(1, (d - tt) / 0.8) * 0.22, enc_a)
# ambiente: grillos y pájaros del atardecer
amb = np.zeros(N); tt = np.arange(N) / SR
for f, rate in [(4300, 18), (4700, 23)]:
    amb += np.sin(2 * np.pi * f * tt) * np.clip(np.sin(2 * np.pi * rate * tt), 0, 1) ** 4 * np.clip(np.sin(2 * np.pi * 0.7 * tt + f) + 0.2, 0, 1) * 0.02
for k in range(8):
    t0 = rs.uniform(0, TOT - 1); m = int(0.25 * SR); x = np.arange(m) / SR
    put(amb, np.sin(np.cumsum(2 * np.pi * (2600 + 900 * np.sin(2 * np.pi * 7 * x)) / SR)) * np.sin(np.pi * x / 0.25) * 0.05, t0)

# ---------- voz ----------
def leer(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a
voz = leer(sys.argv[2])[:N]; voz = np.pad(voz, (0, N - len(voz)))
# la música baja cuando habla (ducking suave)
act = np.convolve(np.abs(voz) > 0.02, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.6 * np.clip(act * 3, 0, 1)
mix = voz * 1.0 + mus * 0.30 * duck + fx * 0.55 + amb * duck
# cola: la música sigue en la placa final
mix /= max(1.0, np.abs(mix).max() / 0.95)
fade = np.ones(N); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade
with wave.open(sys.argv[3], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("audio listo", sys.argv[3], round(TOT, 2), "s")
