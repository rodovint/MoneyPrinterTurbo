"""Radar social Guineo Comunicaciones (Mui, 22/12/2026).

Google Trends llega tarde: cuando un tema aparece ahí, ya lleva horas en redes.
Este radar corre cada hora y busca señales TEMPRANAS:
  1) Tendencias de X en Ecuador (trends24.in): qué temas están entrando AHORA.
  2) Google Noticias (RSS de las últimas 8 h; 15 h en la mañana) para fútbol ecuatoriano y figuras:
     agrupa titulares parecidos y cuenta cuántos medios distintos lo publican
     (si 3+ medios lo sacan en pocas horas, está explotando).
Marca "brecha_temprana" cuando un tema está en X o en varios medios pero todavía
NO aparece en Google Trends de Ecuador (rss-ultimo.json): esos son los que hay
que trabajar primero.

Guarda lotes/tendencias/auto/radar-ultimo.json (+ copia con fecha). Solo stdlib.
"""
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Guayaquil")
OUT = "lotes/tendencias/auto"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GuineoRadar/1.0"}
CONSULTAS = [
    # Ecuador (24/12: más mercado, legionarios, virales y medios locales; antes se perdían)
    "\"Barcelona SC\"", "Emelec", "\"Liga de Quito\"", "\"Independiente del Valle\"", "LigaPro", "\"El Nacional\" fútbol Quito",
    "Selección de Ecuador fútbol", "Aucas", "\"Deportivo Cuenca\"", "\"Orense SC\"", "Macará", "\"Universidad Católica\" Ecuador fútbol",
    "fichajes LigaPro 2027", "refuerzo Emelec OR Barcelona SC OR Liga", "Enner Valencia", "\"Moisés Caicedo\"", "Hincapié Arsenal", "Pervis Estupiñán",
    "\"Kendry Páez\"", "\"Willian Pacho\"", "\"Gonzalo Plata\"", "\"Jordy Caicedo\"", "\"Alan Minda\"", "futbolista ecuatoriano", "ecuatoriano gol OR fichaje OR debut",
    "jugador ecuatoriano viral", "polémica fútbol ecuatoriano", "árbitro LigaPro", "Segunda Categoría Ecuador", "Machala fútbol OR deporte",
    "site:studiofutbol.com.ec", "site:elfutbolero.com.ec", "site:primicias.ec deportes", "site:ecuavisa.com deportes", "site:bolavip.com ecuador", "site:eluniverso.com deportes", "site:extra.ec deportes", "site:teleamazonas.com deportes",
    # Mundo
    "Boca Juniors", "\"Real Madrid\"", "Messi", "\"Cristiano Ronaldo\"", "fútbol viral video", "futbolista polémica declaraciones",
]
MED_EC = re.compile(r"primicias|ecuavisa|teleamazonas|el universo|el comercio|diario extra|portal extra|^extra|expreso|studio ?f[uú]tbol|futbolero ecuador|elfutbolero|bolavip ecuador|vistazo|el mercurio|el diario ecuador|la hora|metro ecuador|ecuagol|tc televisi|gamavisi|oromar|kch|tel[eé]grafo|diario correo|machala", re.I)
TEMA_EC = re.compile(r"ecuador|ecuatorian|ligapro|barcelona sc|barcelona de guayaquil|[ií]dolo del astillero|torero|emelec|bombillo|liga de quito|\bldu\b|independiente del valle|\bidv\b|aucas|orense|macar[aá]|deportivo cuenca|t[eé]cnico universitario|mushuc|delf[ií]n sc|libertad fc|guayaquil city|deportivo quito|machala|\bla tri\b|enner|mois[eé]s caicedo|hincapi[eé]|estupi[nñ][aá]n|kendry|pacho|gonzalo plata|jordy caicedo|alan minda|yeboah|gal[ií]ndez|becc?acece|preciado|sarmiento|franco posse|carabal[ií]|varini|galo rodr|\begas\b|portoviejo|felipe caicedo|joao plata|arboleda", re.I)
MEDIOS_BASURA = re.compile(r"gainblers|karlobag|tu futbolero|radio centro|apuestas|pron[oó]stico|futbolred apuestas", re.I)
RUIDO = re.compile(r"resultados en vivo|estad[ií]sticas y h2h|apuestas|pron[oó]stico|cuotas|cu[aá]ndo juega|d[oó]nde ver|en vivo online|hor[oó]scopo|loter[ií]a", re.I)
STOP = set("""de la el los las un una y en a al del por para con que se su sus es lo como mas más tras sobre ante
vs ya no le les fue ser este esta esto son hay muy pero o u e the of and in to for on at is new""".split())


