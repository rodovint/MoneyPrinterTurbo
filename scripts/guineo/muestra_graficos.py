"""Muestra rapida de la libreria de graficos animados de Guineo (capa Remotion), sin voz ni reel completo.

18/12 (Mui: "que los agentes de Guineo usen los graficos mejorados en los videos"). Arma la capa con las mismas
funciones de generar.py (texto_remotion, placa_remotion, sticker_remotion) para tarjetas de ejemplo y escribe
el JSON que dibuja render.mjs. La corre .github/workflows/muestras-graficos.yml y deja el mp4 en la rama
claude/pruebas-graficos. Uso: python scripts/guineo/muestra_graficos.py salida/capa.json
"""
import importlib.util
import json
import os
import sys
import types

sys.modules.setdefault("edge_tts", types.ModuleType("edge_tts"))  # la voz no hace falta para la muestra
aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("generar", os.path.join(aqui, "generar.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

SEG = 3.0  # segundos por tarjeta
TARJETAS = [
    {"tipo": "titular", "sobre": "BOCA JUNIORS", "texto": "ALAN FRANCO YA TIENE NUEVO CLUB", "sticker": "check"},
    {"tipo": "marcador", "pie": "SUPERCOPA · 13 DE MAYO", "equipos": [
        {"nombre": "INDEPENDIENTE DEL VALLE", "color": "#1F6FC5", "escudo": "img/escudos/independiente-del-valle.png", "goles": 3},
        {"nombre": "U. CATÓLICA", "color": "#003DA5", "escudo": "img/escudos/universidad-catolica.png", "goles": 0}], "sticker": "confeti_ecuador"},
    {"tipo": "titular", "sobre": "LIBERTADORES", "texto": "¿EN QUÉ PUESTO JUGARÁ?", "sticker": "pregunta"},
    {"tipo": "partido", "hora": "¿SE CRUZAN?", "pie": "LIBERTADORES · FASE 2", "equipos": [
        {"nombre": "AUCAS", "color": "#D71920", "escudo": "img/escudos/aucas.png"},
        {"nombre": "SANTOS", "color": "#1A1A1A", "escudo": "img/escudos/santos.png"}]},
    {"tipo": "titular", "sobre": "MERCADO", "texto": "SIN OFERTA FORMAL TODAVÍA", "sticker": "alerta"},
    {"tipo": "marcador", "pie": "MBAPPÉ 2' · DIOMANDÉ 4'", "equipos": [
        {"nombre": "ARSENAL", "color": "#EF0107", "escudo": "img/escudos/arsenal.png", "goles": 0},
        {"nombre": "REAL MADRID", "color": "#00529F", "escudo": "img/escudos/real-madrid.png", "goles": 2}]},
    {"tipo": "escudo", "escudo": "img/escudos/independiente-del-valle.png", "sobre": "LIGAPRO", "texto": "EL CAMPEÓN SE DEFINE EN QUITO"},
    {"tipo": "cita", "texto": "VAMOS A PELEAR HASTA EL FINAL", "autor": "— Alan Franco, en la presentación", "sticker": "flecha"},
    {"tipo": "partido", "hora": "IDA Y VUELTA", "pie": "IDA: CHUCHO BENÍTEZ · VUELTA: MONUMENTAL", "equipos": [
        {"nombre": "GUAYAQUIL CITY", "color": "#2E7DB8", "escudo": "img/escudos/guayaquil-city.png"},
        {"nombre": "BARCELONA SC", "color": "#1A1A1A", "escudo": "img/escudos/Barcelonasc.png"}]},
]


def main(dest):
    oy, cap_y = 240, 1170
    tit, pla, sti = [], [], []
    for n, c in enumerate(TARJETAS):
        ini, fin = n * SEG, (n + 1) * SEG
        if c["tipo"] in g.TEXTOS_RM:
            tit.append(g.texto_remotion(c, ini, fin, oy, len(tit), False))
            fondo, huecos = oy + g.fondo_texto(c), g.huecos_texto(c, oy)
        else:
            pla.append(g.placa_remotion(c, ini, fin, oy, False))
            fondo, huecos = oy + g.fondo_placa(c), ()
        if c.get("sticker"):
            sti += g.sticker_remotion(c["sticker"], ini, fin, cap_y, fondo, False, False, False, False, None, None, huecos)
    hx = lambda t: "#%02X%02X%02X" % t
    props = {"frames": round(len(TARJETAS) * SEG * g.FPS), "subs": [], "horas": [], "opciones": [], "boton": None,
             "portadas": [], "cifras": [], "stickers": sti, "titulares": tit, "placas": pla,
             "colores": {"acento": hx(g.Y), "acentoTexto": hx(g.YT), "acentoClaro": hx(g.YC), "ink": hx(g.INK), "oscuro": hx(g.BG)}}
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(props, f, ensure_ascii=False)
    print(f"capa de muestra: {len(tit)} titulares, {len(pla)} marcadores/partidos, {len(sti)} stickers -> {dest}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "salida/capa.json")
