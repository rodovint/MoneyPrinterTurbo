"""Revisor de lotes de Guineo Comunicaciones (12/12/2026).

Convierte en chequeos automaticos las correcciones de Mui que estan en RECURSOS.md, para que
ningun agente las repita. Corre solo en la Action antes de generar (avisos ::warning::) y lo puede
correr cualquier agente antes de entregar:

    python3 scripts/guineo/revisar_lote.py lotes/actual.json

ERROR = el generador se va a caer o el reel sale mal seguro (se corrige antes de generar).
AVISO = regla de Mui que probablemente se esta rompiendo (revisar; si es a proposito, se deja).
Sale con codigo 1 solo si hay ERRORES.
"""
import json
import os
import re
import sys
import unicodedata

NUM_LETRAS = ("tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete "
              "dieciocho diecinueve veinte veinti treinta cuarenta cincuenta sesenta setenta ochenta noventa cien ciento "
              "doscientos trescientos quinientos mil").split()
VACIAS = set(("para porque sobre entre desde hasta contra cuando donde ahora antes despues todos todas "
              "tiene tienen estaba fueron puede pueden mismo misma este esta estos estas otra otro otros "
              "guineo comunicaciones sigue siguenos solo pero tambien como mucho muchos aunque").split())
ABIERTAS = ("que opinas", "que piensas", "que te parece", "por que", "como ves", "cual crees", "cuentame")
RIVALES = [("barcelona", "emelec"), ("liga de quito", "aucas"), ("liga de quito", "el nacional"), ("boca", "river")]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌]")


def plano(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def palabras(s):
    return re.findall(r"[a-z0-9]+", plano(s))


def textos_grafico(g):
    out = []
    for k in ("texto", "sobre", "pie", "titulo", "valor", "autor", "rol", "nombre", "dato"):
        if isinstance(g.get(k), str):
            out.append(g[k])
    return out


try:  # 31/12: lista de palabras que el clon dijo mal (la amplía voz_clon.py con su revision.json)
    DIFICILES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "palabras_clon.json"), encoding="utf-8"))
except Exception:
    DIFICILES = []


