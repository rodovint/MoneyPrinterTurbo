"""Genera con Chatterbox Multilingual (MIT, CPU) la voz clonada de Mui para las escenas con "voz": "mui".

Uso: python voz_clon.py lotes/actual.json
Deja cada frase en lotes/audio/clon/<clave>.wav (la clave sale del texto y de la referencia),
asi que una frase ya generada no se vuelve a generar. generar.py las lee de ahi.
Referencia: scripts/guineo/voz/mui-ref.wav (28/11 (2): 15,8 s de su audio bsc-quito, el mas vivo: tono mas alto, mas variacion
y 7 silabas/s, sin pausas largas). Anteriores: voz/mui-ref-rattin.wav (sonaba adormilada) y voz/mui-ref-ronaldinho.wav.
"""
import hashlib, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(AQUI, "voz", "mui-ref.wav")
VERSION = "ec-v6"  # 22/12 (Mui: "sigue muy robótica"): tono más grave por remuestreo (sin vocoder de fase), prosodia más libre y postproceso suave · 07/12: 5 % más grave · 09/12: referencia nueva (audio 86, acento de la costa sur) + claridad y volumen
_VIEJA = "ec-v3"  # 01/12: menos "tonada argentina"; 04/12: ll/y sin "sh" (ver seseo())


def clave(texto, ref=REF):
    h = hashlib.sha1()
    h.update(texto.strip().encode("utf-8"))
    h.update(open(ref, "rb").read() if os.path.exists(ref) else b"")
    h.update(VERSION.encode())  # cambia la clave cuando cambia la forma de generar (no reusa audios viejos)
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


def seseo(t):
    """28/11 (Mui: "no tanto acento espanol"): Chatterbox lee c/z como en Espana (zeta). En Ecuador se sesea,
    asi que se le pasa el texto con s: "cero" -> "sero", "Zubeldia" -> "Subeldia". Solo cambia lo que oye el modelo."""
    import re
    t = re.sub(r"[cC](?=[eiéíEIÉÍ])", lambda m: "s" if m.group(0) == "c" else "S", t)
    t = t.replace("z", "s").replace("Z", "S")
    # 04/12 (Mui: "el seseo me hace parecer argentina"): era la "sh" rioplatense de ll/y ("sho", "cashe").
    # En Ecuador ll/y antes de vocal suenan como una i suave: "llegó" -> "iegó", "yo" -> "io", "Yamal" -> "Iamal".
    v = "aeiouáéíóúAEIOUÁÉÍÓÚ"
    t = re.sub(r"[Ll][Ll](?=[%s])" % v, lambda m: "I" if m.group(0)[0] == "L" else "i", t)
    t = re.sub(r"[yY](?=[%s])" % v, lambda m: "I" if m.group(0) == "Y" else "i", t)
    return t


def puntaje(wav, sr, texto):
    """Menor es mejor: duracion fuera de lo normal, picos (gritos/ruidos) y tono que sube al final
    en frases que no son pregunta."""
    import numpy as np
    a = wav.squeeze().cpu().numpy().astype(np.float32)
    dur = len(a) / sr
    esperado = 0.06 * len(texto) + 0.3  # 28/11 (2): Mui la quiere con viveza, ritmo de noticiero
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
    # 28/11 (2): castiga la toma plana/adormilada (poca variacion de tono).
    p_plano = 0.0
    if len(f0) >= 8:
        st = 12 * np.log2(np.array(f0) / np.median(f0))
        p_plano = max(0.0, 3.0 - float(np.std(st))) * 0.5
    # 28/11: castiga la toma que termina con la voz todavia fuerte (palabra cortada).
    p_corte = 0.0
    if len(voz) and len(rms) > 20:
        cola = rms[-int(0.35 / 0.02):-int(0.15 / 0.02)]
        if len(cola) and np.mean(cola) > np.median(voz) * 0.7:
            p_corte = 1.0
    return (p_dur + p_pico + p_tono + p_corte + p_plano,
            f"dur {dur:.2f}/{esperado:.2f} s, pico {p_pico:.2f}, final x{sube:.2f}, corte {p_corte:.0f}, plano {p_plano:.2f}")


_WH = None


def _norm(t):
    import re, unicodedata
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"c(?=[ei])", "s", t).replace("z", "s").replace("y", "i").replace("ll", "i").replace("h", "")
    return re.findall(r"[a-zñ0-9]+", t)


