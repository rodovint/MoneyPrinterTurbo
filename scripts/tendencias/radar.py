"""Radar social Guineo Comunicaciones (Mui, 22/12/2026).

Google Trends llega tarde: cuando un tema aparece ahí, ya lleva horas en redes.
Este radar corre cada hora y busca señales TEMPRANAS:
  1) Tendencias de X en Ecuador (trends24.in): qué temas están entrando AHORA.
  2) Google Noticias (RSS de las últimas 6 h) para fútbol ecuatoriano y figuras:
     agrupa titulares parecidos y cuenta cuántos medios distintos lo publican
     (si 3+ medios lo sacan en pocas horas, está explotando).
  3) Reddit (r/futbol, r/Ecuador, r/soccer): lo más comentado.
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
    "Barcelona SC", "Emelec", "Liga de Quito", "Independiente del Valle", "LigaPro Ecuador",
    "Selección de Ecuador fútbol", "Aucas", "Deportivo Cuenca", "Orense SC", "Macará", "Universidad Católica Ecuador",
    "Enner Valencia", "Moisés Caicedo", "Piero Hincapié", "Pervis Estupiñán", "Kendry Páez", "Willian Pacho",
    "Gonzalo Plata", "Jordy Caicedo", "Alan Minda", "futbolista ecuatoriano",
    "fútbol ecuatoriano polémica", "árbitro LigaPro", "Segunda Categoría Ecuador", "Serie B Ecuador",
    "Boca Juniors", "Copa Libertadores", "Messi", "Cristiano Ronaldo", "Real Madrid", "Barcelona FC",
]
SUBS = ["futbol", "Ecuador", "soccer"]
STOP = set("""de la el los las un una y en a al del por para con que se su sus es lo como mas más tras sobre ante
vs ya no le les fue ser este esta esto son hay muy pero o u e the of and in to for on at is new""".split())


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


def x_ecuador():
    """Tendencias de X en Ecuador por hora (trends24.in). Devuelve la hora más reciente y cuáles son nuevas."""
    try:
        page = bajar("https://trends24.in/ecuador/")
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"[:200]}
    bloques = re.findall(r'<ol class="trend-card__list">(.*?)</ol>', page, re.S)
    horas = []
    for b in bloques[:6]:
        items = []
        for m in re.finditer(r'<a[^>]*class="trend-link"[^>]*>(.*?)</a>(?:.*?<span class="tweet-count"[^>]*data-count="(\d*)")?', b, re.S):
            items.append({"tema": html.unescape(re.sub("<.*?>", "", m.group(1))).strip(), "tuits": int(m.group(2)) if m.group(2) else None})
        if items:
            horas.append(items)
    if not horas:
        return {"error": "sin datos (cambió el formato de trends24)"}
    ahora_l = horas[0]
    antes = {norm(i["tema"]) for h in horas[1:] for i in h}
    for pos, i in enumerate(ahora_l, 1):
        i["puesto"] = pos
        i["nuevo_esta_hora"] = norm(i["tema"]) not in antes
        i["horas_en_lista"] = sum(1 for h in horas if norm(i["tema"]) in {norm(j["tema"]) for j in h})
    return {"fuente": "trends24.in/ecuador (X)", "ultima_hora": ahora_l[:40]}


def noticias():
    """Google Noticias, últimas 6 h, agrupado por historia."""
    items = []
    for q in CONSULTAS:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": f"{q} when:6h", "hl": "es-419", "gl": "EC", "ceid": "EC:es-419"})
        try:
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
            items.append({"titulo": tit.strip(), "medio": src.strip(), "fecha": fecha, "enlace": it.findtext("link"), "consulta": q})
        time.sleep(1)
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
        if mejor and ms >= 0.45:
            mejor["items"].append(it)
            mejor["tk"] |= tk
        else:
            grupos.append({"tk": set(tk), "items": [it]})
    salida = []
    t0 = ahora()
    for g in grupos:
        medios = {i["medio"] for i in g["items"] if i["medio"]}
        primero = min(i["fecha"] for i in g["items"])
        ultimo = max(i["fecha"] for i in g["items"])
        horas = max(0.25, (t0 - primero).total_seconds() / 3600)
        salida.append({
            "historia": g["items"][-1]["titulo"],
            "medios": len(medios),
            "medios_lista": sorted(medios)[:8],
            "primera_publicacion": primero.isoformat(timespec="minutes"),
            "ultima_publicacion": ultimo.isoformat(timespec="minutes"),
            "velocidad_medios_por_hora": round(len(medios) / horas, 2),
            "consulta": g["items"][0]["consulta"],
            "enlaces": [i["enlace"] for i in g["items"][:3]],
            "_tk": sorted(g["tk"]),
        })
    salida.sort(key=lambda s: (s["medios"] >= 3, s["velocidad_medios_por_hora"], s["medios"]), reverse=True)
    return salida[:40]


def reddit():
    out = {}
    for s in SUBS:
        try:
            d = json.loads(bajar(f"https://www.reddit.com/r/{s}/hot.json?limit=15&raw_json=1"))
            out[s] = [
                {"titulo": c["data"]["title"], "votos": c["data"]["score"], "comentarios": c["data"]["num_comments"],
                 "hace_horas": round((time.time() - c["data"]["created_utc"]) / 3600, 1), "enlace": "https://reddit.com" + c["data"]["permalink"]}
                for c in d["data"]["children"] if not c["data"].get("stickied")
            ]
        except Exception as e:
            out[s] = {"error": f"{type(e).__name__}: {e}"[:200]}
        time.sleep(1)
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
    x = x_ecuador()
    news = noticias()
    for n in news:
        tk = set(n.pop("_tk"))
        n["ya_en_google_trends"] = ya(tk)
        n["brecha_temprana"] = (not n["ya_en_google_trends"]) and n["medios"] >= 2
    if isinstance(x, dict) and "ultima_hora" in x:
        for i in x["ultima_hora"]:
            tk = tokens(i["tema"].lstrip("#"))
            i["ya_en_google_trends"] = ya(tk)
            i["brecha_temprana"] = not i["ya_en_google_trends"]
    datos = {
        "fecha": ahora().isoformat(timespec="minutes"),
        "como_leerlo": "Prioridad: (1) noticias con medios>=3 y brecha_temprana; (2) temas de X nuevo_esta_hora o subiendo de puesto relacionados con deporte; (3) Reddit con muchos comentarios. Google Trends confirma, no descubre.",
        "x_ecuador": x,
        "noticias": news,
        "reddit": reddit(),
    }
    os.makedirs(OUT, exist_ok=True)
    sello = ahora().strftime("%Y-%m-%d-%H%M")
    for ruta in (f"{OUT}/radar-ultimo.json", f"{OUT}/radar-{sello}.json"):
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    print("radar guardado", sello, "noticias:", len(news))


if __name__ == "__main__":
    main()