def revisar_reel(r, n, base):
    err, av = [], []
    esc = r.get("escenas", [])
    pre = f"reel {n:02d}"
    todo = json.dumps(r, ensure_ascii=False)
    if "guineo deportes" in plano(todo):
        err.append("dice 'Guineo Deportes': siempre 'Guineo Comunicaciones' (Mui 15/11)")
    if re.search(r"pocho|harb|radio centro", plano(todo)):
        err.append("menciona a Pocho Harb o Radio Centro: fuente vetada (Mui 08/12)")
    if r.get("portada") is False:
        av.append("tiene \"portada\": false; todo reel de noticias lleva portada salvo que Mui lo pida (11/12)")
    elif esc and (esc[0].get("grafico") or {}).get("tipo") in ("tv", "pizarra", "pixel", "retro"):
        av.append("la escena 1 es una jugada animada: el generador no la convierte en portada; "
                  "pon la portada en la escena 1 y la jugada en la 2 (Portada SIEMPRE, Mui 28/12)")
    if "pendiente" in plano(todo) and "credito" in todo:
        for e in esc:
            if "pendiente" in plano(e.get("credito", "")):
                err.append(f"credito de relleno '{e['credito']}': se imprime en el video (09/12)")
    # duracion
    if all("inicio" in e and "fin" in e for e in esc) and esc:
        dur = sum(float(e["fin"]) - float(e["inicio"]) for e in esc)
    else:
        dur = sum(len(e.get("texto", "").split()) for e in esc) / 2.6
    if esc and not (29 <= dur <= 41):
        av.append(f"dura ~{dur:.0f} s; noticias 30-40 s, animación/rebobina 40-45 s (datos de Facebook, 07/12)")
    prev = set()
    for i, e in enumerate(esc, 1):
        t = e.get("texto", "")
        p = plano(t)
        dicho = plano(e.get("dicho", ""))
        donde = f"{pre} escena {i}"
        if "xavi" in p and "chavi" not in dicho:
            err.append(f"{donde}: Xavi sin \"dicho\" con 'Chavi' (Mui 17/11)")
        if re.search(r"\bmiler\b", p) and str(e.get("voz", "")).lower() in ("andrea", "luis", "mui") and "miler" not in dicho:
            err.append(f"{donde}: Miler sin \"dicho\" con 'Míler' (la voz dice 'Mailer'; se pronuncia como se escribe, Mui 20/12)")
        voz = str(e.get("voz", "")).lower()
        if re.search(r"\btri\b", p) and voz in ("andrea", "luis") and "tri" not in dicho.replace("trí", "tri"):
            av.append(f"{donde}: 'Tri' con Andrea sin \"dicho\" ('la Trí'); mejor que la diga Mui (30/11)")
        if voz == "mui":  # 31/12 (Mui eligió "Las 6"): palabras que el clon ya dijo mal
            dch = plano(e.get("dicho", e.get("texto", "")))
            for x in DIFICILES:
                if plano(x["palabra"]) and re.search(r"\b" + re.escape(plano(x["palabra"])) + r"\b", dch):
                    av.append(f"{donde}: la voz clonada ya dijo mal '{x['palabra']}' ({x.get('dijo', '')}); mejor {x.get('usar', 'que lo diga Andrea')}")
        if r.get("audio") and voz == "mui":
            av.append(f"{donde}: el reel tiene audio grabado y esta escena lleva \"voz\": \"mui\" (activa la voz clonada, 12/12)")
        letras = [w for w in palabras(t) if any(w == x or (x == "veinti" and w.startswith(x)) for x in NUM_LETRAS)]
        if letras:
            av.append(f"{donde}: número en letras ({', '.join(letras)}); va en cifras (Mui 12/12)")
        if i < len(esc) - 1 and re.search(r"\bsigue(nos)?\b|\bsiguenos\b|suscribete", p) and len(esc) > 3:
            av.append(f"{donde}: invitación a seguir a mitad del video; va al final (07/12)")
        act = {w for w in palabras(t) if len(w) >= 5 and w not in VACIAS and not w.isdigit()}
        rep = sorted(act & prev)
        if rep:
            av.append(f"{donde}: repite {', '.join(rep)} de la frase anterior; sinónimo o apodo (Mui 11/12)")
        prev = act
        g = e.get("grafico") or {}
        for tx in textos_grafico(g):
            if EMOJI.search(tx):
                av.append(f"{donde}: emoji en el gráfico ('{tx}'); la fuente no los tiene, sale un cuadro vacío (09/12)")
            if re.search(r"\d\.\d", tx) and not re.search(r"\d\.\d{3}", tx):
                av.append(f"{donde}: decimal con punto ('{tx}'); va con coma (23/11)")
        if g.get("tipo") in ("partido", "marcador"):
            eqs = g.get("equipos", [])
            for q in eqs:
                if str(q.get("escudo", "")).endswith("/barcelona.png"):
                    av.append(f"{donde}: Barcelona SC va con \"escudo\": \"img/escudos/Barcelonasc.png\" (barcelona.png salió mal, 06/12)")
                if str(q.get("color", "")).upper() in ("#FFFFFF", "#FFF"):
                    av.append(f"{donde}: {q.get('nombre')} con color blanco: el nombre se pierde; usa su segundo color (07/12)")
                esc_q = q.get("escudo")
                if esc_q and not os.path.exists(os.path.join(base, esc_q)):
                    av.append(f"{donde}: no existe el escudo {esc_q}; sin los dos escudos la tarjeta sale sin ninguno (17/11)")
            if g.get("tipo") == "partido" and not g.get("hora"):
                av.append(f"{donde}: tarjeta partido sin \"hora\"; en previas va la hora de Ecuador (12/12)")
            if g.get("tipo") == "partido" and g.get("hora") and e.get("hora"):
                av.append(f"{donde}: \"hora\" de escena + tarjeta partido con hora: sale repetida y tapa el pie de la tarjeta; deja solo la de la tarjeta (13/12)")
        if g.get("tipo") in ("billetes", "racha", "barras"):  # 28/12: cifras visibles (cifras_vivas.py)
            num = lambda v: re.fullmatch(r"\d{1,3}(\.\d{3})+|\d+(,\d+)?", str(v).strip()) is not None
            if g["tipo"] in ("billetes", "racha") and not num(g.get("valor", "")):
                av.append(f"{donde}: {g['tipo']} con \"valor\" '{g.get('valor')}': va solo el número en cifras (\"8\", \"1,5\", \"2.500\"); "
                          "la moneda va en \"moneda\" y la palabra en \"unidad\" (si no, no cuenta)")
            if g["tipo"] == "racha" and num(g.get("valor", "")) and float(str(g["valor"]).replace(".", "").replace(",", ".")) > 30:
                av.append(f"{donde}: racha de más de 30: se dibujan 30 hojas")
            if g["tipo"] == "racha" and g.get("marcas") and num(g.get("valor", "")) and len(g["marcas"]) != int(float(str(g["valor"]).replace(".", "").replace(",", "."))):
                av.append(f"{donde}: racha con {len(g['marcas'])} \"marcas\" y valor {g['valor']}: deben coincidir (una marca por partido)")
            if g["tipo"] == "barras":
                fl = [f for f in g.get("filas", []) if isinstance(f, dict)]
                if not 2 <= len(fl) <= 5:
                    av.append(f"{donde}: barras con {len(fl)} filas (de 2 a 5)")
                if any(not num(f.get("valor", "")) for f in fl):
                    av.append(f"{donde}: barras: cada \"valor\" va en cifras sin símbolos (la moneda en \"moneda\", lo demás en \"sufijo\")")
                con = [bool(f.get("escudo")) for f in fl]
                if any(con) and not all(con):
                    av.append(f"{donde}: barras con escudo en unas filas y en otras no: salen SIN escudos (todos o ninguno, 17/11)")
                for f in fl:
                    if f.get("escudo") and not os.path.exists(os.path.join(base, f["escudo"])):
                        av.append(f"{donde}: no existe el escudo {f['escudo']}; la tarjeta sale sin escudos")
            if not g.get("fuente"):
                av.append(f"{donde}: {g['tipo']} sin \"fuente\" (toda cifra con fuente)")
        for campo in ("foto", "video"):
            ruta = e.get(campo)
            if ruta and not os.path.exists(os.path.join(base, ruta)) and not ruta.startswith("privado/"):
                (err if campo == "foto" else av).append(f"{donde}: no existe {campo} '{ruta}'" + (" (generar.py se cae)" if campo == "foto" else ""))
        if (e.get("video") or "").strip() and not e.get("credito") and not str(e["video"]).startswith("img/propio"):
            av.append(f"{donde}: clip sin \"credito\" (06/12)")
        st = e.get("sticker")
        if st:  # 18/12: stickers Lottie propios (ver RECURSOS.md)
            nom = str(st.get("nombre", "") if isinstance(st, dict) else st).lower()
            if nom not in ("alerta", "pregunta", "flecha", "check", "equis", "confeti", "confeti_ecuador", "confeti_guineo", "confeti_uruguay"):
                av.append(f"{donde}: sticker '{nom}' no existe (alerta, pregunta, flecha, check, equis, confeti, confeti_ecuador, confeti_guineo, confeti_uruguay); se omite")
            elif i == 1:
                av.append(f"{donde}: sticker en la primera escena: ahí manda el gancho, se omite")
            elif nom == "confeti" and (e.get("grafico") or {}).get("tipo") != "cifra":
                av.append(f"{donde}: el confeti va solo en escenas con gráfico \"cifra\"")
    # Mui 28/12 (ganchos virales): tres ganchos a la vez; el texto de la portada no repite la primera frase
    if esc:
        g1 = esc[0].get("grafico") or {}
        if g1.get("tipo") in ("portada", "titular", "escudo", "cifra", "protagonista", "billetes", "racha", "barras"):  # 28/12: todas se vuelven portada
            voz1 = set(palabras(esc[0].get("texto", "")))
            pant = [w for w in palabras(g1.get("texto", "")) if len(w) >= 4 and w not in VACIAS]
            if len(pant) >= 2 and sum(w in voz1 for w in pant) >= 0.75 * len(pant):
                av.append(f"{pre}: el texto de la escena 1 ({g1['tipo']}) repite la primera frase ({', '.join(pant)}); "
                          "voz y pantalla llevan datos distintos (ganchos virales, Mui 28/12)")
    # Mui 18/12: TODOS los agentes usan las mejoras nuevas (stickers Lottie y palabras resaltadas)
    if esc and not any(e.get("sticker") for e in esc):
        av.append(f"{pre}: sin \"sticker\" (2-3 por reel: alerta, pregunta, flecha, check, equis, confeti) (Mui 18/12)")
    if esc and sum(1 for e in esc if e.get("resaltar")) < len(esc) // 2:
        av.append(f"{pre}: pocas escenas con \"resaltar\" (palabra clave subrayada y en color en al menos la mitad) (Mui 18/12)")
    if esc:
        ult = plano(esc[-1].get("texto", ""))
        cola = plano(" ".join(x.get("texto", "") for x in esc[-2:]))
        if "?" in esc[-1].get("texto", "") and any(a in ult for a in ABIERTAS):
            av.append(f"{pre}: la pregunta final es abierta; debe ser cerrada (07/12)")
        if {plano(str(o)).strip() for o in (esc[-1].get("opciones") or [])} & {"si", "no"}:
            av.append(f"{pre}: quitar las opciones SÍ / NO de la pantalla; solo van opciones con 2 nombres (Mui 24/12)")
        for e in esc:
            for campo in ("texto", "dicho"):
                if re.search(r",?\s*\b(si|sí)\s+o\s+no\s*\?", e.get(campo) or "", re.I):
                    av.append(f"{pre}: la pregunta termina en \"sí o no\"; quitarlo, la pregunta ya es cerrada (Mui 20/12)")
        if not re.search(r"\bsigue(nos)?\b|\bsiguenos\b|guineo comunicaciones", cola):
            av.append(f"{pre}: el cierre no invita a seguir a Guineo Comunicaciones según el tema (07/12)")
    txt = plano(todo)
    for a, b in RIVALES:
        if re.search(rf"\b{a}\b", txt) and re.search(rf"\b{b}\b", txt):
            av.append(f"{pre}: menciona a {a} y a {b}; solo juntos si el tema es comparativo (11/12)")
    return [f"{pre}: {x}" if not x.startswith(pre) else x for x in err], [f"{pre}: {x}" if not x.startswith(pre) else x for x in av]


def revisar(lote):
    base = os.path.dirname(os.path.abspath(lote))
    reels = json.load(open(lote, encoding="utf-8"))
    errores, avisos = [], []
    for n, r in enumerate(reels, 1):
        e, a = revisar_reel(r, n, base)
        errores += e
        avisos += a
    return errores, avisos


if __name__ == "__main__":
    lote = sys.argv[1] if len(sys.argv) > 1 else "lotes/actual.json"
    errores, avisos = revisar(lote)
    gh = os.environ.get("GITHUB_ACTIONS")
    for x in errores:
        print(f"::error::{x}" if gh else f"ERROR  {x}")
    for x in avisos:
        print(f"::warning::{x}" if gh else f"AVISO  {x}")
    print(f"Revisión: {len(errores)} errores, {len(avisos)} avisos")
    sys.exit(1 if errores else 0)
