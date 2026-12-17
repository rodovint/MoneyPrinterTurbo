#!/usr/bin/env python3
"""Baja de Wikimedia Commons las 2 fotos libres del reel de Deyverson para la muestra de Cinetic (Mui 17/12)."""
import json, os, urllib.parse, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = {"deyverson.jpg": "Deyverson-Palmeiras-Mundial-2021.jpg", "estadio-ldu.jpg": "Estadio de LDU Tribuna E.jpg"}
UA = {"User-Agent": "GuineoReels/1.0 (muestra)"}
for local, titulo in FOTOS.items():
    q = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "prop": "imageinfo", "titles": "File:" + titulo, "iiprop": "url|extmetadata", "iiurlwidth": 1920})
    info = next(iter(json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA)))["query"]["pages"].values()))["imageinfo"][0]
    meta = info.get("extmetadata", {})
    print(local, "|", meta.get("Artist", {}).get("value", "")[:80], "|", meta.get("LicenseShortName", {}).get("value", ""))
    with urllib.request.urlopen(urllib.request.Request(info.get("thumburl") or info["url"], headers=UA)) as r:
        open(os.path.join(AQUI, "public", "muestra", local), "wb").write(r.read())