DEPORTE = re.compile(r"f[uú]tbol|futbol|ligapro|gol|arquero|delantero|defens|volante|\bdt\b|t[eé]cnico|entrenador|fichaj|fich[aó]|refuerzo|plantilla|plantel|partido|estadio|hincha|\bfef\b|selecci[oó]n|la tri|barcelona|emelec|liga de|\bldu\b|\bidv\b|independiente|aucas|orense|macar[aá]|cuenca|mushuc|delf[ií]n|caicedo|hincapi|enner|pacho|kendry|estupi|plata|preciado|minda|gaibor|arsenal|chelsea|psg|boca|premier|libertadores|sudamericana|mundial|[aá]rbitro|deport|olimp|marat[oó]n|ciclis|carapaz|tenis|ufc", re.I)


def ahora():
    return dt.datetime.now(TZ)


def bajar(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


def tokens(t):
    return {w for w in norm(t).split() if len(w) > 2 and w not in STOP}


def _anclas_x(page):
    nombres = []
    for m in re.finditer(r'<a[^>]+href="(https?://(?:www\.)?(?:twitter|x)\.com/search\?q=[^"]+|/ecuador/trend/[^"]+)"[^>]*>(.*?)</a>', page, re.S):
        t = html.unescape(re.sub("<.*?>", "", m.group(2))).strip()
        if t and norm(t) not in {norm(n) for n in nombres}:
            nombres.append(t)
    return nombres


def x_ecuador(previo):
    """Tendencias de X en Ecuador (trends24.in, respaldo getdaytrends.com). 'nuevo' = no estaba en el radar anterior."""
    for url in ("https://trends24.in/ecuador/", "https://getdaytrends.com/ecuador/"):
        try:
            nombres = _anclas_x(bajar(url))[:40]
        except Exception as e:
            print("x", url, type(e).__name__, e, file=sys.stderr)
            continue
        if len(nombres) >= 10:
            antes = {norm(n): i for i, n in enumerate(previo)}
            lista = []
            for pos, n in enumerate(nombres, 1):
                k = norm(n)
                lista.append({"tema": n, "puesto": pos, "nuevo_desde_ultima_hora": k not in antes,
                              "sube_puestos": (antes[k] + 1 - pos) if k in antes else None})
            return {"fuente": url + " (X)", "ultima_hora": lista}
    return {"error": "sin datos de tendencias de X"}


def noticias():
    """Google Noticias agrupado por historia. De madrugada/mañana mira 15 h (para no perder la noche anterior), el resto del día 8 h."""
    ventana = 15 if ahora().hour < 11 else 8
    items = []
    for q in CONSULTAS:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": f"{q} when:{ventana}h", "hl": "es-419", "gl": "EC", "ceid": "EC:es-419"})
        try:
            try:
                root = ET.fromstring(bajar(url))
            except Exception:
                time.sleep(6)
                root = ET.fromstring(bajar(url))
        except Exception as e:
            print("noticias", q, type(e).__name__, e, file=sys.stderr)
            continue
        for it in root.iter("item"):
            tit = it.findtext("title") or ""
            src = it.findtext("source") or ""
            if src and tit.endswith(" - " + src):
                tit = tit[: -len(src) - 3]
            try:
                fecha = email.utils.parsedate_to_datetime(it.findtext("pubDate")).astimezone(TZ)
            except Exception:
                continue
            if MEDIOS_BASURA.search(src) or RUIDO.search(tit) or (ahora() - fecha).total_seconds() > ventana * 3600 + 900:
                continue
            items.append({"titulo": tit.strip(), "medio": src.strip(), "fecha": fecha, "enlace": it.findtext("link"), "consulta": q})
        time.sleep(2)
    vistos, grupos = set(), []
    for it in sorted(items, key=lambda x: x["fecha"]):
        clave = (norm(it["titulo"]), it["medio"])
        if clave in vistos:
            continue
        vistos.add(clave)
        tk = tokens(it["titulo"])
        mejor, ms = None, 0
        for g in grupos:
            inter = len(tk & g["tk"])
            s = inter / max(1, min(len(tk), len(g["tk"])))
            if inter >= 3 and s > ms:
                mejor, ms = g, s
        if mejor and ms >= 0.5:
            mejor["items"].append(it)
        else:
            grupos.append({"tk": set(tk), "items": [it]})
    salida = []
    t0 = ahora()
    for g in grupos:
        medios = {i["medio"] for i in g["items"] if i["medio"]}
        primero = min(i["fecha"] for i in g["items"])
        ultimo = max(i["fecha"] for i in g["items"])
        horas = max(0.25, (t0 - primero).total_seconds() / 3600)
        titulos = " ".join(i["titulo"] for i in g["items"])
        med_ec = sum(1 for m in medios if MED_EC.search(m))
        tema_ec = bool(TEMA_EC.search(titulos))
        edad = (t0 - ultimo).total_seconds() / 3600
        # puntaje: cuántos medios lo publican manda; ser tema de Ecuador suma; la velocidad ya no infla a 1 solo medio
        punt = 2 * len(medios) + (4 if tema_ec else 0) + 1.5 * med_ec + (min(4, len(medios) / horas) if len(medios) >= 2 else 0) - 0.25 * edad
        salida.append({
            "historia": max((i["titulo"] for i in g["items"]), key=lambda t: (bool(TEMA_EC.search(t)), len(t))),
            "puntaje": round(punt, 1),
            "medios": len(medios),
            "medios_ecuador": med_ec,
            "medios_lista": sorted(medios)[:8],
            "primera_publicacion": primero.isoformat(timespec="minutes"),
            "ultima_publicacion": ultimo.isoformat(timespec="minutes"),
            "velocidad_medios_por_hora": round(len(medios) / horas, 2),
            "ecuador": tema_ec,
            "deporte": bool(DEPORTE.search(titulos)),
            "enlaces": [i["enlace"] for i in g["items"][:3]],
            "_tk": sorted(g["tk"]),
        })
    salida.sort(key=lambda s: s["puntaje"], reverse=True)
    return [x for x in salida if x["ecuador"] and x["deporte"]][:35] + [x for x in salida if x["ecuador"] and not x["deporte"]][:6] + [x for x in salida if not x["ecuador"] and x["deporte"]][:20]


def ya_propuestos():
    """Títulos de los borradores de los últimos 3 días, para marcar lo que Mui ya vio."""
    import glob
    out = []
    for d in range(0, 4):
        dia = (ahora() - dt.timedelta(days=d)).strftime("%Y-%m-%d")
        for f in glob.glob(f"lotes/borradores/{dia}*.md"):
            for l in open(f, encoding="utf-8", errors="replace"):
                m = re.match(r"\s*\d+\.\s.*?\*\*(.+?)\*\*", l)
                if m:
                    out.append((dia, tokens(m.group(1))))
    return out


def en_trends():
    try:
        d = json.load(open(f"{OUT}/rss-ultimo.json", encoding="utf-8"))
        ec = d["paises"].get("EC", [])
        return [tokens(t["tema"] + " " + " ".join(t.get("titulares", []))) for t in ec if isinstance(t, dict)]
    except Exception:
        return []


def main():
    tr = en_trends()
    ya = lambda tk: any(len(tk & t) >= 2 or (len(tk) <= 2 and tk and tk <= t) for t in tr)
    try:
        previo = [i["tema"] for i in json.load(open(f"{OUT}/radar-ultimo.json", encoding="utf-8"))["x_ecuador"]["ultima_hora"]]
    except Exception:
        previo = []
    x = x_ecuador(previo)
    news = noticias()
    prop = ya_propuestos()
    for n in news:
        tk = set(n.pop("_tk"))
        n["ya_propuesto"] = next((d for d, t in prop if len(tk & t) >= 3), None)
        n["ya_en_google_trends"] = ya(tk)
        n["brecha_temprana"] = (not n["ya_en_google_trends"]) and n["medios"] >= 2
    if isinstance(x, dict) and "ultima_hora" in x:
        for i in x["ultima_hora"]:
            tk = tokens(i["tema"].lstrip("#"))
            i["ya_en_google_trends"] = ya(tk)
            i["brecha_temprana"] = not i["ya_en_google_trends"]
    datos = {
        "fecha": ahora().isoformat(timespec="minutes"),
        "como_leerlo": "noticias_ecuador va primero SIEMPRE, por puntaje; noticias_mundo solo figuras o historias enormes. ya_propuesto = fecha en que Mui ya lo vio (no repetir salvo novedad). Prioridad: (1) noticias con medios>=2 y brecha_temprana; (2) temas de X nuevo_desde_ultima_hora o que suben puestos y son de deporte o de personajes del fútbol. Google Trends confirma, no descubre.",
        "x_ecuador": x,
        "noticias_ecuador": [n for n in news if n["ecuador"] and n["deporte"]],
        "otros_ecuador": [n for n in news if n["ecuador"] and not n["deporte"]],
        "noticias_mundo": [n for n in news if not n["ecuador"]],
    }
    os.makedirs(OUT, exist_ok=True)
    sello = ahora().strftime("%Y-%m-%d-%H%M")
    for ruta in (f"{OUT}/radar-ultimo.json", f"{OUT}/radar-{sello}.json"):
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    print("radar guardado", sello, "noticias:", len(news))


if __name__ == "__main__":
    main()
