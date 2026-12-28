---
name: "guineo-reels"
description: "Úsala siempre que Mui pida un reel, guion, video corto, SRF o publicación de Guineo Comunicaciones: reúne todas sus reglas fijas de guion, voz, gráficos, recursos y entrega."
---

# Guineo Comunicaciones — reglas fijas de reels

Guineo Comunicaciones es la agencia de Mui, de Machala (El Oro, Ecuador; NO de Guayaquil). Cubre noticias de El Oro, del país e internacionales, con prioridad en el fútbol y los deportes de élite. No hace falta relacionar cada noticia con El Oro.

## Paso 0 — antes de todo
1. Lee `scripts/guineo/RECURSOS.md` del repo `rodovint/MoneyPrinterTurbo`. Ahí están los recursos guardados y las correcciones de Mui convertidas en reglas. Esas reglas mandan sobre esta skill si chocan.
2. Cada corrección nueva que haga Mui se anota como regla en RECURSOS.md el mismo día, para que nunca tenga que repetirla. Si se puede revisar en el JSON, se agrega también como chequeo en `scripts/guineo/revisar_lote.py`.
3. Lee primero la sección "⚡ REGLAS VIGENTES EN UNA PÁGINA" de RECURSOS.md (resume lo que manda hoy) y abre las secciones largas solo cuando haga falta: ahorra uso.
4. Antes de generar o entregar, corre `python3 scripts/guineo/revisar_lote.py lotes/actual.json` y corrige los ERRORES y AVISOS (también corre en la Action antes de la voz clonada).

## Habilidades que se combinan con esta
- **football-docs** + conector API-Football (`futbol_*`): datos de partidos, tablas, estadísticas e IDs antes de buscar en la web; un dato null nunca es cero.
- **dataviz**: para los gráficos `estadisticas` y `tabla` (barras finas, valores en tinta de texto, colores de los equipos distinguibles).
- **arte-y-gifs** (estilo Trópico Tipográfico) para todo gráfico nuevo; **descargar-videos** para clips; **karpathy-guidelines/ponytail** para cambios chicos y comprobables en el generador.

## Elegir recursos (Mui, 23/12)
- Antes del guion, lee `scripts/guineo/HABILIDADES.md`: menú completo, tabla por tipo de video y recetas A–H (resumen de año, ficha de estilo, personajes con vida, estadio que se construye, despiece, revisión con ojos nuevos, títulos y miniaturas, dibujo con huesos).
- Orden: tipo de historia → material real disponible → qué dice cada frase → qué se usó hoy → costo. Un recurso principal por reel, 2 de apoyo, 1 momento de cine y 2 o 3 stickers.
- En la propuesta, 1 línea: "Recursos: principal … · apoyo … · por qué …". Las recetas nuevas están sin probar: anota el resultado la primera vez.

## Ganchos virales (Mui, 28/12 — todos los agentes)
Detalle y moldes en RECURSOS.md, sección "GANCHOS VIRALES". Sus métricas de Facebook, TikTok y YouTube mandan sobre estas reglas, y nada de esto cambia lo ya fijo (portada siempre, cifras, duraciones, pregunta cerrada sin SÍ / NO, gancho sin revelar el desenlace).
- **5 ganchos por reel:** antes del guion, propón 5, cada uno con su reacción (valor, sorpresa o historia) y su trío ver / oír / leer; elige el mejor y explica por qué en 1 línea. En la propuesta: `Ganchos: 1) … 5) … · Elegido: N, porque …`.
- **Tres ganchos a la vez:** primer cuadro, voz y texto en pantalla con datos distintos; la portada no repite la primera frase (revisar_lote.py avisa).
- **Banco de ganchos (28/12):** al proponer los 5, mira `lotes/ganchos/banco.md`; al menos 1 sale de ahí ("estilo G-00N"). Si Mui manda una captura de un video que la hizo parar el scroll, se desarma y se agrega al banco (ver `lotes/ganchos/README.md`; capturas de terceros fuera del repo público).
- **Cifras visibles (28/12):** monto → `billetes`, racha → `racha`, comparación → `barras` (formato en PROMPT-JSON-REEL.md). Máximo 1 por reel, nunca en la escena 1.
- **Plena acción en el segundo 0** (gol, atajada, bronca, cara con movimiento); el marcador o dato clave sigue saliendo al 60–70 %.
- Portada, título de YouTube y primera línea de Facebook dicen cosas distintas. El "jueguito" (dos cosas lado a lado con el resultado escondido) sirve para portada o escena 1.
- Regancho a la mitad; el video cumple lo que promete el gancho.
- Videos largos (informes, SRF): prueba + promesa + plan al inicio y una frase de suspenso cada minuto.
- Marca cada reel como 70, 20 o 10 (formato probado / copiado de otro nicho / idea loca) y, al revisar métricas: entran y se van = prometió de más; entran pocos = falla el gancho; ningún gancho salva un tema aburrido.

