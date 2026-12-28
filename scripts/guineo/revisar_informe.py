"""Revisor de ganchos para guiones LARGOS (informes especiales, SRF, YouTube). Mui 28/12/2026, "Las 6", punto 2.

Uso: python revisar_informe.py lotes/borradores/2026-12-24-informe-brasil-guion.md [--ppm 175]
(contar_guion.py lo llama solo al final del conteo).

Revisa las reglas de GANCHOS VIRALES para videos largos (RECURSOS.md, 28/12):
  1. Apertura (primeros ~30 s de voz): prueba + promesa + plan.
  2. Una frase de suspenso más o menos cada minuto ("y aquí viene lo raro", "esto cambia todo"...).
  3. Que el cierre vuelva a la pregunta o promesa del título (el video cumple lo que promete el gancho).
Solo avisa: no cambia el guion. Las reglas sacadas de las métricas de Mui siguen por encima de esto.
El guion va en Markdown con una sección "## " por bloque; se ignoran las secciones de fuentes, notas y pantallas.
"""
import re
import sys

PPM = 175  # ritmo real de Mui (RECURSOS.md, ~175 palabras por minuto)
NO_VOZ = re.compile(r"fuente|nota|pantalla|referencia|créditos|creditos|miniatura|portada|descripci", re.I)

PRUEBA = re.compile(r"\d|según|segun|datos? de|revisamos|contamos|record|récord|tabla|estudio|informe de|cifras?", re.I)
PROMESA = re.compile(r"\?|vas a (saber|ver|entender|descubrir)|al final|te (cuento|vamos a contar|explico|mostramos)|"
                     r"descubr|punto débil|punto debil|la respuesta|el secreto|lo que (nadie|casi nadie)|casi nadie te", re.I)
PLAN = re.compile(r"empezamos|empecemos|arrancamos|comenzamos|primero (vamos|veremos|te)|vamos a (ver|revisar|repasar|recorrer)|"
                  r"en \d+ (partes|claves|pasos|capítulos|capitulos)|paso a paso|de a poco|y terminamos|para cerrar,? ", re.I)
SUSPENSO = re.compile(r"aquí viene|aqui viene|lo raro|lo curioso|lo más raro|esto cambia|pero hay algo|pero eso no|casi nadie|"
                      r"nadie te|nadie sabía|nadie sabia|espera|ojo:|ojo,|y entonces|lo que pasó después|lo que paso despues|"
                      r"todavía falta|todavia falta|lo mejor viene|lo peor|el giro|sin embargo|¿sabes|¿y sabes|adivina|"
                      r"no termina ahí|no termina ahi|faltaba algo|hasta que|de pronto|de repente|"
                      r"¿(cómo|como|por qué|por que|de dónde|de donde|qué pasó|que paso|quién|quien|y si|y qué|y que)\b", re.I)  # pregunta que abre un hueco = regancho


def secciones(texto):
    out = []
    for b in re.split(r"^## ", texto, flags=re.M)[1:]:
        h, _, c = b.partition("\n")
        if NO_VOZ.search(h):
            continue
        c = "\n".join(l for l in c.splitlines() if not l.strip().startswith(("[", "(", ">", "|", "<!--")))
        out.append((h.strip(), c.strip()))
    return out


def frases(c):
    return [f.strip() for f in re.split(r"(?<=[.!?…])\s+|\n+", c) if f.strip()]


def revisar(ruta, ppm=PPM):
    t = open(ruta, encoding="utf-8").read()
    titulo = (re.search(r"^# (.+)$", t, re.M) or [None, ""])[1]
    sec = secciones(t)
    av, ok = [], []
    if not sec:
        return ["sin secciones \"## \": no se puede revisar"], []
    # palabras con su minuto
    todas = []
    for h, c in sec:
        for f in frases(c):
            todas.append((h, f, len(f.split())))
    total = sum(n for _, _, n in todas)
    # 1. apertura: lo que se dice en los primeros 30 s
    lim, acc, ap = ppm / 2, 0, []
    for h, f, n in todas:
        if acc >= lim:
            break
        ap.append(f); acc += n
    a = " ".join(ap)
    for nombre, rx, ej in (("prueba", PRUEBA, "una cifra, una fuente, \"revisamos 38 partidos\""),
                           ("promesa", PROMESA, "\"al final vas a saber por qué…\""),
                           ("plan", PLAN, "\"y empezamos por el arquero\"")):
        (ok if rx.search(a) else av).append(f"Apertura (primeros 30 s): {'trae' if rx.search(a) else 'falta'} {nombre}"
                                           + ("" if rx.search(a) else f" (ej. {ej})"))
    # 2. suspenso cada minuto (se perdona el primero, que ya es la apertura)
    minutos = max(1, int(total / ppm + 0.999))
    marcas = [False] * minutos
    acc = 0
    for h, f, n in todas:
        m = min(minutos - 1, int(acc / ppm))
        if SUSPENSO.search(f):
            marcas[m] = True
        acc += n
    huecos = []
    i = 1
    while i < minutos:
        if not marcas[i]:
            j = i
            while j + 1 < minutos and not marcas[j + 1]:
                j += 1
            huecos.append((i, j + 1))
            i = j + 1
        else:
            i += 1
    if huecos:
        for x, y in huecos:
            av.append(f"Del minuto {x} al {y} no hay frase de suspenso (ej. \"y aquí viene lo raro\", \"esto cambia todo\")")
    else:
        ok.append("Suspenso: hay una frase más o menos cada minuto")
    # 3. el cierre vuelve a la promesa del título
    cierre = " ".join(c for h, c in sec[-2:]).lower()
    clave = [w for w in re.findall(r"[a-záéíóúñü]{5,}", titulo.lower()) if w not in ("informe", "especial", "guion", "graba", "espera")]
    if clave and not any(w in cierre for w in clave):
        av.append(f"El cierre no vuelve al tema del título ({', '.join(clave[:4])}): el video debe cumplir lo que promete")
    elif clave:
        ok.append("El cierre vuelve al tema del título")
    cab = f"{ruta.split('/')[-1]} · {total} palabras · unos {int(total / ppm)} min {int(total / ppm % 1 * 60):02d} s de voz"
    return av, ok, cab


def imprimir(ruta, ppm=PPM):
    r = revisar(ruta, ppm)
    av, ok = r[0], r[1]
    print("\nRevisión de ganchos (videos largos, Mui 28/12):" + (f" {r[2]}" if len(r) > 2 else ""))
    for x in ok:
        print("  ✓", x)
    for x in av:
        print("  !", x)
    return av


if __name__ == "__main__":
    ppm = PPM
    if "--ppm" in sys.argv:
        ppm = float(sys.argv[sys.argv.index("--ppm") + 1])
    imprimir(sys.argv[1], ppm)
