#!/usr/bin/env python3
"""Baja de API-Football las plantillas (edad, puesto, número, talla y peso) para El Profe.
Uso: plantillas.py estado | plantillas.py bajar --max 500 [--ligas ECU-A,ENG] [--previo salida.json]
La clave va solo en la variable API_FOOTBALL_KEY; nunca se imprime. Deja siempre libre una reserva del cupo diario."""
import argparse, json, os, sys, time, urllib.parse, urllib.request
BASE = "https://v3.football.api-sports.io"
# código: (id de la liga en API-Football, temporada)
LIGAS = {"ECU-A": (242, 2026), "ECU-B": (243, 2026), "ENG": (39, 2026), "ESP": (140, 2026), "ITA": (135, 2026), "GER": (78, 2026),
         "FRA": (61, 2026), "POR": (94, 2026), "NED": (88, 2026), "BRA-A": (71, 2026), "BRA-B": (72, 2026), "ARG-A": (128, 2026),
         "ARG-B": (129, 2026), "COL": (239, 2026), "COL-B": (240, 2026), "CHI": (265, 2026), "CHI-B": (266, 2026), "PER": (281, 2026),
         "PER-B": (282, 2026), "URU": (268, 2026), "URU-B": (269, 2026), "PAR": (250, 2026), "PAR-B": (251, 2026), "BOL": (344, 2026),
         "VEN": (299, 2026), "VEN-B": (300, 2026)}
usadas = 0; quedan = None; ultimo = 0.0; pausa = 0.25

def pedir(ruta, **q):
    global usadas, quedan, ultimo, pausa
    url = BASE + ruta + ("?" + urllib.parse.urlencode(q) if q else "")
    for intento in range(4):
        espera = pausa - (time.time() - ultimo)
        if espera > 0: time.sleep(espera)
        ultimo = time.time()
        r = urllib.request.Request(url, headers={"x-apisports-key": os.environ["API_FOOTBALL_KEY"], "User-Agent": "guineo-profe"})
        try:
            with urllib.request.urlopen(r, timeout=40) as f:
                d = json.load(f); h = f.headers
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503): time.sleep(20 * (intento + 1)); continue
            raise SystemExit(f"API-Football respondió {e.code} en {ruta}")
        usadas += ruta != "/status"
        if h.get("x-ratelimit-requests-remaining"): quedan = int(h["x-ratelimit-requests-remaining"])
        if h.get("X-RateLimit-Limit"): pausa = max(.12, 63 / int(h["X-RateLimit-Limit"]))
        err = d.get("errors")
        if err and "rateLimit" in str(err): time.sleep(62); continue
        return d, err
    raise SystemExit("Demasiados reintentos en " + ruta)

def estado():
    d, err = pedir("/status"); r = d.get("response") or {}
    if not r: raise SystemExit(f"Sin estado: {err}")
    s, q = r["subscription"], r["requests"]
    print(f"Plan: {s['plan']} | activo: {s['active']} | vence: {str(s['end'])[:10]} | hoy: {q['current']} de {q['limit_day']}")
    return q["limit_day"] - q["current"], q["limit_day"]

def num(x):
    t = "".join(c for c in str(x or "") if c.isdigit()); return int(t) if t else None

def main():
    a = argparse.ArgumentParser(); a.add_argument("modo", choices=["estado", "bajar"]); a.add_argument("--max", type=int, default=400)
    a.add_argument("--ligas", default=""); a.add_argument("--previo", default=""); a.add_argument("--salida", default="plantillas.json"); o = a.parse_args()
    libres, tope = estado()
    if o.modo == "estado":
        for k in ("ECU-A", "ENG"):
            i, t = LIGAS[k]; d, e = pedir("/teams", league=i, season=t); print(k, t, "equipos:", d.get("results"), "| aviso:", e or "ninguno")
        return
    cupo = min(o.max, libres - max(20, tope // 5)); print("Consultas que puedo usar:", cupo)
    if cupo < 5: raise SystemExit("Hoy no queda cupo suficiente; se deja la reserva para los reels.")
    D = json.load(open(o.previo)) if o.previo and os.path.exists(o.previo) else {"equipos": {}, "jugadores": {}}
    def guardar(): json.dump(D, open(o.salida, "w"), ensure_ascii=False, separators=(",", ":"))
    ligas = [k for k in o.ligas.split(",") if k] or list(LIGAS)
    for k in ligas:
        if any(k in e["ligas"] for e in D["equipos"].values()): continue
        if usadas >= cupo: break
        i, t = LIGAS[k]; d, e = pedir("/teams", league=i, season=t)
        if e: print("AVISO", k, e)
        for x in d.get("response", []):
            q = D["equipos"].setdefault(str(x["team"]["id"]), {"n": x["team"]["name"], "pais": x["team"]["country"], "estadio": x["venue"]["name"], "ciudad": x["venue"]["city"], "ligas": [], "plantel": None, "fichas": False})
            q["ligas"].append(k); q["t"] = t
        print(k, d.get("results"), "equipos")
    guardar()
    mios = [(i, e) for i, e in D["equipos"].items() if set(e["ligas"]) & set(ligas)]
    for i, e in mios:                                   # 1) quién está hoy en cada club (una consulta por club)
        if usadas >= cupo: break
        if e["plantel"] is not None: continue
        d, er = pedir("/players/squads", team=i); r = d.get("response") or []
        e["plantel"] = [[p["id"], p["name"], p["age"], p["number"], (p["position"] or "")[:1]] for p in (r[0]["players"] if r else [])]
        if er: print("AVISO", e["n"], er)
    guardar()
    for i, e in mios:                                   # 2) fichas con talla, peso, nacionalidad y nota (2 a 3 por club)
        if usadas >= cupo: break
        if e["fichas"]: continue
        pag = tot = 1; bien = True
        while pag <= tot and usadas < cupo + 4:
            d, er = pedir("/players", team=i, season=e["t"], page=pag)
            if er: print("AVISO", e["n"], er); bien = False; break
            tot = d["paging"]["total"]
            for x in d["response"]:
                p, s = x["player"], x["statistics"][0]
                D["jugadores"][str(p["id"])] = {"n": p["name"], "nom": p["firstname"], "ape": p["lastname"], "e": p["age"], "nac": p["nationality"], "cm": num(p["height"]), "kg": num(p["weight"]), "pos": s["games"]["position"], "nota": s["games"]["rating"], "pj": s["games"]["appearences"]}
            pag += 1
        e["fichas"] = bien
    guardar(); J = D["jugadores"].values()
    print(f"Usadas: {usadas} | quedan hoy: {quedan} | clubes: {len(mios)} | con plantel: {sum(bool(e['plantel']) for _, e in mios)} | con fichas: {sum(e['fichas'] for _, e in mios)} | jugadores con talla: {sum(bool(p['cm']) for p in J)} de {len(J)}")
main()