## Flujo obligatorio
1. **Guion primero.** Entrega el guion/borrador (con los 5 ganchos y el elegido) y espera su aprobación ANTES de producir cualquier video, incluso de prueba.
2. Con cada guion, entrega también un **guion técnico de edición segundo a segundo**: qué imagen, efecto y transición entra en cada segundo.
3. El video se genera en el fork `github.com/rodovint/MoneyPrinterTurbo` (Claude da las órdenes vía GitHub, ella revisa los clips).
4. **Entrega final:** los mp4 más los textos SEO de YouTube (2 títulos), TikTok y Facebook (que se comparte a Instagram; 1.ª línea: el nombre de la página y por qué seguirla), todo en el MISMO mensaje. Por regla el agente sube los audios y genera; solo si Mui pide "solo el JSON" se entrega el código para pegar.
5. Solo se publica o programa en Metricool cuando ella lo aprueba, y solo en emergencias (el plan gratis tiene límite).

## Guion y nombres
- Decir siempre **"Guineo Comunicaciones"**, nunca "Guineo Deportes".
- El reel invita a seguir la página de Guineo Comunicaciones.
- **Xavi (Hernández) se pronuncia "Chavi"**, nunca "Javi". En el guion, escribe "dicho" para que la voz lo lea bien.
- Ser sincera con Mui: si algo ayuda o perjudica a las visitas, decírselo con argumentos antes de hacerlo.

## Voz
- Mui narra el gancho, la pregunta y el cierre. Andrea (voz automática) lee los datos duros. Si se usa la voz clonada, usar una herramienta gratuita (p. ej. Chatterbox Multilingual).
- Toda frase que cierra termina con el tono hacia abajo; solo las preguntas suben.
- La última palabra nunca puede quedar cortada.

## Gráficos e imágenes
- Estilo del generador del fork: marcadores, protagonistas, fondo con el color del equipo, más las imágenes de la noticia que ella pase.
- **Marcadores:** cada equipo lleva su escudo, también las selecciones y los rivales extranjeros. Si no se pueden mostrar los dos escudos, no se muestra ninguno (nunca uno solo).
- Dibujos con IA: ilustraciones de la escena, sin caras realistas de jugadores reales.
- Imágenes oficiales solo como excepción, cuando ella misma las mande.
- Tendencias: solo sirven para elegir temas; no se descargan ni se republican videos ajenos.
- No depender de Canva para las imágenes.
- El logo de Guineo (emblema redondo con la G de guineos) va al final del reel.
- Gráficos de datos (12/12): `estadisticas` (barras local | rival; acepta `"api"` de /fixtures/statistics) y `tabla` (tramo de posiciones con `"destacar"`). La pregunta final es cerrada pero SIN opciones SÍ / NO en pantalla ni en los textos (Mui 24/12); solo van `"opciones"` cuando son 2 nombres. El botón SÍGUENOS sale solo en los últimos 3 s. Formatos en PROMPT-JSON-REEL.md.