def revisar_toma(wav, sr, texto):
    """Mui 05/12 ("errores de la voz clonada y ruidos extraños"): cada toma se transcribe con faster-whisper y se compara
    con lo que debía decir. Castiga palabras perdidas o cambiadas ("Faltaba" -> "Cualta"), nombres destrozados
    y los bucles del modelo ("Asamoa, asamoa, asamoa"). Devuelve (castigo, parecido 0-1, transcripción)."""
    global _WH
    try:
        import difflib, numpy as np
        from faster_whisper import WhisperModel
        if _WH is None:
            _WH = WhisperModel("small", device="cpu", compute_type="int8")
        a = wav.squeeze().cpu().numpy().astype(np.float32)
        if sr != 16000:
            import torch, torchaudio
            a = torchaudio.functional.resample(torch.from_numpy(a), sr, 16000).numpy()
        segs, _ = _WH.transcribe(a, language="es", beam_size=1, vad_filter=False)
        oido = " ".join(s.text for s in segs).strip()
        A, B = _norm(texto), _norm(oido)
        sim = difflib.SequenceMatcher(None, A, B).ratio() if A else 1.0
        rep = max([B.count(w) for w in set(B) if len(w) > 3] or [0])  # misma palabra larga 3+ veces = bucle
        # 07/12: una palabra mal dicha ("Enel" por "Enner") pesa más que el tono
        # 22/12: con 0,95 pasaba una toma sin "se" ("Galíndez enteró de..."): ahora castiga toda palabra perdida
        castigo = 12 * (1 - sim) + (3.0 if sim < 0.99 else 0) +  (2.0 if rep >= 3 else 0) + (1.0 if A and B and A[0] != B[0] else 0)
        return castigo, sim, oido
    except Exception as e:  # sin whisper se sigue con el puntaje acústico
        print(f"  (sin revisión por transcripción: {type(e).__name__})", flush=True)
        return 0.0, 1.0, ""


def palabras_cambiadas(texto, oido):
    """31/12 (Mui eligió "Las 6"): qué palabras del guion no se oyen en la toma ("Emelec" -> "Emelette", "refuerzo" ->
    "esfuerzo"). Una palabra cuenta como bien dicha si en lo oído hay otra casi igual (Luca/Lucas pasa: es Whisper; refuerzo/esfuerzo no).
    Solo cuenta palabras de 4 letras o más, para no frenar por un "de" o un "el"."""
    import difflib
    if not oido:
        return []
    orig = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9]+", texto)
    B = _norm(oido)
    dificiles = {(_norm(x.get("palabra", "")) or [""])[0] for x in palabras_dificiles()}
    malas = []
    for k, w in enumerate(orig):
        n = _norm(w)
        if not n or len(n[0]) < 4:
            continue
        w0 = n[0]
        # nombres propios y palabras que ya fallaron: deben oírse casi exactas ("el Melec" no es "Emelec")
        estricta = (w[:1].isupper() and k > 0) or w0 in dificiles
        lim = 0.95 if estricta else 0.9
        # Luca/Lucas: solo se perdona una "s" (o "es") de más o de menos al final, no letras cortadas ("Emelé")
        plural = lambda x: x in (w0 + "s", w0 + "es") or w0 in (x + "s", x + "es")
        if not any(difflib.SequenceMatcher(None, w0, x).ratio() >= lim or plural(x) for x in B):
            malas.append(w)
    return malas


def palabras_dificiles():
    """Lista de palabras que el clon ya dijo mal (scripts/guineo/palabras_clon.json)."""
    try:
        return json.load(open(os.path.join(AQUI, "palabras_clon.json"), encoding="utf-8"))
    except Exception:
        return []


ULTIMA = {}


def fijar_voz(m, lora_sd=None, ref=REF):
    """Deja lista la voz de Mui una sola vez. Con el LoRA entrenado (17/12) se suma al T3 y la huella de voz
    pasa a ser la media de todas sus grabaciones (igual que en el entrenamiento)."""
    import torch
    m.prepare_conditionals(ref, exaggeration=0.5)
    if lora_sd:
        sys.path.insert(0, os.path.join(AQUI, "voz_entreno"))
        import lora
        lora.aplicar(m.t3.tfmr, lora_sd)
        if "_voz_media" in lora_sd:
            m.conds.t3.speaker_emb = lora_sd["_voz_media"].float()[None].to(m.device)
    m.voz_fija = True


