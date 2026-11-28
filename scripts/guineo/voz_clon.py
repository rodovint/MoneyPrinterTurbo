"""Genera con Chatterbox Multilingual (MIT, CPU) la voz clonada de Mui para las escenas con "voz": "mui".

Uso: python voz_clon.py lotes/actual.json
Deja cada frase en lotes/audio/clon/<clave>.wav (la clave sale del texto y de la referencia),
asi que una frase ya generada no se vuelve a generar. generar.py las lee de ahi.
Referencia: scripts/guineo/voz/mui-ref.wav (28/11: 16,6 s de la narracion de Rattin, la grabacion mas limpia y natural;
la anterior, 13 s del audio de Ronaldinho elegida el 15/11, queda en voz/mui-ref-ronaldinho.wav).
"""
import hashlib, json, os, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(AQUI, "voz", "mui-ref.wav")


def clave(texto, ref=REF):
    h = hashlib.sha1()
    h.update(texto.strip().encode("utf-8"))
    h.update(open(ref, "rb").read() if os.path.exists(ref) else b"")
    return h.hexdigest()[:16]


def ruta(lote, texto):
    return os.path.join(os.path.dirname(os.path.abspath(lote)), "audio", "clon", clave(texto) + ".wav")


def recortar_cola(wav, sr, texto):
    """Quita el "eeehh" que Chatterbox a veces agrega al final: corta donde termina la voz
    (ultimo tramo a menos de 10 dB del nivel tipico) y nunca deja mas de ~0.095 s por letra."""
    import numpy as np
    import torch
    a = wav.squeeze().cpu().numpy().astype(np.float32)
    v = max(1, int(0.02 * sr))
    rms = np.array([np.sqrt(np.mean(a[i:i + v] ** 2)) + 1e-9 for i in range(0, len(a), v)])
    db = 20 * np.log10(rms)
    # 28/11 (Mui: "se corta de forma antinatural"): el umbral de -10 dB comia las silabas finales
    # suaves y las "s"; ahora se corta solo donde la voz baja 24 dB, con 0,25 s de aire y fundido largo.
    voz = np.where(db > np.percentile(db, 90) - 24)[0]
    fin = (voz[-1] + 1) * v if len(voz) else len(a)
    fin = min(fin + int(0.25 * sr), int((0.13 * len(texto) + 1.5) * sr), len(a))
    a = a[:fin].copy()
    f = min(len(a), int(0.15 * sr))
    a[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    # Mui pidio su voz mas fuerte (16/11): nivel parejo a -16 dBFS RMS (Andrea queda mas baja).
    rms_voz = np.sqrt(np.mean(a[a != 0] ** 2)) if np.any(a) else 0
    if rms_voz > 0:
        a = np.clip(a * (0.16 / rms_voz), -0.99, 0.99)
    print(f"cola recortada: {len(wav.squeeze()) / sr:.2f} s -> {len(a) / sr:.2f} s", flush=True)
    return torch.from_numpy(a).unsqueeze(0)


def puntaje(wav, sr, texto):
    """Menor es mejor: duracion fuera de lo normal, picos (gritos/ruidos) y tono que sube al final
    en frases que no son pregunta."""
    import numpy as np
    a = wav.squeeze().cpu().numpy().astype(np.float32)
    dur = len(a) / sr
    esperado = 0.07 * len(texto) + 0.4  # 28/11: ritmo mas pausado (cfg_weight 0.35)
    p_dur = abs(dur - esperado) / esperado
    v = int(0.02 * sr)
    rms = np.array([np.sqrt(np.mean(a[i:i + v] ** 2)) for i in range(0, len(a) - v, v)]) + 1e-9
    voz = rms[rms > np.percentile(rms, 30)]
    p_pico = max(0.0, 20 * np.log10(rms.max() / np.median(voz)) - 9) / 3 if len(voz) else 0
    f0 = []
    n = int(0.04 * sr)
    lo, hi = int(sr / 320), int(sr / 70)
    for i in range(0, len(a) - n, n // 2):
        x = a[i:i + n] - a[i:i + n].mean()
        if np.sqrt(np.mean(x ** 2)) < np.median(voz) * 0.5:
            continue
        c = np.correlate(x, x, "full")[n - 1:]
        if c[0] <= 0:
            continue
        j = lo + int(np.argmax(c[lo:hi]))
        if c[j] / c[0] > 0.45:
            f0.append(sr / j)
    p_tono = 0.0
    sube = 1.0
    if len(f0) >= 8:
        sube = float(np.median(f0[-3:]) / np.median(f0))
        if not texto.strip().endswith("?"):
            # Mui (17/11): toda frase que cierra (no pregunta) debe terminar con el tono HACIA ABAJO.
            # Se castiga cualquier final que no baje (antes solo se castigaba si subia mas de 8 %).
            p_tono = max(0.0, sube - 0.96) * 12
    # 28/11: castiga la toma que termina con la voz todavia fuerte (palabra cortada).
    p_corte = 0.0
    if len(voz) and len(rms) > 20:
        cola = rms[-int(0.35 / 0.02):-int(0.15 / 0.02)]
        if len(cola) and np.mean(cola) > np.median(voz) * 0.7:
            p_corte = 1.0
    return (p_dur + p_pico + p_tono + p_corte,
            f"dur {dur:.2f}/{esperado:.2f} s, pico {p_pico:.2f}, final x{sube:.2f}, corte {p_corte:.0f}")


def main(lote):
    reels = json.load(open(lote, encoding="utf-8"))
    pendientes = []
    for r in reels:
        for e in r["escenas"]:
            if str(e.get("voz", "")).lower() == "mui":
                t = e.get("dicho", e["texto"])
                if not os.path.exists(ruta(lote, t)):
                    pendientes.append(t)
    pendientes = list(dict.fromkeys(pendientes))
    print(f"Frases con voz de Mui por generar: {len(pendientes)}", flush=True)
    if not pendientes:
        return
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    t0 = time.time()
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    print(f"Modelo cargado en {time.time() - t0:.0f} s", flush=True)
    import torch
    for t in pendientes:
        t1 = time.time()
        # Mui (16/11): sin tono arriba al cerrar las afirmaciones y sin ruidos raros.
        # Las exclamaciones se leen como afirmacion; se hacen 3 tomas y queda la mejor.
        habla = t.replace("¡", "").replace("!", ".").replace("..", ".").strip()
        # 17/11: hasta 6 tomas; se para antes si una ya cierra con el tono hacia abajo y sin fallas.
        pregunta = habla.endswith("?")
        tomas = []
        for k in range(6):
            torch.manual_seed(1000 + k)
            w = recortar_cola(m.generate(habla, language_id="es", audio_prompt_path=REF,
                                         # 28/11: mas natural (Mui): cfg 0.35 = ritmo pausado, exag 0.5 = algo mas de emocion
                                         exaggeration=0.5, cfg_weight=0.35, temperature=0.7), m.sr, habla)
            p, info = puntaje(w, m.sr, habla)
            print(f"  toma {k + 1}: {info} -> {p:.2f}", flush=True)
            tomas.append((p, k, w))
            if k >= 2 and (pregunta or min(t[0] for t in tomas) < 0.6):
                break
        p, k, wav = min(tomas, key=lambda x: x[0])
        dest = ruta(lote, t)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        ta.save(dest, wav, m.sr)
        print(f"ok ({time.time() - t1:.0f} s, toma {k + 1}): {t}", flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
