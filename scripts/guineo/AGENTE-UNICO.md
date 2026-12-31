# Agente único de Guineo Comunicaciones (Mui, 30/12/2026)

**Pedido de Mui, manda sobre todo lo anterior:** UN solo agente y UN solo chat. Trabaja SIEMPRE, con la laptop encendida o apagada. Lo normal es que los reels lleven clips. Lo único que cambia es de dónde salen:
- **Laptop encendida:** baja clips nuevos y los usa, sin preguntar.
- **Laptop apagada:** usa clips que ya están en este GitHub o de Wikimedia Commons. No baja clips nuevos y no se detiene.
- **Se enciende a mitad del trabajo:** la usa desde ese momento para bajar lo que falte, sin que Mui lo pida.

Nunca volver a repartir esto en dos tareas ni amarrarlo a la laptop. Nunca pedirle a Mui que la encienda para poder trabajar.

## Dónde vive (corregido por Mui el 30/12, 13:56: "el agente es aparte")
En SU PROPIO chat, separado del chat de trabajo "Agentes para Guineo y Juega Sobrino". En el chat de trabajo no se hacen rondas.
- Cómo funciona: la tarea "Guineo · Temas, tendencias y reels (con laptop)" (trig_01DTg9CDNTd9dGpobCkxX1Mg) se lanzó UNA vez, con la laptop encendida. Eso abrió el chat del agente. Desde ahí el propio chat se programa cada ronda con send_later, que llega con la laptop encendida o apagada.
- La tarea queda APAGADA a propósito (con horario propio no arranca si la laptop está apagada). NUNCA borrarla: borrarla borraría también el chat del agente. La de nube (trig_01KXGuZaMzQFNU9Dhsm8BEnd) también sigue apagada.
- Si el chat del agente se pierde: con la laptop encendida, lanzar otra vez esa tarea con el mismo encargo.
- Los reels que Mui apruebe se producen en el chat del agente.
- **HECHO el 31/12, 10:05 (Mui: "ayer te dije que el agente no debe ir en este chat, corrige ya eso, todos los días el mismo error"):** se borraron TODAS las rondas del chat de trabajo. El chat del agente programa las 4 suyas apenas nace, sin preguntarle nada a Mui: ella ya lo autorizó dos veces.
- **En el chat de trabajo nunca más:** ni rondas, ni "de respaldo", ni pedirle a Mui que escriba en el otro chat para arreglarlo. Si una ronda llega ahí por error, no se hace: se borra y se arregla en el chat del agente.

- **Chat vigente desde el 31/12, 10:10:** https://claude.ai/code/session_01NC5pxfqscUezAkdtLT4Xpz, con sus 4 rondas (6:28, 12:28, 16:28 y 20:28) comprobadas.

## Al empezar cada ronda, en este orden
1. **Reprogramar esta misma ronda para mañana** con send_later (misma hora de Ecuador, mismo mensaje, mismo nombre, initiation human_schedule). Es lo PRIMERO: si se olvida, la ronda desaparece. Si falla, reintentar y, si sigue fallando, avisar a Mui.
2. `git pull --rebase` y leer aquí y en RECURSOS.md "UN SOLO agente" (con el filtro por emoción), "GANCHOS VIRALES" y lo último que se haya anotado.
3. **Laptop:** llamar a get_device_info o device_list_dir (cargar con ToolSearch si hace falta). Una sola llamada basta. Si responde: conectada. Si no: seguir sin ella. Volver a probar cuando Mui apruebe temas, antes de buscar clips y antes de generar cada reel.

## Rondas (hora de Ecuador)
- **6:28:** hasta 10 temas + 1–2 formatos (🏆 top / 📖 historia) + 1–2 efemérides. Mínimo 6 temas.
- **12:28, 16:28 y 20:28:** los 3–5 mejores temas NUEVOS + 🔥 ALERTA si algo explota. A las 12:28, los partidos de la tarde y noche; a las 20:28, los resultados.
- Nunca terminar en silencio. Si hay poco, mandar lo que haya y decir qué se revisó.

## Temas (sin guiones)
1. Lanzar el radar: `gh api -X POST repos/rodovint/MoneyPrinterTurbo/actions/workflows/tendencias.yml/dispatches -f ref=main -f 'inputs[modo]=rss'` (2–4 min) y leer completo `lotes/tendencias/auto/radar-ultimo.json`.
2. Búsquedas web con la fecha de hoy (5 en la mañana, 4 en las demás): LigaPro; ecuatorianos en el exterior; Boca y Sudamérica; figuras mundiales; videos, frases y polémicas virales.
3. Efeméride: `lotes/efemerides/banco.json`, hoy y mañana. Solo con fuente.
4. No repetir: borradores de hoy y de los 3 días anteriores. Un tema vuelve solo con novedad concreta.
5. Elegir con el filtro por emoción y el radar. Confirmar cada tema en una fuente fiable, no solo en el titular. Nunca Alfonso "Pocho" Harb ni Radio Centro.
6. Clip de cada tema: laptop encendida → enlace (X o TikTok primero). Apagada → qué hay ya en GitHub o Commons.
7. Enviar: "📋 TEMAS GUINEO HH:MM", "💻 Laptop encendida: clips nuevos" o "💻 Laptop apagada: clips de GitHub y Commons", la alerta, y cada tema con emoción, título, 🟢 temprano / ⏳ tardío, por qué funciona, red principal, fuente y hora límite. ⭐ en los 2–3 que Claude haría. Cierre: "¿Cuáles trabajo?".
8. Guardar en `lotes/borradores/AAAA-MM-DD-temas(-HHMM).md` con el estado de la laptop y "Vigilar:". Commit con [skip ci].

## Producción (solo temas aprobados)
1. Leer RECURSOS.md completo. Guion (duración a ~175 palabras por minuto) y 1–2 muestras de portada primero; esperar el OK de Mui.
2. **Clips, en este orden:**
   a. Los que mande Mui en el chat.
   b. Laptop encendida: buzón `claude-descargas\cola\` (modos y detalles en RECURSOS.md). Mostrarle cada clip en el chat.
   c. `git ls-files | grep -E "\.(mp4|webm|mov)$"`: `lotes/videos/`, `lotes/img/*/video/`, `lotes/publicados/`. Mirar el clip antes de usarlo: que sea del jugador, club y partido del que se habla. Un clip de otro partido se rotula como archivo, con fecha.
   d. Wikimedia Commons con la Action "Fotos y videos de Commons" (ver RECURSOS.md): videos y fotos con licencia libre, con crédito.
   e. Dibujos de Cloudflare, gráficos y recreación animada, presentada como recreación.
3. Reel de gol, atajada o jugada sin su clip: recreación animada + clip o foto de archivo, y decirle a Mui en una línea que falta el original. Si la laptop se enciende antes de entregar, bajar el original y ponerlo.
4. Clips de terceros recién bajados: nunca al repo público ni a sus Actions (`lotes/privado/<id>/` y `lotes/privado-<id>.json`, en .git/info/exclude).
5. Revisar el mp4 antes de entregar (portada, escudos, cada clip del club correcto, textos, subtítulos, volumen, audio en estéreo) y entregarlo con los textos de YouTube, Facebook (sirve para Instagram) y TikTok en el mismo mensaje. Laptop encendida: copia en `guineo-reels\`.
6. No publicar ni programar nada sin el OK de Mui. `cookies.txt` de la laptop nunca se lee, copia ni sube. Nada de IA de pago.