def una_frase(m, t, dest, tomas_max=6, ref=REF):
    """Genera la frase t con la voz de Mui (la mejor de hasta tomas_max tomas) y la deja pulida en dest.
    Devuelve el número de la toma elegida (desde 0)."""
    import torch
    import torchaudio as ta
    # Mui (16/11): sin tono arriba al cerrar las afirmaciones y sin ruidos raros.
    # Las exclamaciones se leen como afirmacion; se hacen 3 tomas y queda la mejor.
    habla = t.replace("¡", "").replace("!", ".").replace("..", ".").strip()
    habla = seseo(habla)
    # 17/11: hasta 6 tomas; se para antes si una ya cierra con el tono hacia abajo y sin fallas.
    pregunta = habla.endswith("?")
    tomas = []
    for k in range(tomas_max):
        torch.manual_seed(1000 + k)
        w = recortar_cola(m.generate(habla, language_id="es", audio_prompt_path=None if getattr(m, "voz_fija", False) else ref,
                                     # 28/11 (2), Mui: "parece adormitado, mas viveza, mejor diccion, no tanto acento espanol":
                                     # exag 0.7 = energia; cfg 0.6 = se pega mas a su voz y acento ecuatoriano y articula mejor
                                     # 01/12 (Mui: "por momentos parece tonada argentina"): la exageracion 0.7 le daba un vaiven
                                     # cantado; 0.5 la deja mas plana y ecuatoriana, cfg 0.75 se pega mas a SU acento
                                     # y temperatura 0.6 evita los quiebres de entonacion raros.
                                     # 22/12 (Mui: "muy robótica"): un poco mas de variacion natural (temp 0.75, cfg 0.6, exag 0.55)
                                     exaggeration=0.55, cfg_weight=0.6, temperature=0.75), m.sr, habla)
        p, info = puntaje(w, m.sr, habla)
        c_, sim, oido = revisar_toma(w, m.sr, t)
        p += c_
        print(f"  toma {k + 1}: {info}, parecido {sim:.2f} [{oido}] -> {p:.2f}", flush=True)
        tomas.append((p, k, w, oido))
        if k >= 2 and min(x[0] for x in tomas) < (1.2 if pregunta else 0.6):
            break
    p, k, wav, oido = min(tomas, key=lambda x: x[0])
    # 31/12: si ni la mejor toma dice bien todas las palabras, queda anotado para que main() no la use
    ULTIMA.clear(); ULTIMA.update(texto=t, oido=oido, malas=palabras_cambiadas(t, oido), toma=k)
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    try:  # 07/12 (Mui): voz clonada 5 % mas grave en todos los reels (-0,89 semitonos, misma duracion)
        # 22/12: el pitch_shift de torchaudio (vocoder de fase) dejaba la voz metalica/robotica. Ahora se baja el tono
        # remuestreando (como bajar las revoluciones de una cinta): 5 % mas grave y natural, dura 5 % mas.
        f = 2 ** (0.89 / 12)
        wav = ta.functional.resample(wav, m.sr, int(round(m.sr * f)))
    except Exception as e:
        print("pitch_shift fallo, voz sin cambio:", e, flush=True)
    ta.save(dest, wav, m.sr)
    # 09/12 (Mui): mas claridad y volumen: sin retumbe, presencia en 3 kHz, sin silbidos, nivel parejo
    try:
        import subprocess, shutil
        tmp = dest + ".tmp.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", dest, "-af",
                        "highpass=f=70,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=2800:t=q:w=1.4:g=1.5,"
                        "deesser=i=0.25,acompressor=threshold=-22dB:ratio=2:attack=15:release=200,"
                        "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", str(m.sr), tmp], check=True)
        shutil.move(tmp, dest)
    except Exception as e:
        print("postproceso de voz fallo, queda sin cambio:", e, flush=True)
    return k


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
    dudosas = []
    for t in pendientes:
        t1 = time.time()
        dest = ruta(lote, t)
        k = una_frase(m, t, dest)
        if ULTIMA.get("malas"):
            # 31/12 (Mui eligió "Las 6"): antes quedaba la "menos mala" aunque dijera "Emelette" y Mui lo descubría al oír
            # el reel. Ahora esa toma se aparta (queda .dudosa.wav para escucharla) y la frase sale con Andrea.
            os.replace(dest, dest[:-4] + ".dudosa.wav")
            dudosas.append({"texto": t, "oido": ULTIMA["oido"], "palabras": ULTIMA["malas"]})
            print(f"::warning::Voz clonada dudosa, va con Andrea: «{t}» se oyó «{ULTIMA['oido']}» "
                  f"(mal: {', '.join(ULTIMA['malas'])})", flush=True)
        else:
            print(f"ok ({time.time() - t1:.0f} s, toma {k + 1}): {t}", flush=True)
    if dudosas:
        rep = os.path.join(os.path.dirname(ruta(lote, "x")), "revision.json")
        json.dump(dudosas, open(rep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Frases dudosas: {len(dudosas)} (detalle en {rep}). Sumar sus palabras a scripts/guineo/palabras_clon.json.", flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