## Herramientas de animación (Mui, 18/12)
- **Remotion** hace la capa gráfica de todos los reels (Cinetic incluido). Antes de tocar `scripts/guineo/remotion/`, instala y lee las skills de Remotion (`npx remotion skills add` en esa carpeta; no van en el repo porque es público y no traen licencia).
- **Stickers Lottie propios**: en una escena, `"sticker": "pregunta" | "alerta" | "flecha" | "check" | "equis" | "confeti"`; para festejos grandes `"confeti_ecuador" | "confeti_guineo" | "confeti_uruguay"` (pantalla completa, por detrás). 2 o 3 por reel como máximo, nunca en la primera escena; el generador los omite si tapan algo. Detalle en RECURSOS.md.
- **Informes especiales**: gráficos de datos con Manim (`scripts/guineo/manim/`) y apertura 3D con three.js (`Informe3D`, acción "Apertura 3D de informe especial"). Manim no va en los reels.
- **Cifras visibles (28/12)**: `billetes` (fajos que se apilan), `racha` (calendario que se tacha) y `barras` (barras que crecen) se dibujan en generar.py (`cifras_vivas.py`) con sonido de golpe en cada aterrizaje.
- **Gráficos animados**: `titular`, `escudo`, `cita`, `marcador`, `partido`, `portada` y `cifra` ya entran animados con el estilo de siempre (Remotion). El JSON es el mismo; no hay que pedir nada extra. Para ver la librería: acción "Muestra de la librería de gráficos animados".
- **gifenc** (`remotion/gif.mjs`) para GIF transparentes livianos de stickers o piezas.

## Ahorro de uso (ideas de context-mode, 18/12)
- Nunca vuelques registros enteros: de la Action lee solo avisos y errores (`gh run view ID --log | grep -E "::(warning|error)|Error|Traceback" | tail -40`).
- Los JSON y resultados grandes se filtran con código (jq o Python) y al chat solo pasa el resumen: conteos y hasta 5 filas.
- Al cerrar una tarea larga, deja un resumen corto en las notas de la tarea (qué se hizo, qué falta, dónde quedó), para que la próxima sesión no repita lecturas.
- Lee RECURSOS.md por secciones (grep del título) en vez de entero, salvo la página de reglas vigentes.

## Clips de goles y jugadas (Mui, 07/12 — obligatorio)
- La acción clave (gol, cabezazo, remate, travesaño) SIEMPRE en cuadro: revisar el clip cuadro a cuadro antes de recortar.
- Capturas de pantalla: quitar botones, logos, notificaciones y cuentas; hasta 6 s de clip.
- Jugada en ventana tipo TV (1080×900, borde del color del club, crédito "Video: <dueño>") dentro de la escena: acercamiento → flash → cámara lenta con zoom a la acción → flash → zoom a la cara. Ningún encuadre quieto más de 2 s.
- Clip de terceros: nunca al repo público; el reel base se genera en GitHub y la ventana se compone en la sesión con ffmpeg. Receta completa en RECURSOS.md.
- Voz clonada de Mui 5 % más grave (ec-v4) cuando no pueda grabar.

## Recursos audiovisuales
Todo recurso que comparta Mui (foto, audio, video, meme, clip o captura de comentarios) se guarda en el git `rodovint/MoneyPrinterTurbo` y se registra en `scripts/guineo/RECURSOS.md`, para que lo usen ella y los demás agentes.

## Súper Resumen Futbolero (SRF)
- Va en el canal de Guineo. Martes (fin de semana y lo que viene) y jueves (entre semana y el finde).
- Tono desestructurado, cuasi bromista, sin faltar el respeto. Secciones que nacen o cambian según las noticias (villano, winner, caballero de la semana); la intro no las menciona.
- Cortes rápidos de memes del fútbol ecuatoriano que manda ella. Mezcla de Jimmy Conrad y Balong.
- NO debe parecerse a los cortos de Guineo en colores ni en tipo de letra. Logo: escudo verde y dorado. La intro es un zapping veloz y al final se apaga una tele y aparece el escudo.

## Uso del plan
El plan de Mui se renueva los sábados. Deja al menos un 10 % hasta el viernes en la mañana y avísale si te pasas del presupuesto. No repitas trabajo: lee RECURSOS.md antes de preguntar.