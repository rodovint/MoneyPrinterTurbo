# Guineo Comunicaciones · recursos visuales del generador de reels

Guía para cualquier chat o agente que arme lotes en `lotes/actual.json`.
El generador es `scripts/guineo/generar.py` (lo corre la Action "Generar reels Guineo Comunicaciones").

## ⚡ REGLAS VIGENTES EN UNA PÁGINA (12/12/2026) — leer esto primero
Resumen de lo que manda HOY (cuando dos secciones de abajo chocan, gana la más nueva; las de abajo quedan como detalle e historia). Antes de generar, corre `python3 scripts/guineo/revisar_lote.py lotes/actual.json`: revisa sola casi todas estas reglas (también corre en la Action).
- **Marca y tono:** "Guineo Comunicaciones" (nunca "Guineo Deportes"). Guineo es de Machala: lo orense se dice y se resalta. Sin rivales metidos sin motivo (Barcelona SC ↔ Emelec). Fuentes vetadas: Pocho Harb y Radio Centro.
- **Duración:** noticias 30–40 s; Guineo Animación y Rebobina 40–45 s.
- **Primer cuadro:** cara reconocible o acción + gancho de 3–5 palabras + la frase más fuerte, sin revelar el desenlace (se revela al 60–70 %). Portada automática SIEMPRE (nunca `"portada": false` salvo que Mui lo pida).
- **Ritmo:** algo cambia cada 2–2,5 s; ningún recurso más de 2 veces ni dos seguidos (generar.py lo corrige solo). Cada corto: 1 dibujo, 1 animación propia, 1 momento de cine y SFX.
- **Nada se tapa (Mui, 13/12):** ningún elemento tapa a otro (textos, tarjetas, hora, opciones, botón, escudos, franja, crédito); lo único que puede quedar debajo es el fondo del video o la imagen. generar.py ya corre la hora y las opciones a un lugar libre; antes de entregar, revisar la hoja de contacto buscando solapes.
- **Cara en la portada (18/12):** con foto de cara, generar.py la centra al 50 % del alto (antes 56 %), para que el subtítulo de la portada (y 1170) no tape boca ni mentón. **Cifra con fichas:** el texto de la cifra en una sola línea (≤ 14 caracteres, ej. "TRIUNFOS EN 25"); si ocupa dos líneas, las fichas no entran y se omiten.
- **Escritura:** frases de noticiero de 9–14 palabras con una coma de respiro y cierre con punto; nada repetido en frases seguidas (apodos de clubes); números en cifras; decimales con coma; nombres extranjeros difíciles escritos en pantalla, no narrados; Xavi → "dicho": "Chavi"; Tri con Andrea → "dicho": "la Trí".
- **Cierre:** última frase o penúltima invita a seguir a Guineo según el tema (cambiar la frase cada vez, nunca a mitad, nunca prometer un tema); pregunta final CERRADA, SIN opciones SÍ / NO en pantalla ni ", sí o no" en la voz (Mui, 20/12 y 24/12): en su lugar, una invitación natural a comentar ligada al tema (ver "Cierre sin botones de SÍ / NO"); solo se muestran A/B cuando son 2 nombres; la última frase enlaza con la primera (bucle). El botón "SÍGUENOS" sale solo.
- **Voz:** por defecto Mui graba (audios numerados; el siguiente es el 100). Con audio grabado NO se pone `"voz": "mui"`. Clon (ec-v5, 5 % más grave, acento costa sur) solo si Mui lo pide o no puede grabar, en tándem con Andrea para los datos.
- **Imágenes:** foto real del protagonista (Commons o de Mui) en el gancho; dibujos de Cloudflare sin caras reales, anatomía revisada; caras nunca tapadas (`"foco"` en png y fotos de perfil); escudos de los dos equipos o de ninguno, del club y país correctos (Barcelona SC = `Barcelonasc.png`, ya automático); todo reel de partido con una alineación (si existe publicada).
- **Clips:** el que Mui pide va sí o sí (máx. 3 s; capturas de pantalla hasta 6 s), estilo Guineo (ventana TV, flash, cámara lenta, zoom a la cara), con crédito, nunca al repo público. Previas con hora de Ecuador.
- **Datos:** primero el conector API-Football (`futbol_*`) y la habilidad football-docs; gráficos nuevos `estadisticas` y `tabla` (ver abajo). Toda cifra con fuente.
- **Remotion (Mui, 13/12):** herramientas de Remotion en TODOS los reels de Guineo (noticias, alertas, SRF, legionarios, Rebobina y Animación), no solo en Animación: capa gráfica animada encima del video de siempre (ver sección "Remotion en todos los reels").
- **Mejoras nuevas en TODOS los videos (Mui, 18/12: "todos los agentes deben tomar estas mejoras"):** noticias, alertas, SRF, Animación, Rebobina, informes y personajes usan lo último incorporado: capa Remotion + movimiento de Cinetic; `"resaltar"` (palabra clave subrayada y en color) en al menos la mitad de las escenas; 2–3 stickers Lottie por reel (`"sticker"`: alerta, pregunta, flecha, check, equis, confeti; nunca en la escena 1); confeti de festejo en títulos o récords; skills de Remotion instaladas antes de tocar `scripts/guineo/remotion/`; y en la entrega UN SOLO mp4: el completo, el que se sube (Mui 20/12: ya no se manda la versión liviana para celular). Detalle en "Herramientas nuevas de animación" (abajo). Donde el motor todavía no los tiene (animar.py, srf_episodio.py, motores de personajes), el agente los agrega o avisa a Mui. revisar_lote.py avisa si faltan.
- **Elegir recursos (Mui, 23/12 — todos los agentes):** antes de escribir el guion, leer `scripts/guineo/HABILIDADES.md`: menú de habilidades y recursos, tabla por tipo de video y recetas nuevas (resumen de año, ficha de estilo, estadio que se construye, despiece, revisión con ojos nuevos, títulos). Un recurso principal por reel; en la propuesta, 1 línea con qué se eligió y por qué.
- **Goles recreados en 3D (Mui, 24/12 — todos los agentes: noticias, SRF, Rebobina, Animación e informes):** gol antiguo o jugada sin clip → recreación con `scripts/guineo/animacion/mundo3d` (LEEME.md, plantilla `historias/mena-2014.js`). Orden: 1) ver la jugada real en video y leer una crónica (quién recupera, quién pasa, con qué pie, a qué palo, dorsales, uniformes); lo que no se sepa no se inventa. 2) Ambiente del partido: gente del local en mayoría y un sector de la visita; si se jugó sin visitantes, no se ponen. 3) Acabado de cine encendido (césped, foco, luces), caras y vallas legibles. 4) Rótulo RECREACIÓN siempre. 5) Mui ve los cuadros antes de grabar. 6) Se graba en GitHub con la Action `mundo3d.yml` (sin laptop). Se usa de 3 a 6 s dentro del reel, o como historia completa si el reel ES ese gol. Los agentes pueden crear archivos en `mundo3d/historias/`. No va en noticias que ya tienen clip.
- **Entrega:** el agente sube audios y genera (salvo que Mui pida "solo el JSON"), revisa la hoja de contacto y entrega mp4 + textos SEO de YouTube (2 títulos), TikTok y Facebook→Instagram (1.ª línea: la página y por qué seguirla) en el MISMO mensaje. Metricool solo lo que Mui nombra.

## Reglas fijas (vienen del doc "Guineo Comunicaciones — Recursos y habilidades para videos")
- **Marca**: siempre "Guineo Comunicaciones" (cabecera, cierre, voz y textos). Nunca "Guineo Deportes".
- **Voz** (decidido por Mui el 15/11): la **voz clonada de Mui** para el gancho, la emoción, la pregunta y el cierre, y **Andrea** (Edge TTS es-EC-AndreaNeural) para los datos duros.
  - `"voz": "mui"`: la genera la Action con Chatterbox Multilingual (MIT, gratis) a partir de `scripts/guineo/voz/mui-ref.wav` (14 s limpios de Mui). Tarda ~40 s por frase; usar 2–3 frases por reel.
  - `"voz": "andrea"` (o `"luis"`): Edge TTS. Si una palabra suena mal, pon en `"dicho"` cómo se pronuncia ("Cies") y deja `"texto"` para el subtítulo.
  - Escenas sin `"voz"`: salen de una grabación real de Mui (`"audio": "audio/NN"`), cortada por pausas y limpiada sola. Solo si Mui manda audios.
  - Si la voz clonada falla, esa frase sale con Andrea (aviso en el log).
  - **Pronunciación obligatoria (corrección de Mui, 17/11)**: toda frase que nombre a **Xavi** (Xavi Hernández) lleva `"dicho"` con **"Chavi"** (Andrea y el clon lo leen "Javi", y está mal). Revisa siempre los nombres extranjeros con X, J, Ll, W, etc. y ponles `"dicho"` antes de generar.
  - **Entonación (regla de Mui, 17/11):** toda frase que cierra (afirmación o exclamación) debe terminar con el **tono hacia abajo**; solo las preguntas suben. `voz_clon.py` hace hasta 6 tomas y descarta las que no bajan al final. Escribe las frases para que cierren con punto (no con "!" ni puntos suspensivos).
  - **Final completo:** la última palabra no se puede cortar (ej. "la vuelta al mundo"). Si en la hoja de contacto o al escuchar se nota cortada, regenera esa frase.
  - Revisa siempre que el final de cada frase clonada se escuche entero y bajando antes de mandar el video a Mui.
  - **Voz clonada más natural (Mui, 28/11: "por momentos se corta de forma antinatural"):** nueva referencia `voz/mui-ref.wav` = 16,6 s de su narración de Rattín (la grabación más limpia; la anterior quedó en `voz/mui-ref-ronaldinho.wav`). Chatterbox con `cfg_weight` 0,35 (ritmo más pausado), `exaggeration` 0,5 y `temperature` 0,7; el recorte del final ya no come las sílabas suaves (umbral −24 dB, 0,25 s de aire, fundido de 0,15 s) y se descarta la toma que termina con la voz todavía fuerte (palabra cortada). En generar.py el recorte de silencios pasó de −38 a −50 dB. Si vuelve a sonar cortada, probar otra referencia de sus audios antes de tocar el modelo.
  - **Voz clonada con viveza (Mui, 28/11, tras el reel de Palmeiras): "parece de alguien adormitado; más viveza, más energía, mejor dicción, no tanto acento español".** La referencia de Rattín (narración lenta y grave) daba voz dormida: la referencia es ahora `voz/mui-ref.wav` = 15,8 s de `lotes/audio/bsc-quito.m4a` sin pausas largas (tono más alto y variado, 7 sílabas/s). Chatterbox: `exaggeration` 0,7, `cfg_weight` 0,6 (más pegado a su voz y acento ecuatoriano, mejor articulación), `temperature` 0,75; se descartan las tomas planas. Para elegir una referencia, usar sus grabaciones más enérgicas de noticia, nunca las de narración pausada.
  - **Seseo automático (Mui, 28/11):** voz_clon.py le pasa a Chatterbox el texto con c/z cambiadas a s ("cero" → "sero", "Zubeldía" → "Subeldía") para que no pronuncie la zeta de España. Ya no hace falta poner "dicho" solo por eso.
  - **Velocidad y volumen de la voz real de Mui (correcciones de Mui, 15/11):** si en su grabación hay palabras que no se entienden por la rapidez, bájala a 0,9 con `atempo=0.9` (no cambia el tono; no bajar de 0,85; si una palabra sigue sin entenderse, pedirle que regrabe solo esa frase). Su voz va unos 3 dB por encima de Andrea, con un poco de presencia (EQ +3 dB en 3 kHz y compresor suave), para que no se oiga más baja.
- **Primer fotograma**: cara o acción + el texto del gancho, sin fundido (el generador ya pone el texto desde el fotograma 0). La primera frase dice quién hizo qué.
- **Duración**: 25–35 s (5–7 frases cortas). El generador avisa si pasa de 36 s.
- **Las noticias institucionales se cuentan a través de una persona.**
- **Fotos de personas (regla de Mui, 18/11, reemplaza la anterior):** cada reel lleva **fotos reales del protagonista** de la noticia (jugador, DT, figura), no solo dibujos de Cloudflare. Fuente: Wikimedia Commons con licencia libre (CC-BY, CC-BY-SA, CC0 o PD) vía `"foto_commons"` (pone el crédito solo), o fotos que mande Mui. Antes de proponer el guion, busca en Commons la foto de cada protagonista y anota el nombre exacto del archivo en el borrador. **Si no encuentras una foto libre de algún protagonista, avísale a Mui en el mensaje de aprobación (antes de generar) y pídesela.** Nunca fotos de medios, agencias, clubes o transmisiones descargadas por el agente. Estadios y lugares: también Commons.
- **Mezcla de recursos (regla de Mui, 18/11):** usa todos los recursos, no solo dibujos: foto real del protagonista (gancho y escena clave), escudos, gráficos, jugadas `tv`/`retro`, fotos de Commons de estadios, y 1 dibujo de Cloudflare como apoyo (ambiente, objetos).
- **Nada de fotos ni videos de medios, agencias o transmisiones** salvo lo que Mui mande y apruebe (ver regla 4 de "Lecciones de las métricas").
- Mui aprueba los guiones antes de producir y los videos antes de publicar.
- **Datos de terceros:** citar la fuente original y quién lo difundió, en el cierre, la franja y la descripción (ej. "Datos: CIES Football Observatory · Impect · Vía @DanielNavasV"). Una cifra sin fuente oficial se dice con cuidado ("según las cuentas de su carrera"), nunca como récord oficial.
- **Clips que manda Mui:** recortar a vertical quitando el botón flotante del iPhone, el contador de espectadores, el marcador del canal y su logo.
- **Las correcciones de Mui son permanentes**: cuando corrija algo (pronunciación, escudos, estilo), anótalo aquí como regla en el mismo commit del arreglo, para que ningún agente lo repita. Antes de generar, repasa esta lista de reglas contra el JSON.

## Efectos automáticos del generador (guineo_fx)
- Transición de entrada en cada escena (barrido amarillo, zoom, glitch, destello), whoosh en cada corte.
- **Franja de noticiero** con el logo y texto corrido: `"franja": ["DATO 1", "DATO 2"]` a nivel de reel (si falta, usa título y etiqueta). No sale en el cierre.
- **Números animados** en las escenas `cifra` (cuentan hacia arriba o rebotan). `"animar": false` en la escena para dejarlo fijo.
- Por escena: `"destello": true` (flash + golpe de bajo en el momento clave), `"suspenso": true` (latido), `"hinchada": true` (hinchada de fondo), `"tono": "recuerdo" | "urgente" | "celebracion"`, `"transicion": "barrido" | "zoom" | "glitch" | "flash" | "rota"`.
- **Música** coral de fondo al 15% (`"musica": false` en el reel para quitarla, `"volumen_musica": 0.1`). Master a −14 LUFS.
- **Cierre** con el logo redondo de Guineo Comunicaciones.
- La Action sube al Release, además del mp4: `contacto-NN.jpg` (hoja de 12 fotogramas para revisar textos, cortes y superposiciones ANTES de mandar el video a Mui) y `portada-NN.jpg` (portada para Metricool, `videoThumbnailUrl`).

## Dibujos automáticos (Cloudflare, ya configurado)
- Escribe `lotes/dibujos/<reel>.json` (formato de `lotes/dibujos/espana-inglaterra.json`: referencia de estilo `scripts/guineo/ref/estilo1.jpg`, 3–4 escenas, prompts en inglés) y haz push: la Action "Dibujos" solo dibuja los JSON nuevos y los publica en un Release `dibujos-...` como `<reel>-<id>.png`.
- Bájalos a `lotes/img/` y úsalos como `"foto": "img/<archivo>.png"` con `"movimiento"`. Revísalos antes (Read): si algo sale mal (p. ej. balón de fútbol americano), corrige el prompt y repite solo ese.
- **Regla de Mui**: ilustraciones de la escena (estadio, hinchas de espaldas, balón, camisetas lisas, objetos), **nunca caras realistas de jugadores reales**, sin escudos, logos ni texto. Cupo gratis: 10.000 neuronas al día, que alcanzan para unos 8 dibujos con "9b" (se renueva a las 19:00 de Ecuador). Repártelo: 2–3 dibujos por reel y solo en los reels más importantes. Si la Action dice que se acabó el cupo, ese reel va con fondos de Pixabay o foto_commons.
- En la descripción: "Ilustraciones generadas con IA".

## Escudos de los equipos
- **Escudos desde Commons (Mui, 28/11):** si falta el escudo, el generador lo baja de Wikimedia Commons con `ESCUDO_COMMONS` en generar.py (ya están palmeiras y estudiantes); para un club nuevo, busca el nombre exacto del archivo en Commons (o en la web) y agrégalo ahí. Nunca dejar una tarjeta sin escudos por no buscarlos.
- **Videos de YouTube:** se bajan con la habilidad descargar-videos (buzón de la laptop de Mui). Solo funciona cuando el chat está conectado a la laptop (app de escritorio con Descargas conectada); los chats abiertos por la tarea programada en la nube no lo están.
- Paletas nuevas (28/11): `palmeiras` (verde #006437 y blanco) y `estudiantes` (rojo #C8102E y blanco).
- **Escudos de ligas completas (Mui, 05/12):** ya están en `lotes/img/escudos/` todos los de la LigaPro Serie A (Ecuador), la Primera División argentina y la Premier League, con el nombre en slug que busca el generador (ej. `liga-de-quito`, `independiente-del-valle`, `universidad-catolica`, `deportivo-cuenca`, `guayaquil-city`, `leones-del-norte`, `river-plate`, `newells-old-boys`, `rosario-central`, `manchester-united`, `aston-villa`, `nottingham-forest`). También quedan los nombres cortos de antes (liga, idv, catolica, cuenca, mushuc). Variantes: `boca-2026`, `estudiantes-alt`, `racing-alt`, `independiente-alt`. Si el nombre del equipo en el JSON no coincide con el archivo, pon `"escudo": "img/escudos/<archivo>.png"`. Ojo: el escudo de Mushuc Runa que venía en el zip era un genérico, se dejó el anterior.
- **Más escudos (Mui, 05/12, segundo lote):** Brasileirão (flamengo, palmeiras, sao-paulo, vasco-da-gama, athletico-paranaense, bragantino…), Serie A de Italia (napoli, inter-de-milan/inter, ac-milan/milan, juventus, roma…), LaLiga (real-madrid, **fc-barcelona** — `barcelona.png` es Barcelona SC de Ecuador —, atletico-madrid, real-betis, athletic-club…), Eredivisie (ajax, psv, feyenoord…), confederaciones (fifa, conmebol, concacaf, uefa, caf, afc, ofc) y unas 90 selecciones por su nombre en español sin tildes (ecuador, estados-unidos/usa, paises-bajos/holanda, corea-del-sur, costa-de-marfil, cabo-verde…). En las selecciones del Mundial 2026 se usó la versión nueva (Argentina con 3 estrellas); `argentina-alt` y `napoli-alt` son variantes.
- Dinamarca (05/12): `midtjylland`, `silkeborg`.
- **Sparta (Mui, 06/12):** Sparta Praga (República Checa, la "S" negra) = `sparta-praga.png`; Sparta Rotterdam (Holanda) = `sparta-rotterdam.png`. Ya no existe `sparta.png`. Con nombres repetidos en varios países (Sparta, Barcelona, Racing, Independiente, Arsenal…) revisa SIEMPRE que el escudo sea del país del club antes de usarlo.
- Están en `lotes/img/escudos/<club>.png` (barcelona, catolica, idv, liga, tecnico, macara, orense, mushuc, aucas, cuenca, manta, delfin, fef). Se usan con `"escudo": "img/escudos/<club>.png"` en cada equipo de `partido`/`marcador`, o con el gráfico `{"tipo": "escudo", "escudo": ..., "sobre": ..., "texto": ...}`.
- Si falta un club: TheSportsDB (`searchteams.php?t=<club>`, campo strBadge) o Wikimedia Commons, bajados desde una Action (este entorno no llega a esas webs).
- Una agenda de fecha va con una tarjeta `partido` por cada partido (todos los partidos, todos con escudo), no en texto chico.
- **Regla permanente (Mui, 17/11): TODO equipo en `partido` o `marcador` lleva escudo, también las selecciones y los rivales extranjeros.** El generador lo busca solo: si el equipo no trae `"escudo"`, usa `img/escudos/<nombre-sin-tildes>.png` (ej. `bolivia.png`, `paises-bajos.png`) y, si ese archivo no existe, lo baja de TheSportsDB durante la Action (`bajar_escudo` en generar.py; nombres en español mapeados en `ESCUDO_EN`). Revisa en la hoja de contacto que salga el escudo correcto; si no salió, súbelo a `lotes/img/escudos/` antes de mandar el video a Mui. **Si falta el escudo de cualquiera de los equipos, la tarjeta sale SIN NINGÚN escudo** (regla de Mui del 17/11, ya está en el generador: `todos_con_escudo`); nunca uno sí y el otro no. TheSportsDB bloquea las descargas automáticas (403): si falta un escudo, pídele a Mui la imagen ANTES de generar, quítale el fondo y guárdala en `lotes/img/escudos/<nombre>.png`. Ya hay: bolivia, boca, atletico-mineiro, lanus.

## Créditos (van en la descripción de YouTube)
- Música: "Epic Celestial Choir 2" – Megis (CC BY), Internet Archive.
- Hinchada: "Football-crowd-Cheer+Jeers" – paulw2k vía Freesound (CC BY 4.0).
- Ver `scripts/guineo/audio/LICENSES.csv`.

## Lecciones de las métricas (revisión de Mui, 17/11) — aplicar en TODA producción
Datos: YouTube 13,6 k vistas y +22 suscriptores en 28 días, pero el **61 % desliza** sin quedarse; 13 % de las vistas viene del buscador (casi todo "ravenna vs forli"). Instagram: reels nuevos 100–175 vistas (el mejor histórico 5.770). TikTok: normal 500–900, pero algunos subidos por API quedaron en 6–9.
1. **El primer segundo decide si el usuario se queda (regla de Mui, 18/11).** En el fotograma 0 tienen que estar a la vez: la **foto real del protagonista** (cara reconocible), el **gancho de 3–5 palabras en grande** y la **primera frase fuerte** (quién hizo qué, sin introducción). Si no hay foto del protagonista, pídesela a Mui antes de generar; el dibujo de Cloudflare no va en el gancho si hay foto real. Nada de portadas solo de texto, cifras sueltas o fondo plano ("¡TITULAR!", "0", "3.321 días", pantalla roja de "Última hora" rindieron menos). Los mejores: Ronaldinho, Klopp vs. Xavi, Morales cara a cara.
2. **Temas que ganan:** figuras famosas (Ronaldinho, Messi) y ecuatorianos con un logro concreto (Jordy Caicedo, Enner Valencia, IDV, Alonso Reyes, Pacho), contados como historia. Lo institucional (horarios, aniversarios sin título) rinde poco: contarlo a través de una persona o dejarlo fuera.
3. **Partidos "X vs Y" del día** con el nombre exacto que la gente busca en el título de YouTube (ej. "Ravenna vs Forlì"), publicados mientras se busca.
4. **Imágenes oficiales o de transmisiones (decisión de Mui, 17/11): solo como excepción y solo si Mui las manda ella misma** y dice que las usa. El agente NUNCA las busca ni las descarga. Reglas: máximo 2–3 s por video, solo para ilustrar el momento clave (el resto con pizarra, pixel, retro o tv), sin el audio original, crédito en pantalla y en la descripción ("Imágenes: <fuente>"), y preferir las publicadas por el propio club o federación en sus redes. Avisar a Mui en el mensaje de entrega que ese video lleva material de terceros (puede recibir reclamo de derechos o quedar sin monetizar). Alternativa sin riesgo en TikTok, Instagram y YouTube: usar las funciones de la propia app (Dúo/Stitch, Remix) sobre el video oficial.
5. **Cierres con tono hacia abajo** y última palabra completa (ver Voz).

## Publicación manual (mientras Metricool esté en su límite; después, Metricool solo para emergencias)
El agente entrega cada mp4 + un archivo textos-*.txt con los textos por red y la hora sugerida. Al final del txt agrega SIEMPRE esta lista para Mui:
- **TikTok:** subir desde la app; agregar un sonido en tendencia a volumen muy bajo (5–10 %) bajo la voz; si un video queda con menos de 50 vistas en 2 h, revisar si está "en revisión" o con alcance limitado.
- **Instagram:** subir desde la app como Reel; compartirlo en Historias; invitar como colaborador a una página de hinchas o local de El Oro cuando aplique; poner el "Primer comentario".
- **YouTube:** título con el término exacto que se busca; responder los comentarios en la primera hora (ej. "¿Pero y Emelec?").
- **Las 3 redes:** responder comentarios la primera hora; no publicar dos videos con menos de 60 min de diferencia.

## Publicación (SEO por red: textos para Metricool o para publicar a mano)
- Un post por red (no uno compartido), cada uno con su texto:
  - **YouTube Short**: título con nombres completos ("Independiente del Valle", no "IDV") + el hecho + lo que la gente busca + #Shorts (máx. 90). Descripción: la historia en 3–4 frases con nombres y cifras, la pregunta, "Suscríbete a Guineo Comunicaciones", fuentes, créditos de música/sonido y 10–12 hashtags. Sin primer comentario automático.
  - **Instagram Reel**: gancho en MAYÚSCULAS con emoji, 2–3 líneas, pregunta, créditos y hashtags + #Reels. `firstCommentText` con una pregunta de sí/no o de elegir.
  - **TikTok**: 1–2 líneas, pregunta y hashtags + #fyp.
  - Portada: `videoThumbnailUrl` = portada-NN.jpg del Release.
- Horarios: previa de un partido → YouTube unas 3 h antes (para que se indexe) e Instagram/TikTok en el pico del feed antes del evento; el resto con getBestTimeToPostByNetwork, separados 40 min.

## Fondos e imágenes (por escena)
| Recurso | Campo | Notas |
|---|---|---|
| Foto libre de Wikimedia Commons | `"foto_commons": "Nombre del archivo.jpg"` | Solo licencias CC-BY / CC0 / PD; pone el crédito solo. |
| Foto de una categoría de Commons (28/11) | `"foto_commons_categoria": "Darío Benedetto"`, `"foto_n": 0` | Cuando no se ve el nombre exacto del archivo desde el chat: la Action elige la foto n de la categoría y revisa la licencia. Revisar en la hoja de contacto que sea la persona correcta. |
| Foto o dibujo propio | `"foto": "img/archivo.png"` | Ruta relativa a `lotes/`. Fotos que pase Mui o dibujos de Cloudflare. |
| Movimiento de la foto | `"movimiento": "zoom_in"` | `zoom_in` (defecto), `zoom_out`, `paneo_izq`, `paneo_der`, `subir`, `bajar`, `quieto`. |
| Video propio (grabado por Mui o su equipo) | `"video": "videos/clip.mp4"`, `"video_inicio": 3.5` | Se recorta a vertical y se silencia (manda la voz). |
| Fondo de Pixabay | (automático) | Si la escena no tiene foto ni video, usa clips de fútbol teñidos con el color del equipo. |

Si la escena **no lleva `grafico`** (o `"tipo": "ninguno"`), la foto/dibujo/video se ve con brillo completo; ideal para dibujos.

## Gráficos estáticos
- (28/11) Las citas largas se achican solas para no montarse sobre el autor (antes la frase de Benedetto tapaba la firma).
`titular`, `cifra`, `marcador`, `cita`, `duo`, `partido`, `protagonista`, `cierre` (ver ejemplos en `lotes/actual.json`).

## Gráficos animados (jugadas) — `scripts/guineo/pizarra.py`
- `"tipo": "pizarra"`: pizarra táctica con tiza, jugadores con dorsal, flechas de pase/conducción/tiro.
- `"tipo": "pixel"`: la misma jugada recreada estilo videojuego retro (sello de Guineo).

```json
{"tipo": "pizarra", "titulo": "ASÍ FUE EL 1-0",
 "local": {"nombre": "ORENSE", "color": "#1E8A4C"}, "rival": {"nombre": "EMELEC", "color": "#0B4EA2"},
 "jugadores": [{"id": "7", "equipo": "local", "x": 15, "y": 55},
               {"id": "9", "equipo": "local", "x": 50, "y": 50},
               {"id": "4", "equipo": "rival", "x": 45, "y": 30},
               {"id": "1", "equipo": "rival", "x": 50, "y": 4, "arquero": true}],
 "balon": "7",
 "pasos": [{"mover": {"7": [22, 35]}, "balon": [22, 35], "flecha": "conduccion", "texto": "CONDUCE"},
           {"mover": {"9": [55, 18]}, "balon": [55, 18], "flecha": "pase", "texto": "CENTRO"},
           {"balon": [46, -2], "flecha": "tiro", "gol": true, "texto": "REMATE CRUZADO"}]}
```
- **Regla de Mui (15/11/2026): las jugadas se grafican SIEMPRE con `retro` o `tv` (el "3D"), con el estadio lleno.** Al proponer el guion, ofrece los dos y Mui elige; si no dice nada, usa `tv`. `pizarra` y `pixel` quedan solo para lotes viejos.
- **Estilos de jugada** (`scripts/guineo/jugadas.py`), mismo formato, con `"tipo": "retro"` o `"tipo": "tv"`:
  - `retro`: videojuego de 16 bits en perspectiva de transmisión, tribuna animada, sprites que corren, balón que se eleva, marcador de consola y ¡GOL! pixelado con confeti.
  - `tv`: gráfico táctico de transmisión, líneas con brillo, fichas con anillo, pases en curva que se dibujan solos, estela del balón.
  - Extras opcionales: `"nombre"` y `"destacado": true` en un jugador (etiqueta y pulso), `"curva"` en un paso, y `"marcador": {"local": "RAV", "rival": "FOR", "antes": [0, 0], "despues": [1, 0], "minuto": "35'"}`. La cámara se acerca sola a la zona de la jugada.
  - **Estadio lleno** (siempre): tribunas detrás del arco y a los lados con hinchas en los colores del local (`"color2"` en `local` para el segundo color), vallas lisas, reflectores, banderas que flamean, flashes y la hinchada que salta (y festeja con el gol). `"ambiente": "lleno"` (por defecto) agrega bengalas con humo; `"ambiente": "normal"` las quita. `"pancarta": "RG10"` pone un cartel en la tribuna lateral (solo textos verificados).
Coordenadas 0–100: `x` izquierda→derecha, `y` desde la línea de gol (0, arriba) hasta la mitad de cancha (100). `y < 0` es dentro del arco. Los pasos se reparten a lo largo de la frase narrada. Describir la jugada solo con lo que cuentan las crónicas verificadas; si no se sabe cómo fue, no inventarla.

## Dibujos con Cloudflare Workers AI
- Action "Dibujos (Cloudflare Workers AI)" + `scripts/guineo/dibujar.py` (FLUX.2 klein). Necesita los secretos `CF_ACCOUNT_ID` y `CF_API_TOKEN`.
- Se pide con un JSON en `lotes/dibujos/<nombre>.json` (referencias de cara y estilo en `scripts/guineo/ref/`). El resultado queda en la rama `dibujos-out`, carpeta `<nombre>/<id>.png`.
- Para usarlos: copiar los PNG a `lotes/img/` y ponerlos como `"foto"` con un `"movimiento"`.

## Pendiente / ideas
- **Escena animada corta (idea de Mui, 18/11; se prueba el sábado 21 con el Súper Resumen, NO usar antes):** recurso extra para los reels de Guineo basado en la habilidad claude-animated-shorts (github.com/mromidev/claude-animated-shorts, MIT; three.js + Remotion, personajes 2D en mundo 3D). Regla: **máximo 5 s por reel**, recreando el momento que se está contando, combinada con los recursos de siempre (gráficos, escudos, dibujos, pizarra). Solo 1 por reel y solo en los reels 🔥 más importantes, para no gastar uso. Reutilizar escenarios y personajes genéricos ya hechos (estadio, hinchas, arquero, delantero) en vez de crear todo de cero. Sin caras realistas de jugadores reales ni escudos dentro de la animación.
- Recreación 3D de jugadas con la animación de El Profe (otro repo): aún no conectada.

## Guion de edición con cada guion (Mui, 21/11)
- Con CADA guion que se manda a Mui para aprobar va también su GUION DE EDICIÓN, segundo a segundo, para que ella vea el video antes de producirlo. Una línea por escena con este formato:
  `0:00–0:03 · VISUAL: foto Commons de Enner (zoom in) · TEXTO: "¡ENNER LO HIZO!" · EFECTO: destello + flash de entrada · VOZ: Mui (gancho)`
- Debe decir en qué segundo entra cada imagen (foto Commons, escudo, gráfico, dibujo, pizarra), cada efecto (destello, hinchada, suspenso, zoom, glitch), cada transición entre escenas (flash, barrido, zoom, glitch, rota), los textos/franja en pantalla y quién dice cada frase (Mui o Andrea).
- Los segundos se estiman a ~2,6 palabras por segundo hasta que llegue el audio; con el audio de Mui se ajustan con los tiempos reales (inicio/fin) y, si cambian mucho, se avisa.
- Va en el mismo mensaje de aprobación (debajo del guion) y en el .md del borrador.

## Colores de las súper imposiciones según el club (Mui, 22/11)
- Si la noticia es de UN club en particular, el reel se ambienta con SUS colores (cajas, letras de las cajas, franja y barra de progreso): en el JSON del reel pon `"club": "emelec"` (nombres en PALETAS de scripts/guineo/generar.py: emelec, barcelona, liga, idv, aucas, el nacional, deportivo cuenca, macara, delfin, orense, universidad catolica, mushuc runa, tecnico universitario, libertad, manta, vinotinto, ecuador, boca, atletico mineiro, real madrid, fc barcelona, argentina, brasil). Nunca un reel de Emelec con amarillo y negro (son los de Barcelona) ni al revés.
- Club que no está en la lista: `"paleta": {"fondo": "#RRGGBB", "texto": "#RRGGBB"}` con sus dos colores principales (y agrégalo a PALETAS).
- Noticia sin club (mundo, Tri en general, varios equipos, otros deportes): sin "club" ni "paleta"; el generador intercala los colores oficiales de Guineo: amarillo (reels impares) y verde guineo joven (reels pares).
- Si la noticia enfrenta a dos clubes, usa los del protagonista de la noticia (el que ganó o del que se habla); si es una previa neutral, colores de Guineo.

## Recursos audiovisuales compartidos por Mui (regla, 22/11)
- Toda foto, audio o video que comparta Mui se guarda en el git y se registra aquí, para que lo usen ella y los demás agentes.
- `recursos/clips-comentarios/` — canal de clips virales + comentarios: 8 memes recortados (knuckles, audífonos, bailarín, grito/Vegeta, perro, ete Sech, Pepe el pollo en pantalla verde, primitos), 2 clips (Malambo, fuegos artificiales en Bolivia), tarjetas de comentarios, videos finales y el script `build.py`. Detalle en su README.md.
## Personajes del entorno del deporte (Mui, 22/11)
- Además de jugadores y equipos, los agentes vigilan a periodistas deportivos, directivos y presidentes de clubes, dirigentes, árbitros, padres o familiares de jugadores, hinchas e influencers del fútbol. Si una frase, pelea, publicación o video de alguno genera interacciones y sube rápido como tendencia, entra como posible noticia o reel (marcado con 🗣️).
- Se verifica qué dijo o hizo en una fuente fiable (nunca frases sin confirmar). No se descarga su video o publicación: se cuenta con gráfico "cita", foto_commons si es figura pública con foto libre, o dibujo sin cara realista.
- Con personas privadas (hinchas, padres): respeto, sin burlas, sin datos personales y sin exponer a menores; si es delicado, Mui decide antes.

## Retención de Shorts (métricas de YouTube 22/11 · Mui aprobó probar)
Diagnóstico: 39–53 % "se quedaron" (hay que pasar de 60 % para salir del rango 550–980 vistas); caída fuerte entre 0:04 y 0:10; caída de golpe en el cierre "Comenta y síguenos". Desde el 23/11:
1. DURACIÓN 20–25 s, 4–5 frases (reemplaza la regla anterior de 25–35 s y 5–7 frases).
2. FOTOGRAMA 0 CON MOVIMIENTO: foto del protagonista con zoom ya en marcha y la frase más fuerte sonando desde el primer cuadro. Nunca un cartel de título solo de texto. La portada se elige aparte.
3. DEL SEGUNDO 3 AL 10: un cambio visual cada ~2 s (escenas cortas, zoom, cifra que salta, escudo) para frenar la caída.
4. SIN CIERRE "Comenta y síguenos": se elimina esa frase y la escena de cierre al final. La pregunta al hincha va a MITAD del video, pegada a una invitación de ~3 s con algo concreto (ej.: "¿Para ti fue penal? Te leo, y si quieres el fútbol ecuatoriano contado así, sigue a Guineo."). La ÚLTIMA frase debe enlazar con la primera para que el video se repita en bucle.
5. PRUEBA DE VOZ (lote del 23/11 y siguientes hasta tener datos): la mitad de los reels con TODAS las frases grabadas por Mui (sin Andrea) y la otra mitad con Andrea en los datos. Marca cada reel en el borrador con "Prueba voz: Mui" o "Prueba voz: Mui+Andrea" y repítelo en textos-*.txt para comparar después.
6. PRIORIDAD a "X vs Y" con el RESULTADO en el título, publicado lo antes posible después del partido (formato del mejor video: Ecuador vs Uganda 0-0, 1,1 K y 53 %).
7. INVITAR AL CANAL sin cortar el video: el generador pone siempre "@GUINEOCOMUNICACIONES" en la franja; en textos-*.txt agrega por video: "Comentario fijado:" (la pregunta + invitación a seguir el canal) y "Video relacionado sugerido:" (un video previo de Guineo del mismo tema o equipo, para enlazarlo en YouTube) y, cuando se pueda, series ("Parte 1 de 2", "mañana te cuento…").

## Gancho sin revelar la noticia (Mui, 22/11) — TIENE PRIORIDAD sobre "la primera frase dice quién hizo qué"
- SIEMPRE gancho, pero NUNCA se revela toda la noticia al inicio, sea partido, suceso, frase polémica o desenlace de un meme: se dice DE QUÉ trata y QUIÉN está, no CÓMO termina. Algo sutil que abra una pregunta o una tensión para que se queden hasta el final.
- La primera frase presenta al protagonista y la tensión ("Barcelona se jugaba la Libertadores… y todo se definió en un minuto."), no el resultado ("Barcelona ganó 1-0 y va a la Libertadores").
- El dato clave (marcador, gol, récord, la frase exacta, el remate del meme) se revela entre el 60 % y el 70 % del video; después solo queda el remate que enlaza con el inicio (bucle).
- Textos en pantalla, franja y gráficos tampoco lo adelantan: el marcador/cifra/cita aparece recién en la escena de la revelación.
- Títulos: nombres y "X vs Y" para la búsqueda, con el desenlace como intriga ("Barcelona SC vs Universidad Católica: lo que pasó en el minuto 89"). Solo va el marcador en el título si el resultado mismo ES lo que la gente busca (final de torneo, resultado de la Tri); aun así el video lo revela tarde. La portada tampoco lo revela.

## Fórmula del título: SEO + gancho (Mui, 22/11)
Título = [LO QUE LA GENTE BUSCA] + [GANCHO QUE NO REVELA] + #Shorts
- Primero la palabra clave, dentro de los primeros ~40 caracteres (lo que se ve en el celular): nombres completos ("Enner Valencia", "Barcelona SC vs Universidad Católica"), el torneo o el evento, y si existen, las búsquedas en alza de explore-ultimo.json tal cual.
- Después el gancho: intriga concreta sin revelar el desenlace (minuto, gesto, frase, decisión, "lo que nadie vio", "la reacción de…", "por qué…"). Debe ser verdad: nada de clickbait falso que el video no cumpla.
- Máximo 70 caracteres antes de #Shorts; sin MAYÚSCULAS completas; 1 emoji como máximo (al final del gancho).
- Ejemplos: "Barcelona SC vs Universidad Católica: lo que pasó en el minuto 89 ⏱️ #Shorts" · "Enner Valencia en la final de la Sudamericana: su reacción lo dijo todo #Shorts" · "Ecuador vs Uganda: el detalle que nadie vio en el 0-0 #Shorts".
- En el txt de publicación, proponer 2 títulos por video (A y B) para que Mui elija o pruebe.

## Los cuatro grandes en los titulares del SRF (Mui, 23/11)
- En los titulares del Súper Resumen Futbolero va SIEMPRE algo de Barcelona SC, Emelec, Liga de Quito e IDV, sin revelar el desenlace (regla del gancho). Ver scripts/guineo/SRF.md.

## Formatos de conexión: historias y tops (Mui, 23/11 · idea de un experto en redes y deportes)
- En la ronda de la mañana, además de las noticias, el agente propone 1–2 piezas de FORMATO ligadas a lo que está dando vueltas en redes:
  - 🏆 TOP 5 (momentos épicos, goles imposibles, remontadas, ecuatorianos en finales, etc.). El n.º 1 se revela al final.
  - 📖 HISTORIA de un deportista nuestro (superación, la vida de…, "el día que…"), contada como historia de una persona: gancho de la persona antes que el logro.
  - Versión en español de un TOP 5 de un creador inglés que esté pegando: se toma la IDEA y la lista, se investiga por cuenta propia, se escribe un guion propio con enfoque ecuatoriano/latino cuando se pueda, y se menciona la inspiración en la descripción ("Inspirado en el top de @canal"). Nunca se copia su guion palabra por palabra ni su video.
- Duración: Shorts de 45–60 s (versiones largas de 3–5 min solo si Mui lo pide). Mismas reglas de gancho sin revelar, colores por club, guion de edición y título SEO + gancho.
- COPYRIGHT: "pocos segundos" NO evita reclamos (Content ID detecta 2–3 s). La base del video es material propio (voz de Mui, foto_commons, escudos, pizarra, dibujos, cifras); clips reales solo si Mui los manda, máx. 2–3 s, con voz encima y crédito. Nunca descargados por el agente.

## Efemérides "un día como hoy" (Mui, 25/11)
- El agente de noticias propone cada mañana 1–2 efemérides 📅 verificadas: qué pasó un día como hoy con la Selección, Barcelona SC, Emelec, Liga de Quito e IDV (partidos ganados, títulos, goles recordados, récords) o con figuras de nuestro fútbol (el Tin Delgado, Aguinaga, Enner, Antonio Valencia, Iván Hurtado…). Fecha y dato confirmados con al menos una fuente; nunca fechas aproximadas. Formato de noticia (20–25 s) con gancho sin revelar; imagen: foto_commons verificada, escudos, marcador de época, jugada tv/retro según la crónica.

## Decimales en gráficos (bug 23/11)
- Los decimales van con COMA ("0,33"), nunca con punto: el punto se lee como separador de miles. Desde el 23/11 el generador ya no cuenta "0.31" como 31, pero igual escribe decimales con coma.

## Memes y sonidos en videos (Mui, 23/11)
- SRF y videos largos: imagen relacionada con cada noticia + un meme (video o imagen) relacionado entre noticia y noticia + efectos de sonido. Antes de producir, guion técnico a Mui con memes, imágenes, efectos y sonidos segundo a segundo (ver scripts/guineo/SRF.md).

## Recursos propios en CADA corto (Mui, 23/11) — no depender solo de lo que manda Mui
Diagnóstico: los últimos cortos se apoyaron casi solo en fotos y titulares de texto; el reel de Enner (el del suspenso de película) funcionó porque tenía un momento distinto. Desde ahora, cada corto lleva SÍ O SÍ:
1. Al menos 1 DIBUJO de Cloudflare relacionado con la escena (ambiente, objeto, metáfora visual; sin caras realistas).
2. Al menos 1 ANIMACIÓN propia: pizarra/pixel con la jugada, tv/retro, cifra animada, marcador que gira, escudos que chocan, etc.
3. Un MOMENTO DE CINE distinto en cada video, en la escena clave (la revelación). Rotar, sin repetir el mismo en dos videos seguidos del día: suspenso (silencio + golpe), cámara lenta + desaturado, zoom dramático con latido, glitch/corte de señal, flash + hinchada, congelado tipo "fotograma de película", cuenta regresiva, disco rayado y freno.
4. EFECTOS DE SONIDO acompañando cada cambio importante (whoosh, golpe, redoble, campana, disco rayado, latido, silencio antes de la revelación).
- El guion de edición debe marcar cuál es el dibujo, la animación y el momento de cine de ese video. Fotos de Commons y material de Mui SUMAN, no reemplazan estos recursos.

## Guineo Animación (Mui, 23/11)
- Cortos de anécdotas/historias de fútbol (libros de Mui) en ESTILO PLASTILINA (claymation): figuras de plastilina con textura de huellas, maquetas de estadio, luz de estudio, look stop-motion. Referencia: scripts/guineo/animacion/ref-plastilina.png (usarla como "referencias" en el JSON de dibujos).
- Dibujos de Cloudflare: sin caras reconocibles de personas reales, sin texto ni escudos en la imagen. Las anécdotas se cuentan con palabras propias (nunca se copia el texto del libro) y se cita el libro en la descripción.
- Cada ilustración se anima (paneo, zoom, capas, lluvia/partículas, parpadeos) + SFX + voz de Mui; momento de cine en la revelación. Guion técnico a Mui antes de producir.

## Cierre y voz en Guineo Animación (Mui, 24/11)
- NADA de "síguenos" a mitad del video en los cortos de animación (queda fuera de lugar). La pregunta al público puede ir, sin invitación.
- Al final: placa con el escudo de Guineo Comunicaciones + "Síguenos para más historias futboleras" + @GUINEOCOMUNICACIONES, SOLO ESCRITO (sin voz), ~3 s ("cierre" en el JSON de animar.py).
- Voz: siempre procesada para quitar eco y ruido y dejarla pareja y con fuerza, al nivel de las voces de redes (cadena VOZ_REDES de scripts/guineo/animacion/animar.py: highpass, afftdn, gate, EQ de presencia, compresor, loudnorm).
- El TONO cambia según la historia (Mui, 24/11): drama/misterio (narración pausada, lluvia, sombras, silencio antes de la revelación), comedia (ritmo rápido, sonidos de caricatura, colores vivos), épica/superación (música que crece, cámara lenta, luz cálida). El estilo plastilina se mantiene; cambian narración, animación, luz y sonidos.
- Animación 2.5D (Mui, 24/11): las ilustraciones de Guineo Animación se animan con profundidad, no solo con efectos encima. Calcula los mapas con la Action "Cinecode assets" (Depth Anything V2 small, job 45 como modelo) y guárdalos en lotes/img/<id>/depth/; en el corto.json cada escena lleva "depth". animar.py mueve la cámara dentro de la escena (lo cercano se desplaza más que el fondo), hace que los muñecos se balanceen y añade el "hervor" de stop-motion a 12 cuadros por segundo.
- Animación real de personajes (Mui, 24/11): clips imagen→video GRATIS con el Space de Hugging Face "Lightricks/ltx-video-distilled" desde la Action cinecode (gradio_client, /image_to_video, mode image-to-video, 480x832, 5 s; job 47 como modelo). Cupo gratis por día (~2 clips sin cuenta; más con un token gratuito de HF en el secreto HF_TOKEN). Úsalos en las escenas clave con "video" en el corto.json (animar.py los ajusta a la duración, ida y vuelta si falta); el resto, 2.5D con profundidad. Nunca usar IA de pago sin que Mui lo pida.
- Primeros 3 segundos en Guineo Animación (Mui, 24/11): el corto ABRE con la imagen más fuerte de la historia (el choque, la pelea, el protagonista en acción), nunca con un plano vacío de ambiente (tribuna, barro, cancha sola). En pantalla desde el cuadro 0: el gancho escrito en grande (3–6 palabras, sin revelar el desenlace) + movimiento real (clip animado si hay). El plano de ambiente va después, nunca primero.

## Arranque de TODO video (Mui, 24/11)
- Cortos: los primeros 3 segundos son vitales (imagen más fuerte + gancho escrito + movimiento). Videos largos (SRF): los primeros minutos son vitales.

## Modo manual de producción (Mui, 25/11)
- Los agentes de noticias y alertas NO producen reels: entregan por mensaje el contenido COMPLETO de lotes/actual.json (un bloque de código para borrar y pegar entero), el nombre exacto de cada audio (lotes/audio/NN, siguiente número libre) junto a sus frases, el guion de edición y los textos SEO. Mui sube los audios con commit "[skip ci] audios" y luego pega el JSON en lotes/actual.json; el reel se genera solo y aparece en Releases.
- En modo manual no se usan dibujos de Cloudflare ni imágenes que no estén ya en el repo (salvo fotos que mande Mui): se usan los recursos propios del generador.
- **Vuelta al flujo normal (Mui, 25/11, 08:49):** el modo manual se suspende cuando Mui no tiene acceso a la computadora; el agente vuelve a producir los reels (sube audios + lotes/actual.json, espera el Release, revisa la hoja de contacto y entrega mp4 + textos). En ese flujo Mui autoriza usar dibujos de Cloudflare y descargar videos para ilustrar el corto cuando hagan falta (máx. 2–3 s, sin audio original, con crédito; avisarle que llevan material de terceros por posibles reclamos).

### Referencia de estilo según el clima de la historia (25/11, Rattín)
- `scripts/guineo/animacion/ref-plastilina.png` sale de Berna (noche, lluvia, barro, equipos rojo/amarillo) y Cloudflare COPIA ese clima y esos colores. Con una sola referencia, 3 de 8 escenas de Rattín (Wembley 1966, soleado) salieron con lluvia y una pelea de Berna.
- Regla: si la historia NO es de noche con lluvia, NO usar esa referencia. Usar una imagen ya buena de la misma historia o ninguna, y escribir en "estilo": "sunny afternoon, dry grass, blue sky, no rain, no mud, no floodlights on".
- Cupo de Cloudflare: 8 imágenes en 9b gastan casi todo el día. Mandar todas las escenas en un solo lote y revisar la hoja de contacto antes de pedir más.

### Guineo Animación en GitHub sin Claude (27/11)
- Action **"Guineo Animación"** (.github/workflows/animacion.yml): al subir `scripts/guineo/animacion/<id>/corto.json`, renderiza con animar.py y deja el mp4 en Releases ("Guineo Animación: <id>"). También se lanza a mano desde Actions con el id.
- Súper prompt para que cualquier IA escriba el guion y el corto.json: `scripts/guineo/animacion/PROMPT-CORTO-ANIMACION.md`.
- Clip de Gemini de Mui para la Hazaña de La Plata: `lotes/img/laplata/video/gemini-original.mp4` (10 s: mapa, trofeos, cura, remate, gol, festejo). En los bordes de algunos planos se ven manos: recortar.

### Clips animados y tiempos sin Claude (27/11)
- Action **"Guineo Animación - clips y profundidad"** (Actions → Run workflow):
  - **id**: carpeta en `lotes/img/<id>/`.
  - **escenas**: las que se animan, separadas por coma; vacío = solo profundidad.
  - **audio**: nombre del audio en `lotes/audio`; vacío = `<id>.m4a`.
  - Guarda los clips en `video/`, la profundidad en `depth/` y los tiempos reales de cada frase en `tramos.txt`.
  - Lo que se mueve en cada clip va en `lotes/img/<id>/movimientos.json`.
- Cupo gratis de GPU de HF (con token): alcanza para unos 4 clips por tanda. HF_TOKEN se pega SIN espacios ni saltos de línea.
- Las IAs externas no pueden escuchar el audio: los "tramos" SIEMPRE salen de tramos.txt (en "clasificacion" la IA los inventó y se cortaban frases).


## REGLAS DE RETENCIÓN POR DATOS (27/11, curvas de YouTube) — mandan sobre las anteriores
Datos: Ronaldinho (32 s) se quedó 58 % → 1.811 vistas. Rattín (58 s) se quedó 41 %, retención 33 %. Emelec sociedad (35 s) se quedó 32 % → 128 vistas.
1. PRIMER CUADRO: imagen con acción o una cara/nombre reconocible. Nunca un cartel de texto sobre fondo oscuro (Emelec: 68 % deslizó). (Mui ya lo había pedido: primeros 3 s vitales.)
2. FRASE 2 SIN CONTEXTO: sigue la tensión o la acción. Año, lugar y torneo van solo como texto en pantalla, no narrados. (Rattín cayó del 95 % al 55 % entre el s 3 y el 8 al pasar a "Wembley, 1966, cuartos de final".)
3. SIN PREGUNTA A MITAD EN HISTORIAS: la pregunta va en la ÚLTIMA frase y enlaza con el bucle ("¿Tú te hubieras ido?"). En noticias, como mucho media frase sin pausa ni placa. (Rattín perdió ~15 puntos justo en "¿Tú te hubieras ido? Te leo." del s 25.) Reemplaza la regla "pregunta a MITAD".
4. DURACIÓN: noticias 25–35 s; Guineo Animación 40–45 s como máximo (8 frases); SRF sin cambio.
5. META por video: "Se quedaron para mirar" > 55 % y retención > 50 %. Cada semana revisar los 3 mejores y los 3 peores.
6. SUSCRIPCIONES (Mui 27/11: la meta también es que se suscriban). Hoy convertimos ~0,1 % (41,9 k vistas → +47 subs en YouTube; Instagram +1). Medidas:
   - Guineo Animación como SERIE numerada ("Historias de plastilina #N") + playlist en YouTube + comentario fijado con la próxima historia ("Mañana: …").
   - Placa final: "Suscríbete: una historia nueva cada [día]" (invitación clara SOLO al final, nunca a mitad).
   - Botón/llamado al final de la descripción y en el primer comentario.
   - Meta: 3 suscriptores por cada 1.000 vistas (0,3 %); revisar cada semana con "Suscriptores" por video en YouTube Studio.

## Lo que copiamos de los canales grandes (27/11, análisis de 9 shorts: El Archivo Futbolero, Footiversus, Leyendas del Fútbol Mexicano)
Ninguno cuenta contexto al inicio, ninguno pregunta a mitad, ninguno deja silencios de más de 0,4 s, ninguno usa placa de suscripción aparte. Copiamos ritmo, texto y cierre; NUNCA sus imágenes de TV.
1. TÍTULO FIJO con la promesa arriba todo el video (campo "titulo_fijo" en corto.json, ej. "El capitán que no se quiso ir"). Abrir DENTRO de la escena (acción o diálogo); el año y el lugar solo como texto chico.
2. UN CAMBIO EN PANTALLA CADA 2,5 s como máximo: animar.py reencuadra solo cada 2,5 s ("cortes_auto", activado por defecto). En el guion, partir cada frase larga en 2 planos.
3. SUBTÍTULOS KARAOKE: trozos de 3–5 palabras, 1 línea, al 60 % del alto (lejos de los botones de Shorts/TikTok). animar.py lo hace solo con los "subtitulos".
4. CIERRE: botón rojo animado "SUSCRÍBETE" encima de la última frase (últimos 3 s, con clic) y placa de Guineo de 1 s como máximo (cierre "dur": 1.0). La última frase enlaza con la primera (bucle).
5. CERO SILENCIOS MUERTOS: pausas extra de máximo 0,4 s; si hay una más larga (momento de cine), animar.py la tapa con redoble (salvo apagón).
- La duración NO es el problema en sí; el relleno sí: 60–90 s funcionan si cada frase trae una sorpresa. Mantener 40–45 s mientras aprendemos.
- Pendiente: llevar karaoke, título fijo y botón al generador de reels de noticias (generar.py).

## 📼 Guineo Rebobina: efemérides (Mui, 27–29/11)
- Sección propia para "un día como hoy": look de cinta VHS (▶ PLAY, fecha de cámara, rayas, grano, colores cálidos), etiqueta fija "GUINEO REBOBINA", portada de calendario arrancado con el año estampado y cierre "◀◀ REBOBINA" + botón SUSCRÍBETE. Se arma con animar.py: "estilo": "rebobina" y "fecha_vhs": "07.11.2001  17:38".
- Escenas especiales: {"calendario": {"mes": "NOVIEMBRE", "dia": 7, "anio": 2001}} (portada, sin imagen), {"jugada": {…formato de jugadas.py…}} (el gol en estilo retro de 16 bits con marcador de consola) y {"clip": {"ruta": "privado/x.mp4", "desde": 12.0, "dur": 3, "credito": "Ecuavisa"}} (el clip real dentro de un televisor viejo, con crédito).
- OPCIÓN 3 de Mui para el gol: el clip REAL de la jugada, solo si Mui lo manda, máximo 3 s, sin su audio original, con crédito, en la carpeta privado/ (está en .gitignore: NUNCA al repo público). Riesgo honesto: con 3 s el Content ID igual puede reclamar (normalmente monetización, no strike). Como el clip no está en el repo, los cortos de Rebobina con clip los renderiza Claude (la Action de GitHub usa la imagen de la escena si falta el clip).
- Estilo de ilustración DISTINTO de Guineo Animación (plastilina): "dibujo animado de TV de los 90" (cel-shading, contornos negros gruesos, colores planos y saturados), y encima el filtro VHS. Se complementa con la jugada retro del gol.
- Reglas de retención de siempre: 25–35 s, título fijo con la promesa, la pregunta solo al final ("¿Dónde estabas tú ese día?"), cero silencios.
- ESTÉTICA ELEGIDA por Mui (29/11): los 3 cuadros juntos → portada de calendario, escenas en VHS cálido (con jugada o clip en TV vieja) y cierre "◀◀ REBOBINA" sobre la última imagen APENAS oscurecida (nada de imagen muy oscura) + botón SUSCRÍBETE. En Rebobina NO va placa "cierre" aparte (no pongas el campo "cierre").
- PORTADA de Rebobina (Mui 29/11): recorte de la portada del diario "EL GUINEO VESPERTINO" (nombre elegido por Mui) con la fecha grande y el día de la semana calculado solo. Campo: {"calendario": {"mes": "NOVIEMBRE", "dia": 7, "anio": 2001, "ciudad": "Quito", "titular": "¿Se rompe la maldición?"}}; el titular es el gancho, nunca el resultado.

## VARIEDAD DE RECURSOS (Mui 29/11) — aplica a TODOS los agentes (noticias, alertas, SRF, animación, rebobina)
- El "algo cambia cada 2–2,5 s" NO se cumple solo con zooms: entre dos zooms siempre va OTRO recurso (glitch, sacudón, flash, barrido, luz que cruza, viñeta, gráfico, escudo, cifra, marcador, jugada, transición distinta). animar.py ya lo hace solo (zoom → otro efecto → zoom…, sin repetir el anterior) y cambia la combinación en cada video.
- En un mismo clip: ningún recurso/efecto/transición más de 2 veces seguidas ni dominando el video; mezcla tipos de gráfico, movimientos (zoom_in, zoom_out, paneo_izq/der, subir, bajar), transiciones (flash, barrido, zoom, glitch, rota), tonos y momentos de cine.
- Entre los clips del MISMO DÍA: cada reel con una combinación distinta (otro momento de cine, otra transición principal, otro tipo de gráfico de apertura, otro movimiento). Antes de escribir, revisa los borradores de HOY en lotes/borradores/ y al final de cada borrador anota una línea "Recursos usados: …" para que el siguiente agente elija otros.

## Voz clonada: solo cuando Mui la pida (Mui, 29/11)
- Los reels del 29/11 (Arsenal y Liga) salieron con voz clonada porque Mui lo pidió para ESE lote; NO es regla permanente. Por defecto sigue igual: frases sin "voz" y "audio": "audio/NN" (las graba Mui).
- Mui (29/11): la voz clonada del reel de Jordy Caicedo "sale muy argentina, y soy ecuatoriana". Cuando se use el clon, escribir frases cortas y habladas, con comas donde se respira, y avisarle que puede sonar con acento extranjero; si se nota, se regraba con su voz.
- Escudos que subió Mui (29/11): Arsenal y Manchester City (originales en lotes/img/IMG_5487.png y IMG_5488.png). Se guardaron sin fondo en lotes/img/escudos/arsenal.png y manchester-city.png.
- Recursos de Mui (29/11): emblema de la Federación Ecuatoriana de Básquetbol en lotes/img/escudos/feb.png (recorte del escudo; arte completo en lotes/img/basket/feb-fondo.jpg) y capturas de la transmisión FIBA de Barbados 69-70 Ecuador (Preclasificatorio AmeriCup 2029) recortadas a vertical en lotes/img/basket/ (jugada-a, jugada-b, jugada-69-67 = a 1:37 perdía 67-69, final-69-70, qualified, festejo-caicedo, festejo-cardenas, festejo-piso). Son de terceros: llevan "credito" en la escena y en la descripción.

## TODOS LOS GRÁFICOS DE GUINEO PASAN POR LA HABILIDAD "arte-y-gifs" (Mui 29/11) — aplica a todos los agentes
- Todo gráfico NUEVO de Guineo (placas, portadas, miniaturas, fondos, stickers/GIF entre noticias, marcos, cortinillas, gráficos de SRF, Rebobina y animación) se diseña con la habilidad arte-y-gifs (skills oficiales de Anthropic: canvas-design para piezas fijas, algorithmic-art para fondos y texturas animadas con código, slack-gif-creator para GIF/stickers/memes, theme-factory para el tema de colores y fuentes). Esto manda sobre la nota vieja de "miniaturas con guineo-miniaturas".
- Cómo se aplica en lo automático: los generadores (generar.py, animar.py, srf_episodio.py) corren en GitHub sin Claude, así que no pueden "llamar" a la habilidad en cada render. Por eso los gráficos se crean con arte-y-gifs como RECURSOS (PNG/GIF/MP4 en lotes/img/arte/ o scripts/guineo/arte/) y los generadores los usan; y cuando un agente diseñe un gráfico nuevo, lo hace con la habilidad y lo guarda en el repo.
- Se siguen respetando: colores por club, identidad Guineo (amarillo #F6C90E y verde #7DBA2F), nada de logos ni personajes con derechos, guardar todo en el repo y enviarlo a Mui en el chat.
- ESTILO GRÁFICO APROBADO por Mui (29/11): "Trópico Tipográfico" (scripts/guineo/arte/filosofia-guineo.md + muestras 1-reel-noticias, 2-animacion, 3-logo-srf). La cancha como retícula, bloques planos amarillo #F6C90E / verde #7DBA2F sobre negro, semitono y grano de papel, títulos enormes y angostos (Big Shoulders Bold), datos en monoespaciada (Geist Mono) y acentos en cursiva serif (Instrument Serif). Fuentes en /tmp/anthropic-skills/skills/canvas-design/canvas-fonts (copiar a scripts/guineo/fonts al usarlas). El logo SRF oficial NO cambia.
- PORTADA en los reels (generar.py, 29/11): "grafico": {"tipo": "portada", "texto": "LÍNEA 1|LÍNEA 2|LÍNEA 3", "sobre": "ECUATORIANOS EN EL MUNDO", "fecha": "29.11.2026", "equipos": [{"escudo": "img/escudos/a.png"}, {"escudo": "img/escudos/b.png"}] (opcional, los dos o ninguno), "pie": "dato o pregunta corta"}. Solo en la escena 1 (o en previas de partidos): bloque del color del club arriba con el titular enorme, la foto o el video del protagonista al medio (SIEMPRE poner foto o video en esa escena: el primer cuadro nunca es solo texto) y franja abajo.
- COLORES DE LA PORTADA y de todo gráfico (Mui 29/11, recordatorio): si se habla de un club o selección, SUS colores (bloque de arriba con su color principal y letras en su segundo color; franja de abajo al revés). Si el tema es neutral, los colores oficiales de la agencia: amarillo #F6C90E o verde #7DBA2F, SIEMPRE con letras negras. Nunca colores inventados.

## Listas de reproducción en YouTube (Mui 29/11)
- Cada serie va en SU PROPIA lista de YouTube: "Guineo Animación · Historias de plastilina" y "Guineo Rebobina · Un día como hoy" (todas las efemérides). En los textos SEO de cada video agrega al final: "📼 Más efemérides en la lista Guineo Rebobina" o "🎬 Más historias en la lista Guineo Animación", y en el comentario fijado recuerda la lista. Así el que llega por un video se queda viendo la serie (más vistas y más suscripciones).

## Correcciones de Mui al reel de Enner vs Gimnasia (29/11, agente de alertas)
- **Imágenes nuevas, no fotos viejas:** cuando Mui pide un reel urgente, NO reciclar fotos ya usadas del protagonista (las de img/2026-11-22/enner-*): generar dibujos nuevos con Cloudflare (lotes/dibujos/<reel>.json) y revisarlos antes de usarlos. Esto vale aunque estemos en modo manual. Si un dibujo sale con una cara en blanco o rara, se rehace solo ese.
- **Verificar exacto el torneo y lo que está en juego:** qué torneo, qué fase, si ganó o sigue en competencia y qué da el título (ej. Clausura 2026: el campeón va a la Libertadores 2027 y al Trofeo de Campeones).
- **Tiempo extra:** si hubo alargue, el guion lo cuenta como alargue y da el minuto real verificado. Que Mui diga "último minuto" no alcanza: se confirma en una fuente; el gol de Enner fue al 97', en el primer tiempo del alargue.
- **No repetir ganchos ni frases de reels anteriores** (ej. "la Bombonera no respiraba"), ni los mismos efectos: cada escena con otra transición y otro movimiento, ninguno más de 2 veces ni dos seguidos.
- **Enfoque en la persona:** en historias de un ecuatoriano decisivo, el hilo del guion es él (ej. "lo milagroso de Enner"), no el partido.
- Escudo de Gimnasia y Esgrima La Plata (lo mandó Mui): lotes/img/escudos/gimnasia.png (original en lotes/img/IMG_5519.png).
- (29/11) La tarjeta `partido` EXIGE `"hora"` (texto del recuadro amarillo: hora, "VS", etc.); sin ese campo generar.py se cae con KeyError 'hora'.
- (29/11) Audio de Mui con silencio largo al inicio o pausas internas: poner `"inicio"`/`"fin"` por escena (segundos) en vez de confiar en el corte automático. Así salió bien el reel de Enner (audio/63).
- PORTADA AUTOMÁTICA (Mui 29/11, "siempre se olvida el estilo"): generar.py convierte SOLO el titular de la escena 1 en la portada Trópico Tipográfico con los colores del club (o amarillo/verde Guineo con letras negras), aunque el agente no la pida. Para no usarla en un reel: "portada": false. Así ningún reel vuelve a salir con el estilo viejo.
- VARIEDAD AUTOMÁTICA (Mui 29/11, "las correcciones deben ser permanentes"): generar.py corrige solo cada reel antes de renderizar (variar_recursos): ninguna transición ni movimiento igual al de la escena anterior, ninguno más de 2 veces por reel ("quieto" hasta 3), con una combinación distinta por título. Junto con la PORTADA AUTOMÁTICA y los colores por club/Guineo, el estilo y la variedad ya no dependen de que el agente se acuerde. La tarjeta "partido" sin "hora" ya no se cae (pone "VS").

## Publicación en Facebook → Instagram (Mui 29/11)
- Mui ahora publica los reels en FACEBOOK y desde Facebook se comparten a Instagram. Los textos SEO llevan un bloque "FACEBOOK (se comparte a Instagram)" que sirve para las dos redes: 1ª línea gancho en MAYÚSCULAS sin revelar (es lo que se ve antes de "Ver más"), 2–3 líneas cortas con el dato y emojis medidos, la pregunta para comentar, "Suscríbete/Síguenos a Guineo Comunicaciones" y 3–5 hashtags (Facebook penaliza el exceso; nada de #Shorts ni #fyp). Más el "Primer comentario" con un dato extra. Se siguen entregando YouTube y TikTok.
- Capturas de TV y clips de terceros que mande Mui: van al repo PRIVADO guineo-privado (cuando exista), nunca a rodovint/MoneyPrinterTurbo (es público).

## Correcciones de Mui a los reels del 30/11 (Enner-Palermo, México-Argentina Sub-17, Top 5 Enner)
- **Revisar la anatomía de cada dibujo antes de usarlo:** el festejo de Enner (img/enner-gimnasia/festejo.png) tiene un brazo de más y al jugador de México (img/mexico-jamaica.png) le falta una pierna. Esos dos no se vuelven a usar. En los prompts de dibujos va siempre "exactly two arms and two legs, anatomically correct", y en la revisión (Read) se cuentan brazos, piernas y manos.
- **Si Mui pide imágenes nuevas, se generan aunque estemos en modo manual** (dibujos de Cloudflare con lotes/dibujos/<id>.json); no se reciclan las poses que ella marcó.
- **Enner como "el milagro":** cuando el reel habla de Enner decisivo, la imagen tiene que transmitir energía de héroe (luz que baja, brazos al cielo, carrera de festejo), no una pose cualquiera.
- **Tops de goles:** los goles reales se buscan y se bajan con la habilidad descargar-videos (máx. 2–3 s por gol, sin audio original, con crédito; avisar el riesgo de Content ID). Si la sesión no está conectada a la laptop, se le pasan a Mui los enlaces y los nombres de archivo exactos para que los suba ella.
- **Fotos y emblemas:** buscar en Commons la foto de cada persona que se nombra (ej. Martín Palermo) y el emblema de cada selección o club. Agregados a ESCUDO_COMMONS en generar.py: mexico, argentina y platense.
- **Voz en los reels de Enner (lote del 30/11):** se mezcló la voz de Mui con la de Andrea, que dice los datos.

## CARAS SIEMPRE VISIBLES y ALINEACIONES EN TODO PARTIDO (Mui 30/11) — aplica a TODOS los agentes que editan
- **Ninguna cara tapada por gráficos.** El protagonista tiene que verse: nunca su cara debajo del bloque de la portada, de un titular, de una cifra o del subtítulo (ej. Enner en la portada "ENNER CONTRA EL ÍDOLO": se veía la camiseta y la cara quedaba bajo el bloque amarillo). La imagen se reencuadra para centrar la cara en la zona libre.
  - generar.py ya lo hace solo con las FOTOS reales (jpg y foto_commons): detecta la cara (OpenCV, instalado en la Action) y la pone en la ventana libre. En la portada va en la ventana del medio y los escudos bajan a las esquinas. En una escena con tarjeta, la cara va arriba y la tarjeta y el subtítulo bajan. En una escena limpia, la cara queda en el tercio superior, sobre el subtítulo. Si la foto no alcanza, rellena con la misma foto desenfocada (no hace zoom).
  - En los DIBUJOS (png) el detector no adivina: pon `"foco": [x, y]` en la escena (posición de la cara en la imagen, de 0 a 1; ej. `[0.49, 0.21]`). Mira la imagen antes de ponerlo. Dibujo de espaldas: no hace falta.
  - Revisa en la hoja de contacto que ninguna cara quede bajo un gráfico.
- **Todo reel de un partido lleva al menos UNA imagen con alineaciones**, que no se narran: solo se ven. Previa → posibles alineaciones (de una fuente). Post → las del partido + las figuras, y los goles recreados (jugada tv/retro) y/o clips reales de 3 s.
  - Gráfico nuevo: `{"tipo": "alineacion", "equipo": "MÉXICO", "color": "#006847", "escudo": "img/escudos/mexico.png", "sobre": "POSIBLE ALINEACIÓN", "esquema": "4-4-2", "lineas": [["Corona"], ["Martínez", "Godínez", "Valdez", "Gutiérrez"], ["Lugo", "Cisneros", "Reyes", "Orduño"], ["Kimbrough", "Tejeda"]], "dt": "Jürgen Castañeda"}`. Las líneas van del arquero hacia adelante; "esquema" solo si la fuente lo da. Va en la escena en la que se habla de ese equipo, sin agregar frases.
- **Goles reales de 3 s:** se buscan y se bajan con la habilidad descargar-videos (laptop de Mui) y se usan con "video" + "credito". Si la sesión no está conectada a la laptop, recrea el gol con tv/retro según la crónica y dale a Mui los enlaces y los nombres de archivo.

## Goles de Enner Valencia (bajados el 30/11/2026 con descargar-videos, por pedido de Mui) — en lotes/videos/
Material de transmisiones/canales de terceros: máx. 2–3 s por gol, sin audio original, con crédito (riesgo de Content ID).
- `enner-boca-gimnasia-alargue-2026-11-29.mp4` (73 s) — Boca 1-0 Gimnasia, cuartos del Clausura: cabezazo de Enner en el 1.er tiempo del alargue tras centro de Leonel Flores. Fuente: YouTube "¡Otra vez Enner Valencia! Boca 1 Gimnasia 0 y a semifinales" (N1SMv5pj2Bw).
- `enner-boca-defensa-titulo-reacciones-periodistas-2026-11-07.mp4` (primeros 120 s) — reacciones de periodistas (Cadena Xeneize, El Canal De Boca) al gol agónico ante Defensa y Justicia que le dio a Boca la tabla anual. NO trae la imagen del gol, solo los relatos/reacciones. Fuente: YouTube 7me29W3ukQU.
- `enner-ecuador-qatar-2022-doblete-mundial.mp4` (3 min) — resumen Qatar 0-2 Ecuador, inauguración de Qatar 2022 (doblete de Enner). Fuente: YouTube 7DvwXs0Hewo.
- `enner-doblete-bolivia-goleador-historico-tri.mp4` (18 s) — goles 32 y 33 del contador de la recopilación: el doblete ante Bolivia que lo hizo goleador histórico de la Tri. Fuente: canal Ecuador Star (f63j2UIDGo4).
- `enner-boca-racing-hat-trick-2026-09-27.mp4` (Short vertical) — los tres goles de cabeza de Enner a Racing (Boca 3-2, cuartos de la Copa Argentina, 27/09/2026). Fuente: YouTube Short Gwt92ItlO2w (lo pasó Mui).
- `enner-todos-los-goles-seleccion-maximo-goleador.mp4` (4 min) — recopilación de sus goles con la Tri con contador en pantalla (Ecuador Star, f63j2UIDGo4). Útil para tops y para el SRF.
- **Clips de goles de 3 s (Mui 30/11, "3 segundos como hemos acordado"):** en la escena del video, `"video_inicio"` va en el segundo exacto del gol, con `"video_dur": 3` (después de los 3 s queda el último cuadro congelado en medio gris, tipo cine, hasta que termina la frase) y `"video_x"` (0–1, dónde está la jugada a lo ancho, para el recorte vertical de un video horizontal). Las escenas de gol real van SIN gráfico encima (que no tape la jugada) y con `"credito"`. Tiempos ya revisados: Qatar 2022 2-0 de cabeza = enner-ecuador-qatar-2022-doblete-mundial.mp4 en 83,5 s (x 0,28) · Honduras 2014 2.º gol = enner-todos-los-goles-seleccion-maximo-goleador.mp4 en 42,5 s (x 0,38; goles 05 = Suiza, 06 y 07 = Honduras) · Bolivia, gol 33 = enner-doblete-bolivia-goleador-historico-tri.mp4 en 13 s (x 0,65) · Racing, 3.er gol = enner-boca-racing-hat-trick-2026-09-27.mp4 en 13,5 s (ya es vertical).
- **"Mini Tri" con Andrea (Mui 30/11):** Andrea lo lee "mini tra". Toda frase de Andrea que diga "Tri" o "Mini Tri" lleva `"dicho"` con "Trí" ("Míni Trí", "la Trí"), y mejor que esas frases (gancho y pregunta) las diga la voz de Mui. En los reels "completos" sin grabación suya va en tándem: el clon de Mui en el gancho, la emoción, la revelación y la pregunta, y Andrea en los datos.
- VOZ CLONADA sin tonada argentina (Mui 01/12): voz_clon.py genera con exaggeration 0.5, cfg_weight 0.75 y temperatura 0.6 (antes 0.7/0.6/0.75 le daba un vaivén cantado "argentino"). La clave de cada audio clonado incluye la versión ("ec-v2"), así al cambiar la forma de generar NUNCA se reutilizan audios viejos. Si vuelve a sonar extranjera: bajar exaggeration de a 0.05 y subir cfg_weight; no subir la energía con exaggeration.
- ENTREGA SIEMPRE COMPLETA (Mui 01/12): cada vez que se le pasa el código JSON de un reel, en el MISMO mensaje van los textos SEO de las 3 redes: YouTube (2 títulos + descripción + hashtags), TikTok (texto + comentario fijado) y Facebook que se comparte a Instagram (texto + primer comentario). Nunca el JSON solo.
- **VOZ CLONADA MODELO = reel de Delfín SC (Mui 01/12, corregido: "el reel que salió perfecta mi voz clonada fue el de Delfín")** — aplica a TODOS los agentes (noticias, alertas, SRF, animación, rebobina). Release reels-20261201-1756-181, reel-02 (Delfín y el descenso): ec-v2 (exag 0.5, cfg 0.75, temp 0.6), frases de noticiero de 9–14 palabras, sujeto + hecho, UNA coma de respiro y cierre con punto (ej. "A Delfín le quedan dos partidos, y lo puede hundir un equipo de Machala."; "Pero aunque gane los dos, ya no depende de sí mismo."; "¿Se salva Delfín, o Manabí se queda sin Serie A?"). Escribir así todas las frases con "voz": "mui".
- **Tonada casi argentina en las últimas frases del reel de Manta (Mui 01/12)** ("Y en el segundo tiempo, Anaya y otra vez Delgado lo liquidaron.", "Manta ya no alcanza a nadie. Se va a la Serie B.", "¿Cuánto tarda Manta en volver a jugarse la vida en Serie A?"): se reescribieron para regenerarlas.
- **Tonada argentina en frases clonadas (Mui 01/12):** algunas frases clonadas suenan argentinas con los MISMOS parámetros; Chatterbox es aleatorio por frase. Cómo se corrige: la toma depende del texto (semillas fijas 1000+k), así que volver a pegar el mismo JSON da EL MISMO audio. Para regenerar una frase hay que cambiar su "texto" (o su "dicho"), reescribiéndola al estilo Delfín. Nunca entregar como bueno un reel cuyo clon Mui marcó como argentino; preguntar qué frases fallaron si no lo dice y rehacer solo esas.
- **Fotos de campaña de Verduga (Mui 01/12):** en `lotes/img/verduga/trio.jpg` el de la IZQUIERDA es Matías Oyola, el del CENTRO Rafael Verduga y el de la DERECHA (sin pelo) Carlos Cueva. Recortes individuales: `oyola.jpg`, `verduga.jpg`, `cueva.jpg`; placa de campaña en vertical: `titulo-vertical.jpg`. Regla: cuando la frase habla de una persona, va SU foto (nunca la portada con otra persona); si no sabes quién es quién en una foto de grupo, pregúntale a Mui antes de usarla de portada.
- `cespedes-cuenta-enner-le-rompio-meniscos.mp4` (Short vertical, 1:40) + `.txt` (transcripción) — Jair Céspedes cuenta entre risas cómo, en un partido contra Emelec, Enner lo enganchó y él se barrió y se rompió los meniscos ("Rompió todo ese negro"). Sirve para el SRF (anécdota/humor). Fuente: YouTube Short W0Lrh7EsHEA (lo pasó Mui, 02/12/2026).

## Voz clonada sin "sh" argentina (Mui 04/12)
- Mui: "el seseo me hace parecer argentina y no quiero eso". Lo que sonaba argentino era la "sh" de ll/y ("sho", "cashe", "shegó"). voz_clon.py (función seseo, versión "ec-v3") ahora le pasa al clon ll/y antes de vocal como una i suave ("llegó" → "iegó", "yo" → "io", "Yamal" → "Iamal"), como se oye en Ecuador. El subtítulo no cambia. Al subir la versión se regeneran todas las frases clonadas (nunca se reutilizan audios viejos).
- Si una palabra con ll/y sigue sonando rara, ponle "dicho" con la i escrita a mano y avísale a Mui.
- Lote del 04/12: clon de Mui (gancho, revelación y pregunta) + Andrea (datos), sin grabación.
- Escudos agregados a ESCUDO_COMMONS (04/12): monterrey, guadalajara y chivas (Liga MX). El de Chelsea no está en Commons (no es libre): pedírselo a Mui si hace falta en una tarjeta.

## Entrega manual: primero lo que hay que subir (Mui 02/12)
- En el PASO B, ANTES del código JSON se le manda a Mui: (1) la lista de imágenes y videos que necesita subir, con el nombre y la carpeta EXACTOS (lotes/img/AAAA-MM-DD/…, lotes/img/escudos/…), y (2) las frases de cada audio para grabar. Después van el guion de edición y los textos SEO, y al final el código completo de todos los reels.
- Una "foto" que no existe hace caer generar.py: se le avisa a Mui que si le falta alguna lo diga para cambiarla. Los clips de TV no se piden para el repo público (usar los que ya están o retro/tv).

## Voz clonada revisada con whisper (05/12, corto mano-suarez)
- Cada toma de Chatterbox se transcribe con faster-whisper y se compara con el texto: se descarta la que pierde palabras, repite una palabra en bucle ("Asamoa, asamoa…") o cambia la primera palabra ("Cualta" por "Faltaba"). Versión de caché ec-v3.
- Nombres extranjeros difíciles (Asamoah Gyan, Adiyiah) NO se narran: la voz dice "el goleador de Gana" y el nombre va escrito en pantalla.
- No repetir la misma ilustración en medio del corto; solo se permite volver a la imagen del gancho en la pregunta final (bucle).
- En definiciones por penales, el marcador dice "PENALES 4-2", nunca solo "4-2".
- Las líneas del cierre se achican solas si no caben en el ancho.

## Guía para Mui sin Claude (05/12)
- `scripts/guineo/GUIA-PASO-A-PASO.md`: súper prompt + pasos (voz grabada o clonada, escudos, fotos, dibujos de Cloudflare, clips de Hugging Face, subir a GitHub, generar, revisar, publicar). Mantenerla al día cuando cambie el flujo.
- Un audio con frases de dos reels se sube partido en dos (`R20-derbis.m4a`, `R20-boca.m4a`); el generador reparte por silencios dentro de cada audio.
- Dibujos de Cloudflare: si la referencia de estilo copia la composición (sale la misma escena dos veces o caras borrosas), repetir con `"referencias": []`, otro seed y "seen from behind / face not visible".
- No inventar alineaciones: si no hay una "posible formación" publicada para ESE partido, la escena de alineación se omite y se avisa a Mui.

## Clips de video que pide Mui (06/12, corrección permanente — todos los agentes)
- Cuando Mui manda un enlace (X, YouTube, Instagram, TikTok) y pide usar ese video, el reel LLEVA ese clip. Nunca se entrega el JSON sin el clip como si nada.
- Se baja con la skill descargar-videos (buzón de la laptop). Si este chat no está conectado a la laptop, se le dice EN LA PRIMERA LÍNEA y se le pide abrir el chat en la app de escritorio o mandar el archivo; mientras, se deja todo listo.
- Máximo 3 segundos del clip, dentro de una escena con el estilo de siempre (karaoke, franja, etiqueta, transición), con `"video": "img/<carpeta>/<clip>.mp4"`, `"video_inicio": <seg>`, `"video_dur": 3` y `"credito": "Video: <dueño> (@cuenta)"`.
- El clip ajeno NO se sube al repo público: el reel se renderiza en la sesión de Claude (o en guineo-privado cuando exista) y se le entrega el mp4.

## Escudo de Barcelona SC y logo de LigaPro (Mui 06/12)
- El escudo correcto de **Barcelona SC** es `img/escudos/Barcelonasc.png` (B.S.C. con balón). NO usar `barcelona.png` en tarjetas `partido`/`marcador`/`portada`: salió un escudo equivocado. Poner siempre `"escudo": "img/escudos/Barcelonasc.png"`.
- Logo de LigaPro: `img/escudos/LigaPro .png` (el nombre lleva un espacio antes de .png). Mui lo pidió como foto de portada en las previas de jornada con varios partidos de la LigaPro.

## Personajes reales en Guineo Animación (Mui, 06/12, corto de Spencer)
- Cada protagonista real se dibuja con SUS rasgos: color de piel, pelo, contextura y la camiseta exacta de su época (ej. Alberto Spencer: afroecuatoriano, piel morena oscura, pelo corto negro rizado, camiseta de malla de Peñarol de los 60 a rayas negras y doradas con cuello). Nunca la figura genérica de plastilina igual al resto.
- El protagonista debe diferenciarse de los demás muñecos (otro color de piel, camiseta, altura); el resto son genéricos.
- Las escenas salen de detalles reales de su historia (pueblo natal, primer club, goles famosos, sus clubes; ej. Spencer: niño descalzo en Ancón entre torres petroleras, gol con Barcelona SC). Investigar la biografía antes de escribir los prompts.
- Sin caras reconocibles igual: rasgos y vestuario sí, retrato fiel no.

## Identidad visual de cada corto (Mui, 06/12, corto Spencer)
- Cada Guineo Animación tiene su LOOK propio dentro de la plastilina (paleta, luz, época, textura de película), como Rattín vs Berna. Nunca el mismo estadio nocturno genérico para todos.
- Los protagonistas reales se dibujan con sus rasgos verdaderos (etnia, color de piel, pelo, contextura, camiseta de la época), sin cara reconocible: Spencer era afroecuatoriano, piel oscura, pelo negro corto, camiseta de malla con cuello a rayas negras y doradas (Peñarol años 60).
- Las escenas salen de detalles reales de la historia (Ancón y sus pozos petroleros, la torre del Centenario, el mate de los hinchas uruguayos, su gol con Barcelona SC), no de planos genéricos.
- Fotos de terceros que manda Mui para referencia (ej. foto de Spencer de Nilson Tapia Suárez) sirven para describir rasgos; no se usan como referencia directa de la IA (saldría la cara real) ni se suben al repo público.
- Cupo de Cloudflare: unos 15 dibujos del modelo 9b por día; si se va a rehacer, pedir solo las escenas que fallaron.

## Imagen con texto que manda Mui (Mui, 07/12, reel despedida de Benedetto)
- Si Mui manda una publicación con texto + jugador (carta, comunicado), la PORTADA es la imagen recortada y centrada en el JUGADOR (cara visible, sin las letras). El texto de la publicación se usa más adelante en el clip, en su propia escena (recorte solo del texto, sin medias caras en el borde).
- Recortes guardados: lotes/img/2026-12-07/benedetto-despedida.jpg (jugador), benedetto-carta.jpg (texto), benedetto-carta-completa.jpg (original).
- Cuando Mui pide "genéralo tú aquí", el agente produce el reel (sube JSON e imágenes, espera el Release, revisa la hoja de contacto y entrega mp4 + textos SEO), aunque el agente de la mañana esté en modo manual. Sin grabación de Mui: tándem clon de Mui (gancho, revelación, pregunta) + Andrea (datos).
- (07/12) En el recorte del jugador el detector de caras falló (cara de perfil) y la portada mostró solo la camiseta: en fotos de perfil o recortes angostos pon SIEMPRE `"foco": [x, y]` también en los jpg. Benedetto: `benedetto-despedida.jpg` → `"foco": [0.28, 0.23]`. El texto de una carta va como PNG vertical ya armado (1080x1920, texto a lo ancho sobre fondo oscuro desenfocado: `benedetto-carta-vertical.png`), para que el recorte a vertical no corte las líneas.

## Clips sacados de grabaciones de pantalla (Mui, 07/12 — todos los agentes)
- Videos que Mui graba de la pantalla del celular (con botones, logo, nombre de la cuenta, notificaciones): se recorta SOLO la imagen principal, acercando un poco, sin que se vea ningún botón, texto de la app, barra del celular ni cuenta.
- Con estas capturas se pueden usar hasta **6 segundos** (no 3), pero nunca más de 2 s con el mismo encuadre: en el medio va un efecto (flash/corte) o la toma se va cerrando o abriendo en zoom. Prioridad: movimientos de cámara y zoom a la CARA del protagonista o al objeto del que trata el reel (el arco, el travesaño, la pelota).
- Receta ffmpeg: `crop` fijo de la zona limpia → `scale=1080:1920` → `zoompan=z='1+0.2*on/N':x/y centrados en el punto de interés:d=1:s=1080x1920:fps=30`; dos tramos unidos con `xfade=fadewhite` de 0,25 s. Sin audio de la app. Crédito con `"credito": "Video: <cuenta>"`.
- Sigue siendo material de terceros: el clip no va al repo público, el reel se renderiza en la sesión de Claude.

## Voz clonada 5 % más grave (Mui, 07/12 — todos los agentes)
- voz_clon.py baja cada toma 0,89 semitonos (≈5 %) con torchaudio pitch_shift, sin cambiar la duración. Versión de caché ec-v4 (generar.py usa el mismo valor).
## Clips de pantalla: lo CLAVE de la jugada siempre en cuadro (Mui, 07/12)
- Antes de recortar, ubicar cuadro a cuadro la acción que destaca el reel (el cabezazo, el remate, la atajada) y asegurarse de que quede dentro del encuadre. Si el recorte vertical la corta, usar el cuadro completo de la jugada (botones de la app borrados con delogo) sobre fondo desenfocado, y hacer zoom/cámara lenta a esa acción.
- La toma con el estilo Guineo: la acción con acercamiento progresivo, repetición en cámara lenta con zoom a la acción clave, flash y cierre con zoom a la cara del protagonista.

## ESTILO GUINEO PARA CLIPS DE GOLES Y JUGADAS (Mui, 07/12 — OBLIGATORIO para todo agente o conversación que edite o genere videos)
Referencia aprobada: reel "El travesaño le dijo que no a Enner" (07/12).
1. **Lo clave siempre en cuadro.** Antes de editar, revisar el clip cuadro a cuadro y ubicar la acción que destaca el reel (gol, cabezazo, remate, atajada, travesaño). Si un recorte la deja fuera, ese recorte NO sirve.
2. **Limpiar la captura.** Fuera botones, logos de la app, notificaciones, nombre de cuenta y barra del celular (crop de la zona limpia; si un ícono queda en la orilla, `delogo` pequeño). Nunca recortar tanto que se pierda la acción.
3. **Ventana de TV dentro de la escena:** la jugada va en una ventana horizontal 1080×900 con borde de 6 px del color del club (Boca #FDB913), sobre la escena del reel (y ≈ 258), dejando a la vista la etiqueta de arriba, el karaoke y la franja de abajo. Crédito "Video: <dueño>" en la esquina inferior derecha de la ventana.
4. **Montaje (máx. 6 s de clip, ningún encuadre quieto más de 2 s):** llegada con acercamiento progresivo (zoompan 1.0→1.12) → flash blanco 0,2 s → la acción clave en cámara lenta ×2 con zoom a la acción (1.2→1.45) → flash → cierre con zoom a la cara del protagonista. El clip se ajusta a la duración de la escena (setpts).
5. **Voz:** si Mui no puede grabar, sus frases van con la voz clonada (5 % más grave, ec-v4).
6. **Material de terceros:** el clip no va al repo público; el reel base se genera en GitHub (la escena del clip con una foto de relleno y "credito") y la ventana se compone en la sesión de Claude con ffmpeg (`overlay=...:enable='between(t,ini,fin)'`, audio copiado).
7. Entregar siempre mp4 + textos SEO de YouTube, TikTok y Facebook→Instagram con el crédito del video.
- (07/12) Tarjeta `partido` con color blanco (#FFFFFF, ej. Inglaterra) deja el nombre BLANCO SOBRE BLANCO, ilegible. Usa el segundo color del equipo (Inglaterra: azul #1D2A5D). Revisa en la hoja de contacto que se lea cada nombre.

## REEL CON CLIPS DE DECLARACIONES (Mui, 07/12, reel de Davoo Xeneize) — formato OBLIGATORIO para TODOS los agentes y conversaciones
Cuando el reel gira en torno a lo que dijo una personalidad, un streamer, un periodista, un DT o un exjugador y Mui manda el clip (o grabaciones de pantalla), se arma INTERCALADO:
1. **Estructura:** Mui narra una parte (contexto o tensión) → entra el pedazo del clip donde la persona dice ESO, con SU VOZ → Mui sigue con la siguiente parte → otro pedazo del clip… y así. Gancho de Mui al inicio, la pregunta de Mui al final (bucle con el primer cuadro: la cara del protagonista). 3–4 pedazos de clip, de 3 a 6 s cada uno.
2. **Guion para grabar:** a Mui se le entregan SOLO sus frases numeradas (audio NN, 1 s entre frases), y entre ellas, marcado "→ 🎬 CLIP X", qué dice la persona en ese pedazo (cita textual sacada de los subtítulos o del audio). Las frases de Mui no repiten lo que dice el clip: lo presentan, lo contextualizan o lo contradicen con datos verificados (crónicas, declaraciones oficiales, marcador).
3. **Verificación:** lo que reclama la persona se contrasta con al menos una fuente (ej. Davoo reclamó un codazo a Enner → Perfil y La Capital confirmaron que Tello no sancionó y que el VAR no llamó). El reel muestra los dos lados (ej. "Central ya ganaba 2-0").
4. **Cómo se recorta cada pedazo** (grabaciones de pantalla del celular): solo la zona del video, sin botones, barra del celular, nombre de la cuenta ni subtítulos automáticos de la app; si el video de la app vuelve a empezar (loop), cortar ANTES del salto (revisar cuadro a cuadro). Nunca unir dos grabaciones distintas en un mismo pedazo (no se puede asegurar la sincronía).
5. **Composición vertical:** recorte ajustado a la cara o a la jugada → panel a lo ancho (1080 px) sobre el mismo video desenfocado y oscurecido, con zoom lento que se va cerrando (`zoompan z=1+0.2*on/N`, centrado en la cara o en la acción) para que el encuadre cambie siempre. La cara queda en la mitad de arriba (panel subido si hace falta) para que el subtítulo karaoke no la tape. Receta: `crop=W:H:X:Y,split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];[b]scale=2160:-2,zoompan=...:s=1080xH':fps=30[fg];[bg][fg]overlay=0:Y'`.
6. **Audio:** se arma UN audio combinado: frase de Mui → 0,6 s → audio del pedazo (loudnorm −18) → 0,6 s → … ; cada escena del JSON lleva `"inicio"`/`"fin"` exactos de ese audio combinado (el generador lo corta así y queda sincronizado). Las escenas de clip llevan `"video": "<pedazo vertical>.mp4"`, su texto entre «comillas» (sale como subtítulo) y `"credito": "Video: <persona> vía <cuenta>"` (imágenes de TV: "Imágenes: <canal> · vía <cuenta>").
7. **Fotos de las escenas de Mui:** cuadros del mismo clip compuestos en vertical (PNG 1080x1920, panel sobre fondo desenfocado), nunca un cuadro chico ampliado 5 veces. Momento de cine en la frase más fuerte de la persona (destello en "es roja").
8. **Dónde se arma:** los clips son de terceros → NUNCA al repo público. Todo va en `lotes/privado/<id>/` (está en .gitignore: pedazos, audio combinado, cuadros y el JSON `reel.json`) y se renderiza en la sesión de Claude con `python3 scripts/guineo/generar.py lotes/privado/<id>/reel.json <salida>` (rutas de imágenes y audio relativas a `lotes/`; ojo: el lote debe estar en `lotes/` o las rutas deben resolverse desde ahí). Al repo solo sube el audio de Mui (`lotes/audio/NN.m4a`, commit "[skip ci] audios") y el borrador .md.
9. **Entrega:** mp4 + portada + textos SEO de las 3 redes, avisando que lleva voz e imágenes de terceros (posible reclamo, sobre todo en YouTube).
Modelo: reel de Davoo Xeneize (07/12) — borrador en lotes/borradores/2026-12-07-davoo.md.

## Conector API-Football (07/12)
- Código en `mcp/api-football/` (Cloudflare Worker, MCP sin estado, SDK v2). Despliegue con la Action "Desplegar conector API-Football" (requiere secretos API_FOOTBALL_KEY, MCP_ACCESO y CF_API_TOKEN con permisos de Workers y KV).
- Cuando esté conectado, los agentes usan sus herramientas `futbol_*` para resultados, goleadores con minuto, alineaciones, tablas y escudos ANTES de buscar en la web. Plan gratis: 100 consultas/día (reinicio 19:00 Ecuador); usar el caché y no repetir consultas.

## CONVERTIR VISTAS EN SEGUIDORES (Mui, 07/12 — OBLIGATORIO en todos los agentes y conversaciones)
Dato: 83 mil vistas en Facebook/Instagram dejaron +2 seguidores y casi 0 comentarios; TikTok convierte ~30 veces mejor. La prioridad es que nos sigan y comenten.
1. **Cierre con invitación a seguir SIN adelantar temas:** la última frase (o la penúltima, antes de la pregunta) invita a seguir a Guineo Comunicaciones según DE QUÉ TRATÓ el video. Ejemplos (CAMBIAR la frase en cada video, nunca repetir la del día anterior):
   - Historias: "Sigue a Guineo Comunicaciones para más historias como esta." / "…si te gustan las historias que no te contaron."
   - Recuerdos/efemérides: "Síguenos para recordar más partidos como este." / "…para revivir noches como esta."
   - Partidos/noticias: "Síguenos para enterarte de partidos como estos." / "…para no perderte lo que hacen los nuestros afuera."
   - Polémica: "Síguenos para más polémicas como esta."
   Nunca prometer un tema concreto que todavía no tenemos ("mañana te cuento X"), y nunca "síguenos" a mitad del video.
2. **Preguntas cerradas que se respondan con un toque (desde el 24/12, sin SÍ/NO en pantalla ni en la descripción):** la pregunta final se contesta con sí/no, A/B o un emoji, y la opción va escrita en pantalla y en la descripción (ej. "🔵 si entraba el cabezazo · 🔴 si igual perdían"). Nada de "¿qué opinas?" abierto.
3. **Primera línea de cada descripción de Facebook:** el nombre de la página y por qué seguirla (ej. "Guineo Comunicaciones: los ecuatorianos por el mundo, todos los días.").
4. **Series con nombre y número de capítulo** cuando el tema se repite (Legionarios de la semana, Guineo Rebobina, Guineo Animación): da motivo para seguir.
5. **Red principal = prioridad, NO exclusividad (Mui, 07/12):** todo se sube a TODAS las redes. La red principal (LigaPro y polémica local → TikTok; Enner, Boca, legionarios, fútbol argentino y animaciones → Facebook/Instagram) recibe el mejor horario, se publica primero y lleva el texto más trabajado y la respuesta a comentarios en la primera hora. El agente de noticias marca la red principal de cada tema. Máximo 3–4 reels por día por red para que no compitan entre sí.
6. **Horario:** publicar entre 12:00 y 18:00 (pico: domingo 16–17 h). Reacciones a un partido, apenas termina (el reel del travesaño, publicado esa noche, fue récord: 12 mil en 10 h).
7. **Primera hora:** recordarle a Mui responder cada comentario en la primera hora (sobre todo TikTok).
8. **Público:** hombres 35–44 años de Ecuador que también miran TyC, Olé y El Chiringuito: nostalgia, polémica, fútbol argentino y ecuatorianos afuera.
9. **Medir:** pedir a Mui la retención (dónde abandonan) de los 3 mejores y 3 peores reels por red para ajustar ganchos.

## Duración según datos de Facebook (Mui, 07/12 — reemplaza la regla de 25–35 s)
- Facebook, últimos 7 días: reels de 30–45 s promedian 1.623 vistas; los de 15–30 s, 570; los de 45–60 s, 684; los de más de 60 s, 404 (ventaja de 137 % para 30–45 s).
- Desde ahora: reels de noticias 30–40 s; Guineo Animación y Rebobina 40–45 s. Nunca menos de 30 s ni más de 45 s salvo que Mui lo pida.
- YouTube, reel del travesaño: 57,8 % se quedó a mirar (meta >55 % cumplida). Repetir la fórmula: clip real de la jugada en los primeros segundos + publicación la misma noche.

## Fuentes vetadas: Alfonso "Pocho" Harb y Radio Centro (Mui, 08/12 — OBLIGATORIO para TODOS los agentes)
- NUNCA citar a Alfonso "Pocho" Harb ni reproducir NADA que venga de él (opiniones, anécdotas, datos, juicios), ni de nadie de Radio Centro.
- Si una nota de prensa se apoya en él (ej. El Universo y Studiofutbol sobre Jefferson Camacho citan su post), esos datos se descartan aunque los repita el medio; se usan solo los datos que el medio da por cuenta propia o que confirma otra fuente (Extra, Vistazo, Wikipedia, Transfermarkt…).
- Antes de usar una anécdota, revisar de dónde sale; si el origen es Harb o Radio Centro, fuera.
- **Radio Redonda también (Mui, 21/12/2026):** "saca la Radio Redonda de toda fuente". Nunca se nombra ni se cita a Radio Redonda: ni en pantalla (créditos, autor de una cita), ni en la voz, ni en los textos SEO o borradores. Si una cita viene de una entrevista en esa radio, se atribuye solo a la persona y al medio escrito que la publicó (ej. El Comercio), o se deja fuera.

## Portadas distintas en el mismo día (Mui, 08/12 — todos los agentes)
- Dos reels del mismo protagonista el mismo día NO repiten la foto de portada (el 82 de Pacho salió con la misma de la previa 77 y Mui pidió cambiarla). Revisar las portadas de los reels de HOY antes de elegir.
- En un post-partido, preferir la foto con la camiseta del club del partido y el dorsal a la vista (Pacho PSG: "FC Salzburg gegen Paris Saint-Germain UEFA Champions League 50.jpg", sin "foco": sale el 51 de PACHO). Ojo: en esa foto la cara de frente es de otro jugador del PSG; Pacho está de espaldas con el 51.

## Publicar en Metricool: SOLO lo que Mui nombra (Mui, 08/12 — todos los agentes)
- Cuando Mui pide "postéalos/publícalo", se publica ÚNICAMENTE el reel que ella nombró, nunca otros "por si acaso" (el 08/12 se programó también el de Caicedo sin que lo pidiera y hubo que pasarlo a borrador).
- Metricool tiene cupo limitado: cada post programado cuenta. Ante la duda, preguntar qué reels y en qué redes antes de programar.
- La API de Metricool no permite borrar: para frenar un post se pasa a borrador ("draft": true) y se le avisa a Mui que lo borre en la app. La API tampoco muestra cuántos usos quedan.

## Ideas 3D de Finn (@finnardley) "Top 1% 3D Animations With Claude + Blender" (Mui, 09/12) — referencia para TODOS los agentes
Lo que Mui pidió sumar. Fuente: artículo de Finn en X (capturas de Mui, 09/12). Su kit "finn-x-blender-mcp.zip" (finnvault-56v.pages.dev) es un plugin de terceros: NO está instalado; Mui lo descarga y nos lo pasa para revisarlo antes de instalarlo (Claude → Plugins → Add → Upload Plugin). Requiere Blender + Blender MCP abiertos en su laptop, así que solo funciona en chats de la app de escritorio, no en las tareas programadas en la nube.
**Formatos 3D que pegan ahora (adaptarlos al fútbol):**
- Frame 1 en plena acción, cero intro (Zack D. Films) → ya es nuestra regla del primer cuadro.
- Estilo cómic/pictórico con ángulos dramáticos (Zelva) y personajes 2D dentro de mundos 3D (Ricks Clips) → para Guineo Animación y Rebobina.
- Narración oscura con empujes lentos de cámara (fern), líneas blancas de llamada y mapas limpios (LEMMiNO), titulares de diario y paralaje 3D de fotos (MagnatesMedia).
- Despieces y cortes etiquetados (Jared Owen) → "rayos X" de una camiseta, un balón o un estadio.
- Globos de vidrio y rutas que brillan sobre mapas (neo) → viajes de legionarios ecuatorianos.
**Plantillas que encajan con Guineo:** "case file" de detective (la página se desliza y revela el dato), escaneo HUD, mesa de luz, titulares de diario, marco de TV retro (ya lo usa Rebobina), objeto héroe oscuro con llamadas blancas, mesa táctica de guerra con fichas que se mueven (pizarra 3D de una jugada), ruta en mapa, paralaje 3D de foto, comparación "versus", barras 3D que suben (estadísticas), cuenta de multitudes, y "widgets" de 3 s para retener (huella, escaneo de mapa, código de 6 dígitos, pantalla de celular, título que se rompe como vidrio).
**Ángulos de gancho de canales chicos:** "cómo un [algo común] se vuelve [algo increíble]" (Dig Deep 3D), "el error de todos los días" (cove3D), construcciones históricas en time-lapse (BuildUp 3D: ej. el Capwell o el Monumental en el tiempo).
**Mientras no haya Blender:** se imitan con lo que ya tenemos: paralaje 2.5D con profundidad (animar.py), cinecode/three.js, jugadas tv/retro y gráficos de generar.py. Nunca copiar sus videos ni guiones; solo la idea del formato.

## Emojis en los gráficos (09/12)
- La fuente de los gráficos NO tiene emojis: "✅ SÍ · ❌ NO" sale como cuadros vacíos. En textos de gráficos (titular, pie, sobre) escribir solo "SÍ · NO" o "A · B"; los círculos de color se dibujan aparte. Los emojis solo van en las descripciones SEO.
- Publicar con Metricool necesita un enlace público al mp4. Si el reel lleva clip de terceros no va al Release público: se sube a Drive de Mui y ella activa "cualquier persona con el enlace" (Claude no puede hacerlo), o ella lo sube a mano.

## Voz clonada completa y Metricool desde la tarea de la mañana (09/12)
- Mui pidió el lote del 09/12 TODO con su voz clonada y programado en Metricool. Chatterbox tardó 49 min para 9 frases (un reel): 27 frases en una sola corrida pasan los 70 min de la Action y se pierde todo. Con voz clonada completa: UN reel por corrida (máx. ~10 frases), uno tras otro (la concurrencia "generar-reels" deja solo una corrida en cola).
- Nunca dejar "credito" de relleno ("clip pendiente") en el JSON: se imprime en el video.
- Las tareas programadas en la nube no pueden crear Releases (403): el mp4 corregido en la sesión se sube a lotes/borradores/AAAA-MM-DD/ con [skip ci] y Metricool lo toma por raw.githubusercontent.com.
- Metricool (marca 7695435, America/Guayaquil): redes conectadas YouTube, Instagram y TikTok (Facebook NO). TikTok exige "title" en tiktokData.
- (Mui 09/12, a media mañana) Cambió de idea: "dame los guiones y yo los grabo, y dejas los reels aquí y yo los subo". Las 3 publicaciones de Arsenal-Madrid con voz clonada en Metricool se pasaron a borrador (Mui las borra en la app). Cuando Mui graba, el agente genera con su audio y le entrega el mp4 en el chat; no programa en Metricool salvo que ella lo pida de nuevo.

## Voz clonada ec-v5 (Mui, 09/12 — todos los agentes)
- Referencia nueva `scripts/guineo/voz/mui-ref.wav`: 18 s limpios de su grabación del 09/12 (audio 86), con su acento de la costa sur (Machala). Si suena con otro acento, cambiar la referencia por una grabación suya reciente, nunca subir exaggeration.
- Cada toma sale con más claridad y volumen: highpass 75 Hz, −2 dB en 250 Hz, +3 dB en 3,2 kHz, de-esser, compresor suave y loudnorm −16 LUFS; además sigue 5 % más grave.

## Fin del modo manual: el agente sube los audios y genera (Mui, 10/12 — todos los agentes, reemplaza "Modo manual" del 25/11)
- Mui: "A menos que yo te pida el código nada más, siempre sube los audios y genera los reels."
- Cuando Mui manda sus audios, el agente los sube a lotes/audio/NN.m4a, pone el lote en lotes/actual.json (con "inicio"/"fin" sacados de sus pausas o del transcriptor), lo sube, espera el Release, revisa las hojas de contacto y entrega/programa. Solo si Mui pide "el código nada más" se vuelve a la entrega manual (JSON para pegar).
- Si Mui sube archivos ella misma con "Add file → Upload", el commit no lleva [skip ci] y lanza una corrida con el lote viejo: recordarle usar el mensaje "[skip ci] audios" o dejar que los suba el agente.

## Reglas del agente de noticias (Mui, 10/12)
- MODO AUTOMÁTICO por regla normal: el agente genera los reels en GitHub (lotes/actual.json → Action → Release), revisa la hoja de contacto y entrega mp4 + textos SEO de las 3 redes. Solo si Mui pide "solo el JSON" entrega el JSON para pegar. (Reemplaza el "modo manual" del 25/11.)
- Las instrucciones fijas del agente están en su tarea programada, y una corrida del agente no puede reescribir su propia tarea: si Mui cambia una regla en el chat del agente, el agente la anota aquí el mismo día (esta sección manda sobre la tarea programada) y Mui puede pedir en un chat normal que se actualice la tarea.

## Rivales en el mismo reel (Mui, 11/12 — todos los agentes)
- No mencionar a un club rival (Barcelona SC ↔ Emelec, y rivalidades parecidas) en un reel cuyo tema no lo necesita. Ej.: en el reel de las elecciones de Barcelona SC se quitó la frase de la asamblea de Emelec.
- Sí se pueden juntar cuando el tema es comparativo de verdad (rendimientos, tablas, varios equipos en la misma situación).
- Si el otro club tiene su propia noticia (ej. Emelec y su votación de la SAD el 26/12), proponerla como reel aparte.

## El Oro primero (Mui, 11/12 — todos los agentes)
- Guineo es de Machala, El Oro: cuando un protagonista es orense (ej. Carlos Cueva, "empresario orense", en la lista de Verduga), se dice en la voz y se resalta en pantalla. Buscar y proponer también temas de El Oro (clubes, deportistas, dirigentes orenses).

## Escritura sin repeticiones (Mui, 11/12 — todos los agentes, guiones, gráficos y SEO)
- En un mismo reel NO repetir la misma palabra en frases seguidas (ej. "año… año", "final… final"). Cambiar por sinónimo o reescribir la frase.
- Un nombre (jugador, club, técnico) no se repite frase tras frase: alternar con el apellido, el apodo, el cargo o un pronombre.
- Clubes con apodos habituales, siempre alternados: Barcelona = el Ídolo, los toreros, el canario, el amarillo · Emelec = el Bombillo, los eléctricos · Liga de Quito = los albos, la U · Independiente del Valle = el Valle, los rayados · U. Católica = el Trencito Azul, los camaratas · Aucas = Papá Aucas, los orientales · Deportivo Cuenca = el Expreso Austral, los morlacos · El Nacional = los puros criollos, el Bi · Orense = el Bananero, los orenses · Delfín = los cetáceos · Macará = la Celeste, el Ídolo de Ambato · Boca = (no usar "Xeneize", Mui 18/12) · River = el Millonario · Real Madrid = el Merengue, los blancos · FC Barcelona = el Barça, los culés. Si no conoces un apodo seguro, usa "el club", "el equipo" o la ciudad; nunca inventes apodos.
- No redundar: cada frase aporta un dato nuevo. Nada de repetir en la voz lo que ya dijo la frase anterior, ni que el título del gráfico copie palabra por palabra la frase hablada (el gráfico resume en 3–6 palabras distintas).
- Antes de entregar o generar, el agente relee el guion completo buscando palabras repetidas en frases contiguas y las corrige.

## Agente de noticias: imágenes, dibujos y clips (Mui, 11/12 — manda sobre el prompt fijo)
- **Pedir antes de generar:** al presentar los temas del día, el agente le pide a Mui en UN solo mensaje lo que falta para cada reel: fotos (de quién o de qué), clips (qué jugada, ej. "la atajada de Quintana", "la vuelta olímpica") y capturas. No genera un reel de partido sin pedir antes el clip de la jugada clave.
- **Dibujos con Cloudflare sí puede:** si falta una imagen y Mui no la tiene, el agente sube `lotes/dibujos/<id>.json` (Action "Dibujos", ver sección Cloudflare) con "referencias": [] y caras no visibles, espera el Release "dibujos-…" y usa esas imágenes. Cupo ~15 por día (se renueva 19:00 Ecuador): máximo 3–4 dibujos por reel.
- **Clips:** el agente en la nube NO puede descargar videos (YouTube y X bloqueados). Opciones, en este orden: (1) Mui le manda una grabación de pantalla o el mp4 y el agente lo sube a lotes/img/<id>/ y aplica el "estilo Guineo para clips"; (2) si solo hay enlace, se lo dice a Mui de entrada para que lo pida en el chat con la laptop conectada. Nunca entrega un reel de goles o atajadas sin clip sin avisarle antes.

## Carpeta Descargas y clips en todos los agentes (Mui, 11/12)
- La carpeta conectada se guarda por conversación (límite de la app de Claude, no de nosotros): en cada chat nuevo hay que conectarla una vez. Por eso, si un agente tiene herramientas `mcp__remote-devices__*` y la laptop está prendida, primero revisa `get_device_info`: si `Downloads` NO está conectada, la pide UNA sola vez con `device_request_folder_access` (ruta `C:\Users\mfonf\Downloads`, motivo "bajar los clips del reel") en vez de pedirle a Mui que la agregue a mano.
- Con la carpeta conectada, CUALQUIER agente usa el buzón `claude-descargas` (skill descargar-videos) para bajar, recortar y usar el clip con el estilo Guineo; no le pasa el trabajo a otro chat.
- Si no hay herramientas de la laptop o está apagada, se lo dice a Mui al presentar los temas (no al final) y le ofrece: grabación de pantalla o prender la laptop.

## Buzón de descargas: modos nuevos (11/12)
- `descargador.bat` de la laptop ahora baja video en máx. 720p (antes bajaba 1080p o más: un video salió de 1,9 GB).
- `baja URL` → versión 360p liviana para buscar el minuto exacto (hoja de contacto con ffmpeg).
- `tramo 9:55-12:59 URL` → solo ese pedazo en 720p. Flujo para partidos largos: `baja` → ubicar segundos → `tramo` → recortar con el estilo Guineo. El chat solo acepta archivos de hasta 400 MB.
- Búsquedas `ytsearch1:` traen cualquier cosa (trajeron "Netlife Player's Cup" y la final de 2025): mejor poner marcador y año exactos ("1 (4)", "2026") o pegar el enlace.

- lotes/img/capturas/molestina-supercopa.png: captura de X de José Alberto Molestina (FEF no define rival de IDV en Supercopa 2027), enviada por Mui 11/12. Crédito: "Captura de X · José Alberto Molestina".

## Portada SIEMPRE (Mui, 11/12 — todos los agentes)
- Todo reel de noticias lleva portada. NUNCA escribir `"portada": false` en lotes/actual.json (ni copiarlo de un JSON anterior): el generador convierte sola la escena 1 en portada. Solo se quita si Mui lo pide para ese reel.

## Legionarios (Mui, 11/12)
- Lista completa de ecuatorianos en el extranjero 2026-27 en scripts/guineo/LEGIONARIOS.md. Usarla para los reels de legionarios del fin de semana (confirmar club y partido en la web antes).

- lotes/img/el-oro-u13/ (equipo, equipo-2, copa, entrenador): fotos de FEDEORO (@fedeoro100) del bronce de la selección U13 de baloncesto de El Oro en el Nacional de Federaciones (Cuenca, 11/12/2026). Crédito "Foto: FEDEORO". Son menores: usarlas solo en notas de su logro, sin nombres de los chicos.

- Audios de Mui: numerados en orden (último usado: 99, 12/12). El siguiente es 100.

## Números en cifras (Mui, 12/12 — todos los agentes)
- En guiones, textos en pantalla, subtítulos y SEO, todo número va en cifras (1, 2, 67, 70-52, 3-0), nunca en letras (uno, dos, sesenta y siete). Se lee más fácil.
- Si la voz clonada leyera mal una cifra, se usa el campo "dicho" con la palabra solo para la voz; el "texto" (lo que se ve) sigue en cifras.

## Audios de Mui por número (12/12)
- Los audios de Mui se numeran correlativos: el último fue 94; 95 legionarios, 96 river-central, 97 bolivar, 98 el-oro-u13, 99 alianza-lima. Al pasarle guiones, dar el número que tendrá cada audio.
- Con audio grabado, las escenas NO llevan "voz": "mui" (eso activa la voz clonada); se cortan con "inicio"/"fin" o por pausas.

## Previas con hora (Mui, 12/12)
- Toda previa de partidos (legionarios, finales) lleva DÍA y HORA de Ecuador de cada partido ("SÁB 10:00"), salvo que la narración ya diga "hoy" (entonces basta la hora). Aunque Mui no lo diga en su audio, en la escena donde menciona el partido va el campo "hora": "SÁB 12:30" en la escena del JSON: el generador lo pone en grande, en una caja de color, justo encima del subtítulo de su narración. También puede ir en la franja. Si las fuentes no coinciden, usar la de un medio ecuatoriano (Extra, Expreso, El Universo) o la que cuadre con la hora oficial del país sede, y avisar a Mui de la duda; no quitar la hora.

## Mejoras del 12/12 (Mui: "mejora los reels usando todas las habilidades")
- **Revisor automático `scripts/guineo/revisar_lote.py`** (habilidades karpathy-guidelines + ponytail: metas verificables, mínimo código): convierte las correcciones de Mui en chequeos. Corre en la Action ANTES de la voz clonada (si hay un ERROR —foto que no existe, "Guineo Deportes", Xavi sin Chavi, fuente vetada, crédito de relleno— frena ahí y no se pierden 49 min de Chatterbox) y lo corre cualquier agente antes de entregar. Los AVISOS (duración, números en letras, palabras repetidas en frases seguidas, invitación a mitad, pregunta abierta o sin opciones, emoji en gráficos, decimales con punto, escudos que faltan, partido sin hora, rivales juntos, clip sin crédito) se corrigen antes de generar o se dejan si son a propósito. Cada corrección NUEVA de Mui se agrega también como chequeo aquí, si se puede revisar en el JSON.
- **Gráfico `estadisticas`** (habilidades football-docs + dataviz): barras partidas local | rival para posesión, remates, al arco, xG, atajadas, córners, pases buenos, faltas, tarjetas (máx. 5). Acepta `"filas"` o directamente `"api"` = response[] de `/fixtures/statistics` de API-Football (lo convierte solo). Reglas de football-docs: un dato `null` no es cero (esa fila no sale) y se respeta el formato ("58%", "1.84" → "1,84"). Reglas de dataviz: barras finas con punta redondeada y 2 px de aire, valores en tinta de texto (el mayor resaltado con el color del reel, salvo faltas/tarjetas), y si los colores de los dos equipos se parecen (ΔE OKLab < 15, ej. Liga blanco vs Emelec blanco) el rival pasa a su `"color2"` o a gris. Escudos de los dos o de ninguno. `"fuente"` sale abajo ("Datos: API-Football").
- **Gráfico `tabla`**: tramo de la tabla (máx. 8 filas: posición, equipo con escudo, puntos, DG) con la fila de `"destacar"` en el color del reel. Acepta `"filas"` o `"api"` = un grupo de `standings[][]` de `/standings`. Escudos de todos o de ninguno.
- **Pregunta cerrada en pantalla (ANULADA el 24/12 para SÍ/NO; solo A/B con nombres):** en la última escena, `"opciones": ["SÍ", "NO"]` dibuja dos píldoras con círculo de color (sin emojis). Van debajo del subtítulo (o arriba si la tarjeta bajó por la cara).
- **Botón "SÍGUENOS"** (pendiente del 27/11): sale solo en los últimos 3 s del reel, arriba a la derecha, con rebote, latido y clic. `"boton": false` en el reel lo quita.
- **Escudo de Barcelona SC automático:** si un equipo se llama "Barcelona"/"Barcelona SC" y no trae `"escudo"`, el generador usa `Barcelonasc.png` (regla del 06/12 ya no depende del agente). FC Barcelona sigue siendo `fc-barcelona`.
- **Aviso de duración** del generador actualizado a 30–40 s (antes avisaba solo pasado 36 s).
- PROMPT-JSON-REEL.md: corregido el ejemplo que usaba `barcelona.png` y agregados los gráficos nuevos.

## Remotion en todos los reels (Mui, 13/12 — OBLIGATORIO en TODOS los agentes y conversaciones)
Repo: github.com/remotion-dev/remotion (videos con React). Mui: "usa herramientas de Remotion en todos los reels de Guineo, no solo en la animación".
- **Qué hace Remotion en cada reel (la capa gráfica):** subtítulos kinéticos palabra por palabra sincronizados con los tiempos de whisper (palabra clave en el color del club), gancho de los primeros 3 s con entrada animada (golpe, sacudón, letras que caen), marcadores tipo TV, gráficos `estadisticas` y `tabla` animados, reloj del partido, mapas o rutas, hora de las previas, placa final y botón "SÍGUENOS", transiciones entre escenas.
- **Movimiento de Cinetic (Mui, 17/12, "sí, a todos los reels"):** github.com/Leonxlnx/cinetic (MIT). Su kit de curvas está en `remotion/src/cinetic/motion.ts` y se usa en TODOS los reels:
  - La **portada** ya no es una placa quieta: se anima en Remotion (`src/Cinetic.tsx`), pero se ve COMPLETA desde el fotograma 0 (gancho sin fundido). Se mueve con brillos que cruzan el titular, la trama de puntos que late, las palabras del pie que laten de a una, el subrayado que se dibuja y la salida del bloque al final.
  - La **cifra** cae y aterriza con un golpe, un anillo de luz y un brillo; cuenta hasta su valor (salvo años y en la escena 1); el texto sube letra por letra.
  - **Fichas** de la cifra (campo `fichas`, ver PROMPT-JSON-REEL.md): caen de a una desde arriba, en su propio carril y sin tapar nada, cuando la voz las nombra, con sonido de caída sintetizado (no se usan sonidos del catálogo de Cinetic: tienen otras licencias).
  - **Fotos:** zoom en escala logarítmica, paneos que también empujan y una deriva lenta de cámara en mano: ninguna imagen queda congelada; el recorte nunca deja ver bordes.
  - Si Remotion falla, el reel sale como antes (placas de Python) y avisa. Prueba del 17/12 con el reel de Deyverson (revisión de ritmo de Cinetic, `tempo.py`): tramos quietos de 2,5 s, 2,3 s y 1,8 s pasaron a 2 de 1 s; cuadros con movimiento fuerte de 37 % a 52 %.
- **Qué NO hace:** no reemplaza `generar.py` ni `animar.py` ni la plastilina, los clips, las fotos ni la voz. La capa sale con fondo transparente (ProRes 4444 o WebM con alfa) y ffmpeg la monta encima del video de siempre. Así no se rompe lo que ya funciona.
- **Estilo:** el de siempre de Guineo (colores del club, escudos de los dos o de ninguno, números en cifras, caras nunca tapadas, sin emojis en gráficos). Todo gráfico sigue pasando por la habilidad arte-y-gifs.
- **Medir:** comparar retención y "se quedaron para mirar" de los reels con capa Remotion contra los anteriores; si un recurso de Remotion baja la retención, se quita y se anota aquí.
- **Licencia:** gratis para individuos y equipos de hasta 3 personas, incluso para uso comercial; con 4 o más personas se paga licencia de empresa (en Remotion 5.0 también cuentan freelancers y fundadores). Si Guineo llega a 4+, avisar a Mui antes de seguir.
- **Costo de render:** necesita Node + Chromium en la Action; es más lento que ffmpeg. Renderizar solo la capa (no el video entero) y reutilizar plantillas.
- **Estado (13/12): HECHO en `generar.py`** (todo reel que pasa por generar.py). Proyecto en `scripts/guineo/remotion/` (`src/Capa.tsx` = plantillas; `render.mjs` = render a PNG transparentes; `npm run studio` para verlas en el navegador). Plantillas: (1) subtítulos karaoke: toda la frase centrada y la palabra que suena salta y va en el color del reel; cifras siempre en color; (2) gancho: el primer subtítulo entra grande con golpe y sacudón; (3) `"hora"` cae con rebote y late; (4) `"opciones"` SÍ/NO saltan una tras otra y laten; (5) botón SÍGUENOS con rebote, mano y clic. Campo nuevo opcional por escena: `"resaltar": ["palabra"]` pinta esa palabra en color. `"remotion": false` en un reel lo apaga (o `GUINEO_REMOTION=0` en la Action). Si Remotion falla, el reel sale con los subtítulos de siempre y la corrida deja un AVISO. PENDIENTE: `animar.py` (Guineo Animación) y el SRF todavía no llevan la capa.
- **Tiempo medido (13/12, reel de 37 s, máquina de 2 núcleos):** sin capa 1 min 4 s; con capa 2 min 36 s (+92 s: dibujo de la capa 86 s + montaje 20 s, menos los subtítulos que ya no dibuja PIL). En la Action (repo público, 4 núcleos) se estima +50–60 s por reel y +20–30 s una vez por corrida (instalar Remotion). La corrida imprime "Capa Remotion: … s" y "Montaje …: … s" para confirmar.

## Hora repetida en la tarjeta de partido (13/12, reel IDV vs Barcelona)
- Si la escena usa la tarjeta `"partido"` con `"hora"`, NO se pone además `"hora"` a nivel de escena: la píldora grande sale repetida y tapa el pie de la tarjeta (estadio y fecha). La hora grande de escena es para escenas SIN tarjeta de partido. revisar_lote.py lo avisa.
- Tiempo real de la primera corrida con capa Remotion (reel de 40 s, 5 frases clonadas): corrida completa 19 min 53 s = preparar 2 min + Chatterbox 14 min 24 s + generar 3 min 6 s (de eso, capa Remotion 37 s + montaje 18 s) + instalar Remotion 7 s. Remotion suma ~1 min por reel en la Action.

## Independiente del Valle NO es SAD (Mui, 13/12/2026)
- Nunca presentar a IDV como ejemplo de Sociedad Anónima Deportiva ni de club-empresa en guiones, informes o SEO. Es un club con gestión privada, no una SAD.
- Informe especial SAD: casos aprobados → éxitos: Brighton, Girona, Atlético de Madrid, Botafogo 2024, U. Católica de Chile (Cruzados SADP) + Golden State Warriors; fracasos: Botafogo 2026, Parma, Rangers, Bury, Málaga + Seattle SuperSonics. Formato 16:9 horizontal.
- **Regla general (Mui, 13/12, "a futuro"):** evitar que las cosas se tapen entre sí, salvo que sea el fondo del video. Hecho en generar.py: si la escena trae tarjeta `"partido"` con hora, la `"hora"` de escena se omite sola; si la píldora de hora cae sobre una tarjeta, baja debajo del subtítulo (y si no hay lugar, se omite con aviso); las opciones SÍ/NO de arriba bajaron a y=275 para no rozar la etiqueta de la marca. Cualquier solape nuevo que se vea en la hoja de contacto se corrige en el generador, no a mano en cada reel.
- Título del informe SAD: "¿SALVACIÓN O CONDENA?" (no "trampa": suena ofensivo para quienes proponen la SAD). Regla general: en temas polémicos, títulos y ganchos sin calificar de mala fe a ninguna de las partes.
- Paleta del informe SAD y de informes especiales (Mui, 13/12/2026): la etiqueta "INFORME ESPECIAL" y el título van en VERDE y NEGRO (la idea aún "verde", guineo inmaduro); la parte de CONCLUSIONES va en AMARILLO y NEGRO (guineo maduro). Barcelona: amarillo y negro; Emelec: azul y plomo. Cada club que aparezca usa sus propios colores (Brighton azul/blanco, Málaga celeste/blanco, Botafogo negro/blanco, etc.).
- Audio del informe SAD: lotes/audio/informe-especial.m4a (toma completa de Mui, 8:12, con repeticiones), informe-especial-correcciones.m4a (3 frases corregidas) e informe-especial-final.m4a (montaje limpio, 5:33: últimas tomas + correcciones). Transcripción: rama cinecode-out, cinecode/out/informe-sad/.
- OJO ESCUDOS (Mui, 13/12/2026): lotes/img/escudos/universidad-catolica.png y catolica.png son de la U. CATÓLICA DE ECUADOR (U celeste). La Universidad Católica de CHILE (Cruzados) es otro club: su escudo debe llamarse u-catolica-chile.png. Nunca usar el de Ecuador para Chile ni al revés; revisar país antes de poner cualquier escudo.
- Informe SAD: clip de la U. Católica de Chile = grabación de pantalla de Mui (TNT Sports, banderazo y formación en San Carlos de Apoquindo); Botafogo descenso = capturas de Mui (AS TV, Globo/@LSFUT, Santos 1-0 Botafogo). Material de TV: no va al repo público; solo con crédito en el video.
- Escudos de la Primera División de CHILE (enviados por Mui, 13/12/2026) en lotes/img/escudos/ con sufijo "-chile" para no chocar con clubes homónimos (ej. everton-chile.png ≠ everton.png de Inglaterra): audax, cobresal, colocolo, coquimbo, deplaserena, deportes_concepcion, deportes_limache, everton, huachipato, nublense, ohiggins, palestino, udechile, udeconcepcion, unionlacalera (+ "-chile") y u-catolica-chile.png.

## Pantallas tipo "diapositiva" en informes y videos largos (Mui, 13/12/2026)
- Nada de que todo el texto "surfee" (paneo lateral) siempre: variar la animación de entrada en cada pantalla (caída desde arriba con rebote, golpe de zoom, aparición letra por letra, barrido/máscara, deslizamiento desde un lado, giro corto, desenfoque a nítido). Nunca el mismo efecto en 2 pantallas seguidas.
- Enumeraciones (1, 2, 3 / uno, dos, tres): cada elemento aparece de a uno, sincronizado con la voz, cayendo desde arriba con sonido de caída/golpe.
- Al inicio (gancho y contexto) usar más clips y fotos en movimiento y menos pantallas de solo texto.
- Sigue valiendo: ninguna imagen igual más de 2,5 s y ningún elemento tapa a otro.
- Música de informes especiales (Mui, 13/12/2026): eligió el estilo "Noticiero" (electrónica moderna 108 bpm, Mi menor), compuesta con código, sin derechos: scripts/guineo/informe-sad/musica_synth.py (build('noticiero', duración)); muestra en lotes/musica/noticiero-guineo.wav. Mezcla: 55 % en el arranque sin voz, 15 % bajo la narración, 40 % en las pantallas de capítulo.
- Fondos de pantallas de texto (Mui, 13/12/2026): NO usar fondo negro todo el tiempo. El negro solo de forma puntual (p. ej. capítulos). Por defecto: imagen o clip del club del que se habla, opaco/desenfocado y teñido con su color para que no choque con las letras, o el escudo de Guineo Comunicaciones en marca de agua.
- Clips de un caso (Mui, 13/12/2026): debe verse el club del que se habla, no el rival (ej. Málaga vs. Dortmund: usar el gol y el festejo del Málaga, no jugadas del BVB).
- Biblioteca de fondos propios (sin derechos) en lotes/img/fondos/ (generador: scripts/guineo/informe-sad/fondos_gen.py): flujo-verde (ley/explicaciones), pizarra (táctica: qué es, patrones), rayos-amarillos (conclusiones), red-arco (fracasos/malas noticias), bokeh-estadio (historia/fechas). Combinación aprobada por Mui (13/12/2026) para TODOS los videos, evitando el negro: foto/clip del club opaco y teñido cuando se habla de un club; estos fondos propios para temas generales; escudo de Guineo en marca de agua para preguntas/cierres; negro solo en pantallas de capítulo.

- (14/12) lotes/img/capturas/javier-ruiz-noboa.png y javier-ruiz-noboa-vertical.png: captura del post de X de Javier Ruiz (@Jrnochi, 14/12/2026 08:13, "¡NOBOA DECLINÓ SU CANDIDATURA!"), enviada por Mui. Solo el texto (la imagen de TV de Ecuavisa NO va al repo). Crédito: "Captura de X · Javier Ruiz (@Jrnochi)".
- (14/12) Dibujos de Cloudflare reutilizables en lotes/img/reels-1412/: taxis (plantel en buzo amarillo bajando de taxis frente a un estadio andino), tension (hinchas rojo y amarillo de espaldas, con las manos en la cabeza), urna (urna con cinta amarilla en la explanada vacía), maleta (maleta y pizarra en el banco de un estadio en el valle, al atardecer).
- (14/12, hoja de contacto) La fuente de los gráficos NO tiene la flecha "→" (sale como cuadro, igual que los emojis): en "texto"/"sobre"/"pie" usar "·" o palabras ("A", "Y DESPUÉS").
- (14/12) Una escena con captura de pantalla (foto con texto, ej. un post de X) va SIN gráfico encima ("grafico": {"tipo": "ninguno"}): la tarjeta "cita" tapó el texto de la captura.

## Transcribir clips de terceros (Mui, 15/12/2026)
- Desde el chat no se puede bajar el modelo de transcripción y no se permite subir el audio (ni cifrado) al repo público. Si no hay laptop conectada para el buzón ("texto URL"), pedirle a Mui de entrada capturas de la TRANSCRIPCIÓN de YouTube del video original (como hizo con Benedetto en Clank!): con eso y los cortes de cámara se ubica el tramo exacto.
- Las voces (clon de Mui + Andrea) se generan en la Action Cinecode con un JSON sin material de terceros (lotes/voces/<id>.json) y el reel se arma en la sesión con generar.py (lote en lotes/privado-<id>.json, excluido de git).

- **Franco Posse es URUGUAYO** (Mui, 15/12/2026): algunos medios (Primicias, El Universo, futbolecuador) lo ponen como argentino; en guiones y SEO va siempre "uruguayo".
- Dibujos reutilizables en lotes/img/reels-1512/: posse-gol (delantero de celeste festejando de espaldas), posse-sobre (sobre con dinero y contrato), eryc-festejo (delantero de rayas azules y blancas de rodillas), eryc-penal (ojo: el balón está en el círculo central, no sirve como penal), granda-microfono (dirigente de espaldas ante micrófonos), granda-sillas (6 sillas y 2 balones, "último cupo").
- (15/12, hoja de contacto) En tarjeta `marcador` el amarillo de Barcelona SC (#FFD100) deja el nombre blanco ilegible: usar `"color": "#1A1A1A"`. "Macará ya…" el clon lo pega ("Macaraya"): no poner "ya" justo después de Macará. En la escena con `"opciones"`, un dibujo con `"foco"` sube la cabeza y las opciones la tapan: ahí va sin "foco".
- **Transcribir clips en la sesión de la nube SÍ se puede (15/12, reemplaza la limitación de "Transcribir clips de terceros"):** Whisper small (CTranslate2 int8, MIT) está en npm en 4 partes: `npm pack @skillninja/shortmovie-telop-model-p0` … `-p3`, se unen los `model.bin.part0..3` en `model.bin`, se compara con `model.sha256` y se usa con `faster-whisper` (pip) pasando el audio como arreglo numpy a 16 kHz. Da el segundo de cada palabra sin subir el audio de terceros a ningún lado. Ojo: escribe mal "Emelec" y "Enner"; corregir a mano.
- **Reel con clip de terceros en la nube (15/12, modelo Enner-Emelec):** voces en la Action Cinecode (clon + Andrea con sus tiempos en andrea.json) y montaje en la sesión con generar.py reemplazando `generar.voz`; Remotion funciona con `REMOTION_CHROME=/opt/pw-browsers/.../chrome-headless-shell`. Sin clave de Pixabay: todas las escenas llevan "foto" o "video".

## Guineo Animación · Al toque (Mui, 16/12/2026)
- Formato de noticia en animación plana 2D, inspirado en el ritmo de Banana News pero con identidad propia: guineo verde con camiseta amarilla #10 (no su banana ni sus frases). Frase fija: "Te lo contamos al toque".
- Motor: `scripts/guineo/al_toque/motor.py guion.json salida.mp4` (pycairo + ffmpeg, 1080x1920, 30 fps). Guiones en `scripts/guineo/al_toque/guiones/`.
- Titular de hasta 5 palabras por pantalla, palabra clave en caja amarilla; escenario y escena cambian en cada frase; contadores, etiquetas que caen con golpe, flash en cada corte.
- Los tiempos dentro de `p` (tags, podios) son RELATIVOS al inicio de la escena.
- Voz: Mui clonada (gancho, "al toque", pregunta cerrada y cierre) + Andrea (datos). Música Noticiero baja + SFX. Duración 40–45 s. Nada se tapa; nunca fondo liso gris o negro.

### Corrección Mui (16/12/2026): Guineo Animación sin mascota
- La sección se llama **Guineo Animación** y así se queda (nada de "Al toque" como nombre). No se usa mascota (ni el guineo con camiseta).
- Mui pide más profundidad: movimientos de cámara con parallax/3D, luces y sombras, colorimetría cuidada y dibujos más detallados.
- Muestras de estilo en `scripts/guineo/animacion/estilos/` (three.js `3d.html?m=noche|miniatura`, canvas `2d.html?m=ilustracion|papel`; `clip.py url salida.mp4 seg` renderiza a 1080x1920, ~1,6 s por cuadro en 3D). Las páginas cargan three desde `node_modules` (npm i three@0.170.0) y se sirven con `python3 -m http.server 8765`.
- (16/12) 9 estilos disponibles en `scripts/guineo/animacion/estilos/`: 3d.html?m=noche|miniatura, 3d5.html?m=toon|arcilla, 2d.html?m=ilustracion|papel, 2d5.html?m=pixel|comic|tiza. Todos leen `guion.json` (tiempos por palabra) y comparten la capa de gráficos `ui.js` (titular, tarjetas, contadores, SÍ/NO, cierre). Render: `clip.py URL salida.mp4 duración`, después se une el audio.
- Caras: personajes redondos genéricos (cabeza esférica, ojos grandes, sonrisa, cachetes); cada persona se distingue por pelo, camiseta y accesorios, nunca con la cara real. Foto oficial recortada en círculo solo si Mui la manda.
- (16/12, corrección Mui) Guineo Animación = historias insólitas e históricas del fútbol contadas como en la muestra de Banana News: TODO se mueve. Personajes animados (corren, festejan, gesticulan), objetos en acción (pelota, moneda, marcador), cambio de escena o de toma cada 2–3 s y cámara siempre en movimiento. Nunca una escena fija con tarjetas encima. Estilo base elegido: Cine 3D (3d.html, noche).
- (16/12) Primer Guineo Animación Cine 3D con movimiento total: `scripts/guineo/animacion/final-1930/` (h1930.html + uih.js + guion1930.json; sirve desde scripts/guineo/animacion/estilos con node_modules de three). Incluye personajes redondos animados (correr, festejar, patear, lamento), estadio Centenario con Torre de los Homenajes, pelotas de cuero, moneda, red que se infla, trofeo, papelitos y fuegos. Mezcla de audio en lotes/audio/final-1930-mezcla.m4a.
- (17/12, revisión del agente) Voz clonada: "y a uno le puede…" suena a "y aún no le puede…" (dice lo contrario) y "Conmebol" lo deforma: esas palabras no van en frases con "voz": "mui"; que las diga Andrea o escribirlas en pantalla. Antes de entregar, leer en el log de la Action lo que whisper entendió de cada toma elegida.
- (17/12) Dibujos y tableros reutilizables en lotes/img/reels-1712/: sorteo-mano (mano sacando un bolillo dorado), sorteo-hinchas (hinchas rojo y amarillo ante una pantalla gigante), puerta-mundial (5 jugadores corriendo a una puerta con luz), tri-cordillera (jugador de la Tri de espaldas ante un estadio y los Andes), morales-judo, morales-jaula y morales-cinturon. Los tableros con escudos o listas (bombos, grupos, cupos) se hacen con scripts/guineo/arte/tableros_1712.py (cambiar los datos del final); van como "foto" sin gráfico encima.
- (17/12) `scripts/guineo/arte/duelo_colores.py`: recolorea el duelo de 2 jugadores de espaldas con los colores de cualquier cruce (sirve cuando se acaba el cupo de Cloudflare). Listos en lotes/img/reels-1712/: duelo-aucas-catolica y duelo-bsc-city. El cupo de dibujos lo comparten TODOS los chats del día: si la Action da error, revisar primero "daily free allocation".
- (17/12) Escudos nuevos (de las láminas del sorteo que mandó Mui): `recoleta`, `montevideo-city-torque` y `libertad-paraguay` (OJO: `libertad.png` es Libertad de Loja, Ecuador; el paraguayo es `libertad-paraguay.png`).
- (17/12) Capturas de transmisión que manda Mui a mitad de la producción: el reel base sale de GitHub sin ellas y en la sesión se montan en ventana de TV (1080×595 + franja con los 2 escudos, y=258) tapando la tarjeta, con zoom, flash a mitad de frase y "Imágenes: <dueño>". Las capturas no van al repo público.
- (17/12) La foto Commons "Estadio Monumental Isidro Romero Carbo.jpg" falló en el reel de la Sudamericana y salió un fondo de Pixabay que no era fútbol: revisar esa escena en la hoja de contacto.

## Ecuador Pecuador · leyendas animadas (Mui, 17/12/2026)
- Marca nueva de Mui: **Ecuador Pecuador** ("Archivo de Pecuador: leyendas peculiares que en Ecuador todos juran que pasaron"). Cierre hablado fijo: "Esto fue Ecuador Pecuador." Primer corto: **El Tin Tin** (el duende que te roba el rumbo).
- Estilo: caricatura 2D dibujada con código (canvas, contorno grueso), humano grande y exagerado y duende chiquito con actitud enorme; luz cálida de atardecer al inicio y tono morado/azulado con chispas durante el encantamiento. Todo se mueve: plano nuevo cada 1,5–3 s, flash y sacudón en cada corte.
- Sello de la marca (dibujado en `anim.js`, función `sello`): círculo de tinta roja "ARCHIVO DE PECUADOR · LEYENDAS PECULIARES", franja tricolor, "ECUADOR / PECUADOR" y el sombrerito. Cae con golpe y campanita al decir "Pecuador" y vuelve en "Esto fue Ecuador Pecuador". Placa final escrita (sin voz): "Sigue a Ecuador Pecuador | para más leyendas como esta" + botón SÍGUENOS de Remotion. La pregunta final cerrada lleva SÍ/NO en pantalla.
- Motor: `scripts/ecuador-pecuador/tintin/` (`npm ci` ahí). `lib.js` personajes y escenografía, `anim.js` planos, `armar.py` arma la línea de tiempo desde la voz (tiempos.json, voz.wav con VOZ_REDES y capa.json de Remotion), `audio.py` música de marimba y efectos sintetizados (sin derechos), `render.sh` imagen en 4 tramos, `montar.sh` une imagen + capa Remotion + audio a -14 LUFS. La voz y la capa se hacen en la Action "Cinecode assets" (ver `cinecode/job.sh` del 17/12).
- Voz: `lotes/voces/tintin.json` (clon ec-v5). La frase 4 va en 2 partes: entera, Chatterbox decía "leírse" en vez de "reírse".
- Video entregado (17/12): `lotes/videos/ecuador-pecuador-tintin.mp4` (32,6 s, -14 LUFS) y sus textos SEO en `scripts/ecuador-pecuador/tintin/textos-tintin.txt`; `tiempos.json` y `capa.json` de ese corte están junto al motor. Rehacer: `bash render.sh tiempos.json video.mp4`, `python3 -I audio.py tiempos.json voz.wav mezcla.wav`, `CAPA_Y=... bash montar.sh video.mp4 capa.webm mezcla.wav salida.mp4`.
- (17/12) La Action "Cinecode assets" ahora tiene 90 min y guarda la salida aunque falle; antes de guardar hay que borrar `node_modules` (la rama cinecode-out rechaza archivos de más de 100 MB).
- (17/12) `scripts/guineo/arte/ciclo_hincha.py`: rueda animada de 12 meses con caritas propias (versión Guineo del meme "ciclo del hincha"), sincronizable con la voz: `video(salida, dur, [(segundo, mes 0-11), ...])`. Sirve para cualquier club cambiando colores y FRASES.
- (17/12, reel Verduga y el meme) Declaraciones en grabación de pantalla con QR y logos en las esquinas: recortar solo la cara (ventana 1080×806, y=266), rótulo debajo y la voz original con loudnorm −16. Dejar 0,3 s antes de la primera palabra: whisper marca el inicio tarde y se come la primera sílaba ("Transformación" → "formación").
- (17/12, corrección de Mui al reel de Verduga) Cuando el reel gira sobre un meme conocido, usar las CARAS DEL MEME ORIGINAL (recortadas, en blanco y negro, con borde de sticker y ficha de color) dentro de nuestro gráfico, no caritas genéricas: así la gente lo reconoce al instante. Se suma estilo Guineo: semitono, flechas rojas, escudo, barra de "ilusión" y un tic por cada mes. Los recortes son de terceros: se arman en la sesión y no van al repo público.

## Personajes virales (nombre del canal pendiente) · Jorgito el Guayaco (Mui, 18/12/2026)
- Mui todavía NO se convence del nombre "Ecuador Pecuador": el canal de animaciones será de **personajes virales y raros de Ecuador** y el nombre sigue en búsqueda (le gustan del estilo "Monitos 593" / "Toons 593"). Hasta que elija: **ninguna marca "Ecuador Pecuador"** en estos cortes. La marca va en la variable `SERIE` (`SERIE="Nombre" bash render.sh ...`); vacía, la placa final dice solo "SÍGUENOS / para más personajes virales como este". En el texto de Facebook la primera línea lleva `[NOMBRE DE LA PÁGINA]` para que ella lo cambie.
- Personas reales vivas: contar solo el ángulo que ella elija (aquí **superación**: de vender escobas a la fama). Nada de burlas de su físico o condición, ni de las partes duras de su vida. La muletilla grosera ("¡CHÚPALO!") va SOLO escrita en pantalla, nunca en la voz (pausa de 0,8–1 s en ese lugar).
- Motor: `scripts/ecuador-pecuador/jorgito/` (copia del de Tin Tin). `personajes.js` (persona genérica con gorra, camiseta, props: escoba, atado, micrófono, celular, corazón, moneda; calle del suburbio con el cerro Santa Ana), `anim.js` 12 planos, `armar.py` arma tiempos desde la voz, `audio.py` cumbia sintetizada (güira, bajo, órgano, lead) + efectos (obturador, moneda, pings, claqueta, aplausos) y silencio de cine antes de la palabra clave. Voz: `lotes/voces/jorgito.json` (clon ec-v5); voz y capa Remotion salen de la Action "Cinecode assets" a `cinecode-out/jorgito`.
- Entrega a celular (corrección 18/12): el mp4 de Tin Tin de 41 MB no abrió en su iPhone. Desde ahora se entrega SIEMPRE también una versión liviana: H.264 high, yuv420p, faststart, AAC, 10–15 MB, junto con la completa, y ambas como archivo en el chat.
- Video entregado (18/12): `lotes/videos/personajes-jorgito.mp4` (42,5 s, -14 LUFS); la versión de celular se saca con `ffmpeg -vf scale=720:1280 -c:v libx264 -profile:v high -pix_fmt yuv420p -b:v 2200k` en 2 pasadas + `-c:a aac -b:a 128k -movflags +faststart` (≈12,5 MB). `tiempos.json` y `capa.json` de ese corte están junto al motor; textos SEO en `textos-jorgito.txt`.
- Muestra 3D (18/12, Mui pidió "otro estilo, casi el máximo 3D"): `scripts/ecuador-pecuador/jorgito3d/escena.py` arma a Jorgito y el barrio guayaco en Blender real (Cycles, denoise, vista AgX). Uso: `python escena.py --toma heroe|calle|fama|giro --out X --res 720 --muestras 64 [--cuadros N]`. Blender sin instalar nada en su equipo: `uv venv -p 3.11 /tmp/bpyenv && uv pip install bpy` (Blender 5.0.1 como módulo de Python, funciona en la CPU del contenedor). Costo: ~25 s por cuadro a 540 px y 24 muestras; un corto entero de 42 s (~1000 cuadros) son horas, así que el render final va en GitHub Actions o a menos muestras.
- Look de Jorgito sacado de sus fotos: cresta en punta con lados rapados, aretes de aro dorados, cadena plateada gruesa con medalla roja, pulsera, camiseta negra con estampado rojo, sonrisa grande. Las fotos de referencia son de terceros (Diario Extra): NO se suben al repo.
- Lo del cine para adultos (verificado en Diario Extra 15/02/2023 y 04/08/2026: un video en feb 2023 que él hoy llama "cosa del pasado"): solo se menciona si Mui lo elige, breve y sin nada explícito; esas palabras en voz, subtítulos o SEO bajan el alcance (Meta y TikTok reducen lo sugerente; YouTube puede limitar anuncios).
- Corto 3D entregado (18/12): `lotes/videos/personajes-jorgito-3d.mp4` (40,97 s, -14,3 LUFS, 1080x1920). Mui eligió la mención breve ("tuvo polémicas... cosa del pasado") sin decir "cine para adultos" en voz, subtítulos ni SEO. Flujo: voz ec-v5 con `cinecode/job.sh` → `armar3d.py` (tiempos3d.json, capa3d.json, voz) → `.github/workflows/jorgito3d.yml` dibuja `corto.py` (8 planos Blender, 720 px, 20 muestras) en 16 máquinas (~45 min) y la capa Remotion → `audio3d.py` + `montar3d.sh` (textos3d.js, viñeta y grano) → versión de celular con el comando de siempre. IShowSpeed se dibuja como streamer genérico, sin parecido.
- Pendiente de pulir si se repite: en el plano de los celulares, alguno pasa un momento delante de la cara (11-13 s); hacer que las pantallas esquiven la zona de la cabeza.

## Voz clonada entrenada con sus grabaciones (Mui, 17/12/2026 — en prueba, todavía NO es la voz de los reels)
- Mui: "entrenemos mejor a Chatterbox para que mi voz sea clonada de forma más natural y precisa (tono, pronunciación) y que se use en todos los videos, incluidos los de Guineo". Autorizó usar TODAS sus grabaciones del repo; si falta algo, se le pasa el texto para grabar.
- Hasta ec-v5 el clon no estaba entrenado: Chatterbox copia la voz de `voz/mui-ref.wav` y de ella solo usa los primeros 10 s (timbre) y 6 s (forma de hablar).
- Entrenamiento: `scripts/guineo/voz_entreno/` (preparar → whisper corta sus audios en frases con texto; entrenar → LoRA sobre el T3 de Chatterbox en la CPU del runner, ~5 s por frase; muestras → mismas frases antes y después con el proceso de voz_clon.py y medidas de "se entiende" y "parecido a su voz"). Se lanza cambiando `voz_entreno/orden.txt` (modo=prueba o completo, seguir=si para continuar). Resultados en la rama `voz-entreno-out`.
- El repo es público: el LoRA se guarda CIFRADO (`mui-lora.enc`, clave sacada del secreto HF_TOKEN). Nunca subir la voz entrenada sin cifrar ni a otro sitio sin preguntarle a Mui. Si se cambia el HF_TOKEN, el archivo ya no se abre y hay que volver a entrenar.
- `voz_clon.py` ya tiene `fijar_voz(m, lora)` (suma el LoRA y usa su huella de voz media), pero los reels siguen con ec-v5 hasta que Mui apruebe el antes y después. Al activarlo: versión ec-v6 y avisar aquí.
- Ojo al hacer push: `generar-reels.yml` se lanza con cualquier cambio en `scripts/guineo/**` (excepto `voz_entreno/**`); para cambios que no son un lote, poner `[skip ci]` en el commit.
- Ronda 1 (17/12, 628 frases = 71 min, LoRA r16 en todas las capas, lr 1e-4, 4,5 h): la voz entrenada habló ~25 % más rápido y se entendió peor (whisper 0,77 vs 0,88 de ec-v5: "perro" → "pelo", "Cuenca" → "Guenca"). NO usar. Ronda 2 (18/12): r8, solo atención, lr 5e-5, 450 pasos, con muestras en los pasos 200 y 450. Resultado ronda 2: igual de peor (whisper 0,77-0,78 vs 0,88; "Cuenca" → "encuentra", "Guineo" → "Quineo", la frase de Manabí ilegible). Conclusión: con 71 min de audio y sin GPU, el entrenamiento LoRA no mejora el clon; NO usar ningún LoRA. Plan B (18/12): `modo=referencia` en orden.txt prueba los 6 trozos de 8-12 s más claros y parecidos a su voz como referencia (`voz_entreno/referencias.py`); la referencia solo cambia si Mui la elige al oído.
- Pronunciación vista en la prueba (17/12): "te gane el susto" sale como "te ganen susto" y "reírse" a veces como "leírse": evitar esas palabras con "voz": "mui" o partir la frase.
- (18/12, agente de noticias) La categoría de Commons "Alan Franco (footballer, born 1998)" NO tiene fotos: con `foto_commons_categoria` la portada sale con fondo de Pixabay y sin cara. Pedirle la foto a Mui antes de generar. El clon dice "Xeneize" como "Senése": no usar esa palabra con "voz": "mui".
- (18/12) Fotos de la camiseta BSC 2027 que mandó Mui (imagen oficial de Marathon Sports, crédito "Imagen: Marathon Sports"): lotes/img/2026-12-18/bsc-camiseta-frente, -franja, -cuello ("El único ídolo" en el cuello) y -escudo (16 estrellas). Dibujos reutilizables en lotes/img/reels-1812/: franco-lateral (lateral de azul y oro), franco-maleta, franco-mesa (contrato sin firmar), bsc-tienda (vitrina con 3 camisetas lisas), bsc-hincha, decano-1908 (equipo antiguo en sepia), cancha-barrio, ascenso-festejo, vitrina-vieja.

## Herramientas nuevas de animación (Mui, 18/12/2026: "incorporamos a nuestros proyectos y mejóralos")
Vienen de revisar github.com/doorlessai/explainer-video. Rama de prueba `claude/herramientas-animacion`; pasa a main solo con el sí de Mui.
- **Skills de Remotion** (github.com/remotion-dev/skills). No van copiadas en el repo (es público y esas skills no traen licencia): todo agente que toque `scripts/guineo/remotion/` las instala con `npx remotion skills add` dentro de esa carpeta y las lee antes. Aplicado en la capa de los reels:
  - Subtítulo medido con la fuente real (Be Vietnam): se elige el tamaño más grande que entra en 2 líneas de 800 px, nunca se corta ni se sale (antes se calculaba por cantidad de letras).
  - Subrayado dibujado a mano debajo de las palabras clave (`"resaltar"`), entra cuando se dicen.
  - Tiempos con `Sequence` e `interpolate`/`Easing`, sin transiciones CSS; recursos con `delayRender`.
- **Stickers Lottie propios** (`scripts/guineo/remotion/public/lottie/*.json`, hechos con `stickers/hacer_stickers.py`, obra propia, sin licencia de terceros). Se pintan solos con los colores del club del reel. En la escena: `"sticker": "alerta" | "pregunta" | "flecha" | "check" | "equis" | "confeti"` o `{"nombre": "flecha", "lado": "izq"}`.
  - Uno por escena como máximo, nunca en la primera escena ni en la portada (ahí manda el gancho).
  - Van en una esquina libre entre la tarjeta y el subtítulo. Si no cabe sin tapar nada (tarjeta, hora, cifra, gráfico animado) generar.py lo omite y avisa. Regla del 13/12: nada tapa nada.
  - El confeti va solo en escenas con gráfico `"cifra"`, sale por detrás del número y dura 1,6 s.
  - Festejos grandes (misma librería que Guineo Animación): `"confeti_ecuador"`, `"confeti_guineo"` o `"confeti_uruguay"` caen por toda la pantalla durante 3 s, por detrás de tarjetas y textos. Para triunfos de la Selección o de un ecuatoriano afuera, un título o un récord; 1 por reel.
  - Cuándo usarlos: `pregunta` en dudas ("¿en qué puesto?"), `alerta` en "ojo"/"todavía no", `flecha` para señalar un dato, `check`/`equis` en sí o no, confirmado o descartado, `confeti` en récords y títulos. Sin abusar: 2 o 3 por reel.
  - Para ver los 6: `python3 scripts/guineo/remotion/stickers/hacer_stickers.py --vista` (deja `muestra.png`).
- **gifenc** (MIT, `scripts/guineo/remotion/gif.mjs`): GIF livianos con transparencia. `node gif.mjs --sticker alerta "#FFD400" "#FFF3A0" alerta.gif` o `node gif.mjs carpeta_png salida.gif 15`. Para los reels no aporta (ffmpeg ya hace GIF); su valor está en el navegador: El Profe, Golazo Pixel y la web de Guineo pueden armar GIF al vuelo.
- **Manim** (MIT, `scripts/guineo/manim/grafico.py`, SOLO informes especiales 16:9, no reels): gráficos de datos animados con los colores de cada club, etiqueta "Informe especial" y título en verde y negro, conclusión en amarillo y negro. Tipos: `barras` (deudas, presupuestos, goles; con escudo y rangos como 36-40), `votos` (hemiciclo de una votación con sello del resultado) y `linea` (evolución por año). Ejemplos en `manim/ejemplos/`. Sale un .mov transparente (ProRes 4444) para poner encima del fondo del informe: `python grafico.py ejemplos/deudas.json salida.mov --vista fondo.png revisar.mp4`. Necesita `pip install manim` y en Linux `libcairo2-dev libpango1.0-dev`. Barcelona SC usa siempre `Barcelonasc.png` (se corrige solo).
- **Apertura 3D con three.js** (MIT, composición `Informe3D` en `scripts/guineo/remotion/src/Escena3D.tsx`, solo informes 16:9): estadio con las tribunas en los colores del club, torres de luz que se encienden y, con `"objeto": "trofeo"`, una copa dorada que gira; cámara que entra en profundidad, luces y sombras. Etiqueta y título en verde y negro abajo a la izquierda; con trofeo, el encuadre se corre para que el título no lo tape. Tema general: colores de Guineo (`#78C828` y `#1B1F1C`); si el informe es de un club, sus colores. Se renderiza en GitHub (acción "Apertura 3D de informe especial", sin GPU tarda unos 3 min por apertura) con `ejemplos/apertura-*.json`; el mp4 queda en la rama `claude/pruebas-3d`.
- **Librería de gráficos animados (Mui, 18/12: "que los agentes de Guineo los usen en los videos")**. Las tarjetas más usadas ya no son imágenes fijas: las dibuja la capa Remotion con el MISMO estilo de siempre (mismas medidas, fuentes y colores que la versión PIL) y entran animadas. El JSON no cambia: cualquier agente que pida estos tipos ya los recibe animados. Si la capa Remotion falla, generar.py vuelve solo a la versión fija.
  - `titular` (490 escenas a la fecha) en `remotion/src/Titular.tsx`: la etiqueta cae y el titular entra de 4 formas que rotan escena a escena (palabra por palabra, línea desde los costados, caída, ranura). La primera escena (gancho) se ve completa desde el inicio.
  - `escudo` (73) y `cita` (47) usan el mismo componente: el escudo grande salta antes del texto; en la cita la barra amarilla crece hacia abajo y el autor entra al final.
  - `marcador` (104) y `partido` (82) en `remotion/src/Placa.tsx`: cada franja barre desde su lado con el color del club, el escudo salta, el nombre se desliza, los goles corren de 0 a su número y la hora (o "VS") aparece entre los dos equipos cuando los nombres ya están quietos. Regla del 17/11 intacta: escudos de todos o de ninguno.
  - Corrección de paso (vale también para la versión fija): los nombres de equipo largos ya no se cortan ("INDEPENDIENTE DEL" sin "VALLE"); si no entran en 1 línea van en 2.
  - Ya animadas desde el 17/12: `portada` y `cifra` (`Cinetic.tsx`). Stickers: `Stickers.tsx`. Apertura 3D de informes: `Escena3D.tsx`.
  - Para ver toda la librería sin armar un reel: acción "Muestra de la librería de gráficos animados" (`muestra_graficos.py`, 1 a 2 min); el mp4 queda en la rama `claude/pruebas-graficos`. Al sumar un gráfico nuevo, agregarlo a `TARJETAS` de ese archivo.
  - Una sola librería con Guineo Animación: la misma carpeta `public/lottie/` (6 stickers de reels + 8 efectos de cine de `lottie_fx.py`), el mismo `package.json` y las composiciones `CapaGuineo`, `StickerGuineo`, `Informe3D` y `AnimacionCine` en el mismo `Root.tsx`. Los efectos de cine también se pueden pedir como sticker en un reel (ver más abajo).
- **Probar sin tocar el lote del día:** la acción "Generar reels" acepta `lote` y `prueba` (con prueba no publica el Release). Lote de prueba: `lotes/prueba-herramientas.json`. El video de prueba queda en la rama `claude/pruebas-reels` (no hace falta bajar artefactos).

## Guineo Animación con pulido de Remotion y efectos Lottie (18/12/2026, rama guineo-animacion-remotion-lottie)
- **Qué suma:** colorimetría de cine (colorCorrection + curva en S suave), viñeta y grano; en cada cambio de escena una luz de cine (light leak) y un golpe de cámara (desenfoque radial + empujón de zoom de 0,27 s, idea de Cinetic) en lugar del flash blanco; y efectos Lottie propios pegados a lo que pasa: polvo en los piques, chispas y anillo de luz en los goles, destello en la moneda y el trofeo, rayos de sol, confeti con los colores del país campeón.
- **Nada tapa los textos:** el dibujo y los textos se hacen por separado; Remotion solo toca el dibujo y los textos (titular, marcador, botones, logo) se montan encima con ffmpeg al final. Además una sombra suave arriba (`sombraTitular`, 0,35 en Cine 3D) para que el titular se lea sobre cielos claros.
- **Cine 3D:** `scripts/guineo/animacion/cine3d.py <carpeta> --audio <mezcla> --salida <mp4>` (ej. `final-1930`). La página 3D ahora acepta `?capa=fondo` (solo el dibujo), `?capa=ui&flash=0` (solo textos sobre transparente) y `window.anclas()` (dónde está en pantalla la pelota, la moneda, el trofeo y Castro en cada cuadro). Los efectos van en `fx<historia>.json` junto al html: `t` (segundo), `tipo`, `sigue` (objeto al que se pega), `seguir`, `x`/`y`, `escala`, `dur`, `opacidad`, `modo` ("normal" para el confeti), `espejo`. También trae el `grado` (color) y el `leak` (luces de los cortes). Sale el mp4 completo a -14 LUFS y la versión de celular.
- **Cine 3D en GitHub (18/12, aprendido con Final 1930):** un corto entero en una sola máquina NO entra en 90 min: el dibujo 3D sin GPU se pone cada vez más lento (en las tomas de gol llegó a 30 s por cuadro) y se corta. Hay que repartir el fondo con `--tramo i/8` en 8 máquinas (cada una dibuja los cuadros i, i+8, i+16... y guarda `anclas-i.json`) y después armar todo en una (textos, pulido, audio) con la misma carpeta `--trabajo`. Así Final 1930 tardó 17 min de fondo + 35 min de armado (pulido de Remotion 26 min). Para eso está la Action **"Guineo Animación Cine 3D"** (`.github/workflows/cine3d.yml`): se lanza a mano con la carpeta de la historia, la mezcla de audio y el nombre de salida, y deja el mp4 entero, la versión de celular y la hoja de contacto en cinecode-out/<salida>.
- Video de prueba con pulido (18/12): `lotes/videos/guineo-animacion-final-1930-pulido.mp4` (versión de celular, 46,5 s, -14 LUFS).
- **Plastilina (`animar.py`):** opcional con `"pulido": true` en corto.json (y `"fx": [...]` con tiempos del audio original, `"grado": {...}` para cambiar el color). Apagado por defecto: los cortos de siempre salen igual. Si Remotion falla, sale el corto sin pulido y avisa en el log. La Action "Guineo Animación" instala Remotion solo cuando un corto lo pide.
- **Dónde está:** composición `AnimacionCine` en `remotion/src/Animacion.tsx`, render en `remotion/render_animacion.mjs` (los efectos de Remotion usan WebGL: en GitHub va `REMOTION_GL=swangle`). Efectos Lottie en `remotion/public/lottie/*.json`, generados con `python3 -I remotion/lottie_fx.py` (para un confeti con otros colores se agrega una línea al final).
- **Licencias:** los 8 Lottie (polvo, chispas, anillo, destello, rayos, confeti_uruguay, confeti_guineo, confeti_ecuador) los hicimos con código: son de Guineo, sin crédito a terceros. lottie-web es MIT. @remotion/lottie, @remotion/effects, @remotion/media y @remotion/transitions tienen la misma licencia de Remotion (gratis hasta 3 personas). No usar Lottie bajados de LottieFiles sin revisar la licencia de CADA animación y anotarla aquí.
- **Skills de Remotion (github.com/remotion-dev/skills):** se usaron como guía (luces, color, efectos, Lottie, transiciones). No se copian al repo público porque no traen licencia; se instalan donde haga falta con `npx remotion skills add` dentro de `scripts/guineo/remotion`.
- **Tiempos medidos en GitHub (6 s de prueba, 4 núcleos):** dibujo 3D ~1 s por cuadro con 3 navegadores, textos 0,08 s por cuadro, pulido Remotion 0,77 s por cuadro. En una sola máquina el corto entero no entra (ver la línea "Cine 3D en GitHub"): usar la Action "Guineo Animación Cine 3D".
- **Revisado y descartado para Guineo Animación (con argumentos):** gifenc no suma (el video ya se arma con ffmpeg, que hace GIF con mejor paleta; sirve más para vistas previas de los juegos); Manim no encaja (son gráficos y fórmulas en 2D, choca con el estilo Cine 3D y la regla de no poner pantallas fijas con tarjetas; sirve para informes especiales); Blender no conviene para renderizar los cortos (sin GPU, un corto de 45 s pasaría de las 1,5 h que da la Action), pero sí para modelar personajes y objetos con más detalle y exportarlos a three.js (glTF): queda como siguiente paso.
- **No usar "Xeneize" (Mui, 18/12 — todos los agentes):** ni en la voz ni en pantalla ni en los textos SEO. Para Boca: "Boca" o "el club de La Ribera" solo si hace falta alternar; mejor reescribir la frase.
- (18/12) Fotos de Alan Franco que mandó Mui: lotes/img/2026-12-18/franco-cara.png (cara de frente con la Tri; crédito "Foto: Transfermarkt"), franco-mineiro.png ("Foto: Ecuavisa"), franco-pecho.png ("Foto: Fútbol Ecuador"). En la portada con franco-cara el subtítulo pasa sobre la boca: si se reusa, poner "foco".

- (19/12, agente de noticias) Fotos que mandó Mui del festejo de Patria campeón del Ascenso Nacional 2026 (captura de la transmisión, sin el logo de la esquina): lotes/img/2026-12-19/patria-campeon-1.png y patria-campeon-2.png, crédito "Imagen: transmisión del partido". Captura del post de TyC Sports (solo el texto) sobre Gustavo Álvarez a Independiente: lotes/img/capturas/alvarez-independiente-tyc.png, crédito "Captura de X · TyC Sports". Dibujos reutilizables en lotes/img/2026-12-19/: aguarico-selva (cancha en la Amazonía con río), aguarico-camino (bus en la selva rumbo a la sierra) y rojo-avellaneda (estadio rojo con bengalas y banco vacío).
- (19/12) Río Aguarico sube a la SERIE B (no a la Serie A): en guiones decir "fútbol profesional" o "Serie B". Patria y Río Aguarico NO tienen escudo en el repo: marcadores y tablas del ascenso van sin escudos ("escudos": false en tabla). Las cosechas de dibujos de Cloudflare ya no van a la rama dibujos-out: se bajan del Release "dibujos-…" con la API (assets).

- (20/12, agente de noticias) Publicación de X de @BarcelonaSC (despedida de Daniel Betancourth, 19/12) que mandó Mui, recortada en lotes/img/2026-12-20/: daniel-saludo-vertical.jpg (Daniel saludando a la tribuna, sin texto; "foco" [0.32, 0.36]), daniel-bsc-vertical.jpg (tarjeta "Por siempre en nuestros recuerdos", con el ícono de mudo tapado), daniel-bsc-comunicado-vertical.jpg (comunicado del club) y daniel-bsc.png (recorte original). Crédito: "Imagen: Barcelona SC (@BarcelonaSC)". No hay foto libre de él en Commons. "Barcelona soy yo" (2008) es de terceros: ni su audio ni su letra van en los reels.
- (20/12) Emelec es el único tricampeón del fútbol ecuatoriano que sigue en primera (2013-2014-2015); antes solo El Nacional (1976-78 y 1982-84), que jugará en Segunda Categoría en 2027.

## Pregunta final sin ", sí o no" (Mui, 20/12/2026 — todos los agentes)
- Mui: "olvídate de 'sí o no'; la pregunta en sí misma es cerrada, la gente entiende que puede contestar sí o no y, como es libre, pone lo que le plazca". La pregunta final sigue siendo cerrada, pero ni la voz ni el subtítulo terminan en ", sí o no" (ni "A o B" agregado). Ej.: "¿Debe sonar su canción en la próxima Noche Amarilla?". Las píldoras SÍ/NO en pantalla (`"opciones"`) se mantienen salvo que Mui diga lo contrario.
- (20/12) Esta tarea programada corre en la nube SIN la laptop (no hay herramientas `mcp__remote-devices__*` aunque la laptop esté prendida): los clips se piden en un chat abierto en la app de escritorio con Descargas conectada, o Mui los sube a Google Drive (el conector de Drive sí funciona aquí) o los manda como grabación de pantalla. Para que las corridas futuras tengan la laptop: activar "Require this computer" en la tarea desde la app de escritorio.

## Reglas del agente de noticias — clips (Mui, 20/12/2026)
- Desde el 20/12 el agente de noticias corre con la laptop de Mui conectada (carpeta Descargas) y baja él mismo los clips con el buzón `claude-descargas\cola` → `listos` (yt-dlp). Muestra cada clip en el chat, lo usa con el estilo Guineo (máx. 3 s, crédito, ventana TV con borde del club) y genera esos reels en la sesión con `lotes/privado-<id>.json` (nunca en el repo público). Copia los mp4 finales a `Descargas\guineo-reels\`. Si la laptop está apagada, avisa y sigue con los reels sin clip.
- (20/12) revisar_lote.py ya avisa si una frase termina en "sí o no?" (regla de Mui del 20/12): así lo detectan todos los agentes antes de generar.
- (20/12) Clips de la efeméride Emelec tricampeón (bajados con el buzón, NO van al repo): resumen DirecTV Sports "Liga de Quito 0-0 Emelec 2015 Final de Vuelta" (YouTube RHwe6CVkL0s; en 360p: 5:48 ataque de Liga con humo, 5:53 el 44 de Liga con las manos en la cabeza, 5:57 pitazo final e invasión) y la hinchada azul de El Universo (KhMQZKthZMc, es la clasificación a una final, no la vuelta de 2015: usarla solo como hinchada). La final de 2015 en 720p dio error 403 de YouTube a mitad: reintentar con "baja" (360p).

## Un solo video por reel (Mui, 20/12/2026 — todos los agentes, reemplaza la entrega doble del 18/12)
- Mui: "mándame una sola, no gastes tanto uso". Se entrega SOLO el mp4 completo, el que se sube a las redes (y solo ese se copia a Descargas\guineo-reels). No se hace ni se manda la versión liviana para celular, salvo que Mui la pida para un video que no le abra.
- (Mui 20/12, reel de Daniel Betancourth) Andrea leyó "7.000" como "siete cero cero cero": toda cifra con punto de miles que diga una voz sintética lleva "dicho" en letras ("siete mil"); el "texto" sigue en cifras. Y no repetir la misma palabra en el reel aunque no sea en frases seguidas cuando suena cerca del cierre ("Noches Amarillas" y "Noche Amarilla" en la pregunta). Mui regraba el reel entero en el audio 101.
- (20/12) Escudo de Universitario de Deportes (Perú) agregado a ESCUDO_COMMONS en generar.py ("Escudo del Club Universitario de Deportes.svg" en Commons): en la tarjeta va como "UNIVERSITARIO" (slug universitario). Revisar en la hoja de contacto que salga el escudo crema correcto.
- (20/12) Escudo de Universitario de Deportes (Perú) que mandó Mui (captura de ESPN): lotes/img/escudos/universitario.png (recorte circular sin fondo). Ya no depende de Commons.

## Escudos e imágenes que faltan: buscarlos, bajarlos y, si no aparecen, pedirlos en la lista (Mui, 20/12/2026 — todos los agentes)
- Si falta un escudo o una imagen para un reel, el agente lo BUSCA (Commons con ESCUDO_COMMONS o foto_commons verificada, la web, la habilidad descargar-videos con la laptop) y lo DESCARGA y guarda en el repo (lotes/img/escudos/<slug>.png sin fondo, lotes/img/AAAA-MM-DD/…) ANTES de generar. Nunca generar una tarjeta sin escudos o una escena sin la imagen solo porque no estaba en el repo.
- Si no lo encuentra, se lo pide a Mui y lo pone en la LISTA DE COSAS QUE NECESITA PARA EL REEL (el primer mensaje del Paso B, con el nombre exacto con el que se guardará), no al final ni después de generar.

## Miler Bolaños se pronuncia "Míler" (Mui, 20/12/2026 — todos los agentes)
- En el reel de Emelec tricampeón, Andrea dijo "Mailer" Bolaños. Se pronuncia como se escribe en español: "Míler". Toda frase con voz sintética (Andrea, Luis o el clon) que diga Miler lleva "dicho" con "Míler"; el texto en pantalla queda "Miler". revisar_lote.py lo marca como ERROR.
- Regla general: nombres ecuatorianos o latinos con forma de nombre inglés (Miler, Byron, Jefferson, Kevin, Brayan, Jackson, Washington…) se revisan antes de generar y llevan "dicho" escrito como se dice en Ecuador si la voz los puede leer en inglés.
- (Mui 20/12, error del agente) Un audio de Mui se usó en el reel equivocado: el 103 era de Barcelona a Lima y salió en Emelec. El NOMBRE del audio lo pone Mui y se respeta tal cual; antes de usarlo, el agente confirma con Mui de qué reel es si ella no lo dijo (o lo verifica transcribiéndolo), nunca lo deduce por el orden en que pidió los audios.
- (Mui 20/12) ANTES DE GENERAR, SIEMPRE: el agente repasa el guion contra TODAS las correcciones de Mui de este archivo (pronunciaciones como Miler → "Míler", Xavi → "Chavi", cifras de miles con "dicho", palabras repetidas, pregunta sin "sí o no", escudos de los dos, etc.) y corre revisar_lote.py. Solo cuando no queda ningún error se genera. Las correcciones sirven para que el error no se repita en los reels siguientes, no para rehacer el reel ya entregado, salvo que Mui lo pida (el de Emelec del 20/12 se quedó como estaba).
- (Mui 20/12, guiones de Orense, Tévez e Hincapié) REDUNDAR = repetir la misma palabra o una de la misma familia demasiado cerca, aunque no sea en frases seguidas: "nombres sonando" / "suenan 2 nombres" / "estos nombres"; "invitado de lujo" dos veces; "Síguenos para seguir"; "despide" / "despedida". Antes de mandar un guion, releerlo ENTERO (las frases de Mui y las de Andrea juntas, en orden) y cambiar cada repetición por sinónimo, apodo o reescritura.

## Notas del agente de noticias (21/12/2026)
- Voz clonada: 4 reels con 3–4 frases clonadas cada uno (12 frases) NO entran en una corrida de "Generar reels" (la voz pasó de 70 min y se canceló). Lo que funcionó: voces en la Action Cinecode, 2 reels por corrida (≈30–40 min cada una), y después subir los wav de `cinecode-out/voces-<id>/clon/` a `lotes/audio/clon/` (git add -f) junto con lotes/actual.json: voz_clon.py los encuentra y salta Chatterbox, y el render tarda ~12 min.
- Commons: las categorías "Scott McTominay" y "Damián Manso" NO tienen fotos (la escena sale sin cara). "Rasmus Højlund" trae fotos con la camiseta del Manchester United (no sirven para el Napoli). La foto de José Francisco Cevallos que da la categoría es de presidente de Barcelona SC, con camiseta amarilla: no usarla en reels de Liga.
- Una tarjeta "cifra" sobre una foto de cara (ej. "2" sobre Caicedo) tapa la cara: con foto de cara, usar titular o ninguno.
- Reels con clip de terceros armados en la sesión: Commons y Edge TTS están bloqueados desde el chat; las voces de Andrea salen de Cinecode (andrea.json) y las fotos tienen que ser locales.

## PORTADA: rostro o situación en el CENTRO (Mui, 21/12/2026 — OBLIGATORIO para TODOS los agentes)
- Mui, sobre la portada de "La final del siglo" (un video chico en la ventana): "se ve horrible". Regla: en la portada SIEMPRE se ve, en el centro de la ventana, el rostro del protagonista o el equipo/la situación de la que se habla (ej. el jugador besando la copa). Revisar la portada (portada-NN.jpg) antes de entregar, siempre.
- Nunca un clip con ventana TV (panel chico sobre fondo desenfocado) como imagen de la portada: la ventana de la portada solo muestra la franja del medio y queda casi vacía. En la escena 1 va una FOTO grande.
- Fotos horizontales: generar.py las recorta a vertical y quedan sobre-ampliadas (cara gigante y cortada). Hay que armar antes una imagen vertical 1080×1920: la foto escalada a ~1.100 px de alto, con la cara a la altura y=960 (centro de la ventana), el resto con la misma foto desenfocada, y "foco" en la cara. El subtítulo de la portada no debe tapar ojos ni boca.
- Serie de fotos de ANDES (CC BY-SA 2.0) de la noche del 21/12/2014 en Commons: buscar "EMELEC CAMPEON 2014" (jugador besando la copa = "Emelec Campeon (15889024498).jpg"; Quinteros con los brazos arriba = "Emelec Campeon (15889262299).jpg"; copa sobre la hinchada = "Emelec Campeon (15889179350).jpg"). Rubén Israel en esa final: "Emelec Campeon (15458245504).jpg".

## Muestras de portada ANTES de renderizar (Mui, 22/12/2026 — todos los agentes)
- Mui: "ojo con esas portadas" y "antes de renderizar me envías muestras de la portada que estás generando para aprobar o no". Antes de generar cualquier reel, el agente arma la portada de cada uno (el primer cuadro: foto vertical preparada con la cara o la situación al centro + bloque del titular del color del club + pie) como JPG y se la manda a Mui en el chat. Solo con su aprobación se generan los reels; si rechaza una, se cambia la foto o el titular y se vuelve a mandar.
- Se sigue cumpliendo la regla del 21/12: rostro o situación en el centro de la ventana, nunca un clip en ventana TV en la portada, el subtítulo sin tapar ojos ni boca.

## Voz clonada más clara y fuerte + entrega de 3 en 3 (Mui, 22/12/2026 — todos los agentes)
- Mui: "que mi voz clonada mejore en calidad de sonido; ojo con los tonos, los acentos y los errores de pronunciación; que el tono sea natural y lo más parecido a mi voz, pero súbele la claridad y la calidad artificialmente, que se escuche mejor pero que siga siendo mi voz clonada, clara y fuerte".
- Cómo se aplica: sobre cada toma del clon (ec-v5) se pasa un realce de claridad en el montaje: limpieza de ruido suave (afftdn), corte de graves (highpass 85 Hz), −2,5 dB en 300 Hz (barro), +3 dB en 3,5 kHz (presencia), +2 dB en 9 kHz (aire), de-esser, compresor 3:1 y limitador, a −15 LUFS (1 dB más fuerte que Andrea). No se cambia el tono ni la velocidad (sigue siendo su voz). Antes de entregar, cada frase clonada se transcribe con whisper: si cambia una palabra, suena con otro acento o la última palabra se corta, se regenera reescribiendo la frase.
- Reels en lotes de 3 (Mui: "de 3 en 3 para que no se demore tanto GitHub en entregarlos"): voces y render en tandas de 3 reels; se entregan los 3 primeros apenas estén y después el resto.
- (22/12) Reel de México: si el clip pedido da error (403), se buscan clips parecidos (resúmenes de los clubes implicados, notas de video de otros medios) antes de dejarlo sin clip.

## Radar social temprano (Mui, 22/12/2026)
- Problema: Google Trends llega tarde; cuando un tema aparece ahí ya está "viejo" y rinde menos. Las noticias muy compartidas en redes se escapaban.
- Solución: la Action de tendencias corre cada hora también `scripts/tendencias/radar.py` → `lotes/tendencias/auto/radar-ultimo.json` con (1) tendencias de X en Ecuador (trends24/getdaytrends: puesto, nuevo desde la última hora, sube puestos), (2) Google Noticias de las últimas 6 h agrupado por historia (cuántos medios distintos y a qué velocidad), con `brecha_temprana` = ya circula pero aún no está en Google Trends.
- Orden de prioridad de los agentes: 1) noticias con 3+ medios en pocas horas y brecha_temprana; 2) temas de X nuevos o subiendo que sean de fútbol o de sus personajes; 3) Google Trends solo CONFIRMA, no descubre. Un tema que ya está alto en Google Trends desde hace más de 6 h se marca "⏳ tardío" y solo se trabaja si tiene un ángulo nuevo.

## Voz clonada ec-v6: menos robótica (Mui, 22/12/2026, "sigue muy robótica mi voz clonada, corrige eso")
- Causa: el `pitch_shift` de torchaudio (vocoder de fase) para bajar el tono 5 % dejaba un timbre metálico; la prosodia con temp 0,6 y cfg 0,75 salía plana; y el realce agresivo de la mañana (limpieza de ruido afftdn, +2 dB en 9 kHz sobre un audio de 24 kHz y compresión 3:1) lo empeoraba. Ese realce del 22/12 temprano queda DESCARTADO.
- ec-v6 (voz_clon.py y la clave en generar.py): el tono baja 5 % por remuestreo (como bajar las revoluciones de una cinta, dura 5 % más), Chatterbox con exaggeration 0,55, cfg_weight 0,6 y temperature 0,75, y postproceso suave (highpass 70 Hz, +1,5 dB en 220 Hz de cuerpo, +1,5 dB en 2,8 kHz de presencia, de-esser leve, compresor 2:1 lento, −16 LUFS). En el montaje solo se iguala el nivel (−15 LUFS) y un toque mínimo de sala; nada de limpieza de ruido.
- Si vuelve a sonar robótica: probar otra referencia de sus grabaciones recientes antes de tocar los parámetros; si suena argentina, bajar exaggeration de a 0,05.
- (22/12, Mui) Los informes especiales NO se presentan como capítulos de una serie (cada uno es una historia propia): nada de "capítulo 2" ni "próximo capítulo". La regla de "series con capítulos" aplica solo cuando la historia continúa. Informe del 22/12: "LA PIRÁMIDE ROTA · ¿Necesita Ecuador una Serie C?", ~9 min, 16:9.
- (Mui 22/12, al oír la muestra) "Excelente, no entrenemos nada; la voz clonada así como me mostraste me gusta": ec-v6 queda APROBADA como voz clonada de todos los reels. No se entrena ni se cambian parámetros ni referencia salvo que ella lo pida.
- (22/12, error de Claude, 2.ª vez) DURACIÓN DE GUIONES DE VOZ DE MUI: se calcula con SU ritmo medido, ~175 palabras por minuto (informe "La pirámide rota": 1.000 palabras = 5:43 de voz). Para un video de N minutos: palabras de voz ≈ (N − tiempo sin voz de apertura/capítulos) × 175. Ej.: informe de 9 min con ~45 s sin voz → ~1.450 palabras. Antes de entregar un guion, contar las palabras y decirle a Mui la duración estimada con esta fórmula.
- (22/12, Mui) Segunda Categoría 2026: son 222 clubes en total en las fases provinciales (dato de Mui; se usa así en guiones y pantallas).
- (22/12, Mui) "AFNA" a secas: en Ecuador se entiende que es AFNA Pichincha; no hace falta agregar "Pichincha" en la voz.
- (22/12) Duración de guiones de voz: Mui lee a ~167–175 palabras por minuto con pausas. Calcular SIEMPRE con 170 ppm (9 min de voz ≈ 1.500 palabras) y decirle la duración estimada antes de que grabe. Dos veces se calculó con ~135 ppm y el video salió 2–3 min más corto.
- (22/12) Audios del informe "La pirámide rota": lotes/audio/piramide-parte1.m4a (toma completa 6:23), piramide-parte2.m4a (F1–F4 + N1–N3), piramide-correccion.m4a (R1, R2).
- (22/12) Informe "La pirámide rota" armado: scripts/guineo/informe-piramide/ (ensamblar.py une las tomas buenas de las 4 grabaciones y pega el "12" de la parte 1; scenes.py tarjetas; render.py segmentos con cortes alineados a cuadro; final.py música Noticiero 55/40/15 %, efectos y subtítulos). Voz limpia: lotes/audio/piramide-final.m4a (8:52). Lección: los cortes de cada toma deben caer en cuadros exactos (25 fps) y las etapas de las enumeraciones no pueden saltarse sin conservar su tiempo, o el video se adelanta a la voz.

## Descargador v2 y agente unido (22/12, corrección urgente de Mui)
- El agente de tendencias NO podía usar clips (corría sin la laptop). Ahora hay UN solo agente "Guineo · Tendencias y reels (con clips)" (12:23, 16:23, 20:23) que detecta lo viral Y produce el reel con clips desde la laptop. El viejo "Alertas virales y tendencias" quedó apagado.
- YouTube empezó a pedir "confirma que no eres un bot" a la laptop. Las cookies de Chrome/Edge no se pueden leer en Windows (DPAPI) y no hay Firefox. El descargador v3 (claude-descargas\descargador.bat, instalado con ACTUALIZAR.bat) se actualiza solo y usa claude-descargas\cookies.txt si Mui lo exportó (archivo privado, nunca leerlo ni subirlo). Modo nuevo "final 25 ID": últimos 25 min de un video ya bajado en 360p liviano, para ubicar festejos o invasiones al final de partidos completos y luego pedir el "corte" exacto. Si igual falla: buscar el mismo video en X, TikTok o Instagram, o pedirle a Mui enlace o grabación de pantalla, avisando de entrada.
- Modos del buzón: video, audio, texto, baja (360p), "tramo 12:30-12:45 URL" (solo ese pedazo) y NUEVO "corte 1:52:10-1:53:40 ID" (recorta sin internet un video que ya está en listos). Partidos completos: nunca bajarlos enteros; usar tramo o corte (device_stage_files solo trae hasta 400 MB).
- Búsquedas: "video ytsearch5:tema" (el descargador baja el primero de menos de 20 min). Nunca ytsearch1: trajo partidos completos de 2–4 GB que bloquearon la cola.
- (22/12) Post oficial de Emelec en X: Jordan Mohor (lateral izquierdo, 26 años, llega de Macará, subcampeón 2026) para 2027. Imágenes en lotes/img/2026-12-20/: mohor-cara-vertical.jpg (cara y camiseta en vertical, sin letras; "foco" [0.37, 0.38]; la versión horizontal mohor-cara.jpg sale tapada en la portada), mohor-emelec.jpg (afiche completo "JORDAN A LA ZURDA") y mohor-emelec-vertical.jpg. Crédito: "Imagen: Emelec (@CSEmelec)".
- (22/12, tarde) YouTube bloquea el buzón de la laptop ("Sign in to confirm you're not a bot") y el descargador no logra usar las cookies (Chrome abierto bloquea su base; Edge falla con DPAPI). TikTok SÍ baja sin cookies (`video https://www.tiktok.com/@cuenta/video/ID`); X baja solo si el tuit tiene video propio. Fotos de notas: con Claude in Chrome se abre la imagen original del medio y se captura con zoom (sale en /tmp/claude-chrome-screenshots-*/), crédito al medio.

## Informes especiales con clips y escudos (22/12, correcciones de Mui)
- Los primeros minutos enganchan con CLIPS y ESCUDOS de los equipos que se nombran, no con texto. Nunca la misma pantalla más de 2,5 s en todo el informe (también en la segunda mitad: partir listas y citas con golpes cortos, escudos o clips).
- Nunca fondos negros: usar los fondos con el logo del canal y los colores de cada club (BGS/clubbg en scripts/guineo/informe-piramide/scenes.py). También en capítulos y en la apertura 3D.
- Meter clips genéricos de equipos de Segunda (hinchada, camerino, llegada, medallas) como apoyo.
- En partes de amaños, deudas o "clubes de papel" NO usar clips reconocibles de un club que no es parte del caso: la imagen lo estaría acusando. Solo gráficos, fondos desenfocados y la persona que declara.
- Motor de tomas: scripts/guineo/informe-piramide/shots.py (tv, full, crest, wall, big, img, ybig) + timeline.py (segundo a segundo) + render2.py + final.py.
- Escudos nuevos en lotes/img/escudos/: patria, rio-aguarico, deportivo-quito, el-nacional, olmedo, mineros-sc-ecuador, america-de-quito, dunamis-04, insutec, cumbaya y segunda-ec-*.png.
- YouTube sigue bloqueando la laptop aun con cookies y Deno (22/12, 14:50). X y TikTok SÍ bajan: buscar ahí primero. "corte" y "final" sirven para sacar pedazos de partidos ya bajados.

## Portadas con IA externa + cortos del informe (23/12, Mui)
- Portada de YouTube de los informes: Claude le escribe a Mui un "súper prompt" para otra IA (ChatGPT/Gemini), SIN texto ni escudos, con el tercio izquierdo vacío y la esquina inferior derecha libre; ella genera la imagen y Claude le pone encima texto (máx. 4–5 palabras), escudos reales y logo. Salió muy bien con "La pirámide rota": usar siempre ese camino.
- Revisar los colores de camisetas de la imagen de IA: que no contradigan la historia (los que suben no pueden llevar los colores del que se quedó) ni parezcan otro club; se recolorea en Python y se pone el escudo al lado.
- lotes/img/2026-12-23/piramide-rota-ia.jpg: imagen de la pirámide partida que generó Mui con IA. Miniaturas en scripts/guineo/miniaturas/piramide-rota-A.png y -B.png.
- Cortos verticales de un informe: scripts/guineo/informe-piramide/cortos.py (tomas) + cortos_final.py (audio, subtítulos y montaje). Se cortan de la voz real de Mui por marcas de palabra; 35–41 s; primer cuadro = portada; cierre SÍ/NO + "Informe completo en nuestro YouTube".

## Futbolistas 3D estilo anime y goles recreados (Mui, 23/12/2026)
- Mui pidió caras más estéticas y detalles pequeños, y mandó la referencia lotes/img/referencias/futbolista-anime-mui.jpg: ese es el estilo de los personajes 3D de Guineo (antes: muñecos redondos).
- Idea suya: combinar imágenes 2D con 3D para mostrar goles de los que no hay clip. Motor en scripts/guineo/animacion/mundo3d (LEEME.md, historias/gol-chilena.js). Siempre con el rótulo RECREACIÓN.
- Acabado de cine para mundo3d (24/12, Mui pidió pasarlo a los agentes): en historias nuevas, `escena({cine:{lente:.32}})`; para probar en una vieja, `grabar.py <historia> --cine 1`. Césped con detalle, fondo desenfocado y luces con brillo. Solo escenas 3D, no fotos ni clips. Detalle en LEEME.md.
- **Ambiente según el partido (Mui, 24/12):** en toda recreación la tribuna es la del partido que se recrea: mayoría con colores del local (ej. Emelec de local = gente de azul y plomo) y un sector con los de la visita. Se pone en `PARTIDO` de la historia (mundo3d/ambiente.js, ver LEEME.md). Antes, verificar con fuente: local, hora, si hubo hinchas visitantes y uniforme de ese año.
- Gol recreado: Ángel Mena, Barcelona SC 1-1 Emelec, final de ida 17/12/2014 (mundo3d/historias/mena-2014.js; sin hinchada visitante; el Capwell lo vio en 2 pantallas gigantes). Partido completo de referencia: youtube.com/watch?v=un7qjeJCF4c (gol en 20:40–20:52 del video). Plantilla para otros goles reales.

## UN SOLO agente: temas + tendencias + reels (Mui, 24/12/2026, corrección)
- Error de Claude: el agente de tendencias del 22/12 callaba si no veía "señal fuerte", hacía 1 sola búsqueda y no buscaba efemérides. El 24/12, a la misma hora y con el mismo radar, dijo "sin novedad" y el de noticias propuso 8 temas.
- Desde el 24/12 hay UN solo agente ("Guineo · Temas, tendencias y reels") a las 6:28, 12:28, 16:28 y 20:28. NUNCA termina en silencio: mañana hasta 10 temas + 1–2 formatos + efeméride; las demás rondas, los 3–5 mejores temas NUEVOS y la 🔥 ALERTA si la hay.
- No se descarta un tema por no tener ecuatorianos si es enorme (el 24/12 los dos agentes se perdieron el título de Cristiano y sus 992 goles, con 34 medios).
- (Mui, 24/12) Los temas llegan SIEMPRE, aunque la laptop esté apagada: el agente corre en la nube. TODO en un solo agente y un solo chat: nada de una tarea para temas y otra para clips. Los reels van con clips siempre. Si la laptop está conectada, los baja sin preguntar; si no, pide a Mui que la encienda, abra ese mismo chat en la app de Claude y escriba "lista".
- Lo que queda en "vigilar" se vuelve a revisar en la ronda siguiente.
- El radar (radar.py) trae ahora noticias_ecuador primero, noticias_mundo y otros_ecuador, mira 15 h en la mañana y 8 h el resto del día, y marca "ya_propuesto". GitHub se salta horas de la Action: cada ronda la lanza ella misma.
- Efemérides: lotes/efemerides/banco.json (por MM-DD, con fuente y estado). Mirar hoy Y mañana, para producir con un día de anticipación. Lo que se verifique se agrega al banco.

## Revisar y corregir ANTES de entregar (Mui, 24/12/2026 — TODOS los proyectos y agentes)
- Claude revisa su propio trabajo antes de entregarlo y corrige lo que encuentre; Mui no tiene que ser quien descubra el error. Se prueba con datos reales, se mira el resultado final (video, imagen, código corriendo, lista de temas) y recién ahí se entrega.
- Si algo no se pudo probar, se dice claramente en la entrega.

## Recordatorio de Mui (24/12/2026): todos los recursos y cero redundancia
- Al aprobar los temas del 24/12 (Preciado, Josué Caicedo, Johvani Ibarra + posible once de Emelec 2027) Mui repitió: "usar todos los recursos que hemos incorporado y en el guion no redundar en ciertas palabras". Se aplica a TODO reel: antes de mandar el guion, releerlo entero (Mui + Andrea + textos de gráficos) y cambiar cada palabra o familia repetida (ej. "vuelve/regreso/volver", "Emelec" frase tras frase, "campeón/campeonato"); y cada reel lleva la lista "Recursos:" con la capa Remotion, `resaltar`, 2–3 stickers, 1 momento de cine, cifra/fichas o gráfico de datos, clip o foto real y fondo propio.
- Posible once (pedido de Mui, 24/12): si el club aún no tiene todos los puestos cubiertos, el once se arma con lo CONFIRMADO por fuentes (refuerzos oficiales + jugadores con contrato o continuidad publicada) y los huecos van como "?" en la tarjeta `alineacion`, con el rótulo "POSIBLE ONCE · ARMADO POR GUINEO"; nunca se rellenan con rumores como si fueran fichajes.

### Regla de Mui: cuerpos de los futbolistas 3D (24/12/2026)
- Cuerpos siempre simétricos (lado izquierdo = lado derecho) y con las proporciones de pierna del modelo original: muslos nunca gruesos.
- Camiseta y short sueltos, "puestos y no pintados": tela lisa, sin músculos marcados, con mangas anchas y pliegues.
- Cada cuerpo se ajusta a la talla y al peso reales del jugador; si no hay dato, se avisa que es estimado.
- Cuello corto y natural, nunca largo: el mentón queda justo sobre el cuello de la camiseta, también en los altos y de cara alargada (ej. Haaland).
- Parados: espalda recta, piernas estiradas y paralelas, brazos relajados; nunca jorobados. La inclinación hacia adelante es solo para correr (la carrera actual está aprobada).
- Bíceps y mangas en proporción con el resto del cuerpo: nunca brazos más gruesos que la pantorrilla.
- La cabeza estilo anime ya está aprobada: no se cambia. A las figuras se les ponen rasgos propios (peinado, barba, tono).

## Reel de Orense y muestra de la tregua de 1914 (24/12/2026)
- La voz clonada deforma "Orense" ("Orenza") y a veces "hoy ya es": usar "el Bananero" o "el equipo de Machala" en frases con "voz": "mui"; "Orense" va en pantalla o con Andrea.
- Si la pregunta final del clon no sube al final, corregir solo la entonación de los últimos 0,4 s con praat-parselmouth (+32 %), sin tocar la voz.
- En la nube, la capa Remotion necesita REMOTION_CHROME=/opt/pw-browsers/chromium_headless_shell (si no, el reel sale sin subtítulos animados).
- Enumeraciones: los nombres se apilan de abajo hacia arriba, así ninguno pasa por encima de otro al caer.
- Soldados de 1914 en mundo3d/heroe.js: opciones `abrigo`, `gorro` ('plato' británico, 'aleman'), `manga` y `pantalon`. Historia: historias/tregua-1914.js.

## Tono de Guineo Animación según la historia (corrección de Mui, 24/12/2026)
- La estética sigue el PESO de la historia: una guerra, tragedia o drama nunca va alegre, limpia ni con adornos (nada de árboles de Navidad, nieve de postal, cielos celestes ni caras sonrientes). Barro, humo, lluvia, ruina, colores apagados, caras tensas y sucias.
- El contraste cuenta la historia: todo lúgubre y el color, la luz y las sonrisas se abren SOLO en el momento del fútbol; después vuelve lo oscuro. La portada lleva el mismo tono (en dramas, a pantalla completa y oscura, sin bloques amarillo y verde).
- Sin sangre ni cadáveres en pantalla. En historias de 1914 no hay gas ni máscaras (el gas llegó en abril de 1915): el humo es de artillería.
- Motor 3D: `heroe.js` acepta `barro` (0 a 1: tiznes, ojeras, abrigo sucio) y `gorro.tipo:'pico'` (casco prusiano). Arreglados los puntos de la mandíbula en el infinito (barra negra de perfil) y el hueco negro de las axilas.
- **Tregua de 1914, video completo (24/12):** 26 tomas en 44 s (`historias/tregua-1914.js`). Los tiempos salen de `tregua-1914.tiempos.json`, que calcula `mundo3d/voces.py` a partir de una carpeta con `0.wav…9.wav` y `guion.json` (copia en `lotes/voces/tregua-1914/`). Para cambiar el clon por la grabación de Mui: reemplazar sus N.wav (0, 3, 5, 7, 9), correr `voces.py` y `grabar.py --voz`; tomas, títulos y subtítulos se reacomodan solos.
- `sonido.py` tiene modo `lugubre` (evento `['lugubre',0,0]`): apaga la música alegre y suma dron, lluvia, viento, canon, bala, choque, pala, calida y final; el fondo baja unos 10 dB cuando hay voz. REVISAR siempre voz contra fondo: la primera mezcla tenía los cañones tan fuertes como la voz.
- Tarda unos 20 min en 2 núcleos (humo y lluvia). Subtítulos en y=1610: la pelota y los pies van por encima de y=1500.
- **Aprobado por Mui (24/12): "Me encanta el reel así".** La tregua de 1914 es el modelo de Guineo Animación para historias dramáticas: tomas de 1 a 3,5 s, luz que cambia con la historia, silencio antes del giro, títulos grandes arriba y subtítulos abajo.

## Cierre sin botones de SÍ / NO (corrección de Mui, 24/12/2026 — todos los reels y agentes)
- La pregunta final sigue siendo CERRADA, pero ya NO se ponen en pantalla las opciones SÍ / NO: se sobreentienden. Tampoco "👍 SÍ / 👎 NO" ni "¿SÍ o NO?" en los textos de las redes (Meta reduce el alcance de lo que pide votos, etiquetas o reacciones: transparency.meta.com, "Engagement bait").
- En su lugar, una forma natural de invitar a comentar, distinta en cada video y ligada al tema: globo de comentario a medio escribir para completar ("Hoy le doy tregua a…"), una duda real o una anécdota propia. Función `comenta()` en `historias/tregua-1914.js`. Dejarla al menos 3 s en pantalla.
- Las opciones A/B con nombres (dos jugadores, dos equipos) sí pueden mostrarse cuando la pregunta las necesita.
- `grabar.py <historia> --desde N --voz voz.wav` regraba solo desde el segundo N y reutiliza el resto (6 min en vez de 20).
- **Los 7 gatos de Racing (24/12/2026, sale el 27/12):** `historias/gatos-racing.js`, 24 tomas en 46 s. Reutilizable: `relato.js` (subtítulos, títulos, sello, globo de comentario, cierre), gato negro, luna, arco, tribuna con hinchas, antorchas, hoguera, copa, sillón y papelitos. Sonidos nuevos: maullido, grillos, fuegos, ollas.
- Leyendas: sello LEYENDA en pantalla y "dicen" o "cuenta la leyenda" en la voz. Animales siempre vivos. Crisis políticas: humo, fuego y cacerolas; nunca represión ni caras de políticos.
- `voces.py`: las cifras se miden por cómo se leen ("dicho") y la pausa más larga elige su signo; revisar en su salida que cada ancla caiga donde se respira.
- Regrabar con `--desde` siempre en segundo plano: 18 s de video tardan unos 11 min.
- **Voz real de Mui en Guineo Animación (24/12):** `lotes/audio/tregua-1914-mui.m4a` (5 frases, 30 s). Pasos: limpiar con VOZ_REDES, cortar por silencios, transcribir con Whisper en la Action (`cinecode/job.sh`) y pasar sus tiempos a `guion.json` como `palabras` (subtítulos exactos) con `"gana": 2.5` para que vaya por encima de Andrea. Quitar la respiración antes de la primera palabra: el gancho entra de golpe. Si cambia una palabra del guion, se corrige el subtítulo a lo que ella dijo.
- **Contar guiones de voz (24/12):** `python3 scripts/guineo/contar_guion.py guion.md` cuenta las palabras como se LEEN (380 son 3 palabras, 2-0 son 3) y da la duración a 167, 170 y 175 ppm por sección. Un informe de 9:30–10 min pide ~1.560 palabras habladas. Usarlo siempre antes de entregar.
- (25/12) Una corrida de Cinecode puede quedarse "in_progress" sin empezar la voz (se atascó 1 h en "checkout"). A los 3 min de lanzarla, mirar el PASO en curso (`actions/runs/<id>/jobs`), no solo el estado: si no está en "Ejecutar tarea", cancelar y relanzar. Las 4 frases clonadas normales tardan ~20 min.
- (25/12) Cuórum = mitad más 1: calcularlo antes de corregir una cifra de un medio (4.068 → 2.035; dos notas publicaban 2.036). Dibujos reutilizables en lotes/img/2026-12-25/: encebollado (con urna y estadio amarillo) y premios (3 televisores con lazo y cervezas).

- (26/12, reel SAD de Emelec) Lote `lotes/2026-12-26-emelec-sad.json` (39 s, voz clonada + Andrea). Dibujos nuevos reutilizables en `lotes/img/2026-12-26/`: `emelec-sad-urna-azul.png` (urna de vidrio con lazo azul y plomo en un estadio azul) y `emelec-sad-socios-votan.png` (fila de socios de azul votando, de espaldas). El clon dijo "Emelette" / "MLK" por **Emelec** en las 6 tomas y "Wat" por **Auad**: en frases clonadas, decir "el Bombillo" en vez de Emelec (el nombre va en pantalla) y dejar los apellidos raros a Andrea. Leer siempre en el log de la Action la línea de cada toma (la transcripción entre corchetes) antes de entregar.

## Agente con laptop SIEMPRE (Mui, 26/12/2026, corrección)
- Mui reclamó que el agente no estaba conectado a Descargas. Desde el 26/12 corre la versión con laptop (Descargas conectada) y la de la nube queda en pausa. Mui aceptó que, con la laptop apagada, una ronda puede no salir. Reemplaza la nota del 24/12 de correr en la nube.
- (26/12, 12:05) Causa: la versión de la nube NO puede ver la laptop aunque esté encendida (falló el 25/12 y el 26/12 a las 10:20). La corrida de las 11:25, ya con la versión de laptop pero lanzada A MANO, también arrancó sin ella; la prueba a mano del 24/12 tampoco respondió. Las corridas por HORARIO del 22 y 23/12 (6:28) sí bajaron clips. Regla: no lanzar este agente a mano; dejarlo correr en su horario.
- (26/12) Antes de pedir "video URL" mirar la duración: una transmisión en vivo bajó 1,8 GB y ocupó el buzón 6 min. Si dura más de 20 min o dice EN VIVO, usar "tramo".
- Antes de decir "la laptop no está en esta sesión": cargar las herramientas con ToolSearch (mcp__remote-devices__get_device_info y compañía), llamar a get_device_info y reintentar 2 veces más. Volver a probar cuando Mui apruebe temas o escriba "lista". Cada ronda dice y anota el estado real de la laptop.
- Reels sobre un comunicado oficial: el comunicado sale en pantalla con crédito, y el guion no afirma nada que el comunicado no diga sin marcarlo como tentativo.

## Rumor de Barcelona SC por el Colo Ramírez (Mui, 26/12/2026)
- Captura que mandó Mui (post de @rodovint que cita a Lautaro Faure, @Lautaa__13): `lotes/img/2026-12-26/barcelona-ramirez-rumor-captura.jpg` (original). Recortes: `ramirez-rumor-tuit-faure.jpg` (solo el texto del post de Faure, sin la cuenta que cita ni botones), `ramirez-newells-festejo.jpg` (foto del jugador con la camiseta de Newell's, sin texto) y `ramirez-newells-vertical.jpg` (1080×1920, cara a y≈1000 para la portada; `"foco": [0.5, 0.52]`). Foto de baja resolución (sale de la captura): sirve para portada, pero si aparece una mejor, usarla.
- Datos verificados (26/12): Juan Ignacio "Colo" Ramírez, delantero uruguayo, 29 años (n. 01/02/1997). Goleador del Campeonato Uruguayo 2023 con Nacional (18 goles). Newell's lo compró en enero de 2024 a pedido de Mauricio Larriera, entonces DT leproso; contrato hasta el 31/12/2027 y negocia su salida. 2026 con Newell's: 4 goles en 24 partidos (La Capital). Larriera fue anunciado DT de Barcelona SC el 25/12/2026. El rumor lo publicó el periodista Nicolás Ayala y lo repitieron Studiofútbol, Bolavip y El Futbolero: sin confirmación del club.
- Escudos correctos: `lotes/img/escudos/Barcelonasc.png` y `lotes/img/escudos/newells.png` (recortar el borde transparente con getbbox para que salgan del mismo tamaño que el de Barcelona).
- (26/12) Cualquier push que toque `scripts/guineo/**` (también solo RECURSOS.md) dispara "Generar reels" con el `lotes/actual.json` que haya y vuelve a renderizar un lote viejo. Al anotar reglas o recursos, poner `[skip ci]` en el mensaje del commit. Para un reel suelto sin pisar `actual.json`, guardar el lote como `lotes/AAAA-MM-DD-tema.json` y lanzar la Action a mano con `inputs[lote]`.
- (26/12, reel Ramírez) Lote: `lotes/2026-12-26-barcelona-ramirez.json` (39,3 s; Release reels-20261226-2145-386). Lecciones: (1) un titular encima de una captura de texto (post de X) la tapa y generar.py la oscurece: en esa escena va `"grafico": {"tipo": "ninguno"}` y el rótulo ("SOLO UN RUMOR") se hornea en la imagen vertical, arriba de la tarjeta, con la tarjeta de ≤ 900 px de ancho (generar.py amplía ×1,1). (2) Foto horizontal chica (de una captura): generar.py la amplía ~×5 y la cara llena la pantalla, así que cifras y titulares la tapan; preparar antes una vertical con la foto a ~700 px de alto (`ramirez-cara-chica-vertical.jpg`, foco [0.57, 0.45]). (3) En la portada no poner escudos en las esquinas si el subtítulo pasa por ahí (lo tapaba). (4) El clon dijo "artiero" por "artillero" en las 6 tomas: usar "atacante". Dijo mal "Guineo Comunicaciones" en 5 de 6 tomas: en el cierre clonado, "Síguenos para…" sale limpio a la primera.
- (Mui, 26/12) "El reel no tiene sonido" en su iPhone: generar.py entrega el audio en mono (AAC 44,1 kHz). Antes de entregar cualquier mp4, pasar el audio a estéreo sin cambiar el video ni el volumen: `ffmpeg -i in.mp4 -map 0:v:0 -map 0:a:0 -c:v copy -af "pan=stereo|c0=c0|c1=c0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart out.mp4` (con `-ac 2` el volumen baja 3 dB; con `pan` queda igual).

## Rumor de Emelec por Lucas de los Santos (Mui, 26/12/2026)
- Captura que mandó Mui (post de Nico Musetti, @nicomusetti, en X): `lotes/img/2026-12-26/emelec-de-los-santos-captura.jpg` (original). Recortes: `de-los-santos-tuit-musetti.jpg` (solo el post, sin barra del teléfono ni botones) y `de-los-santos-defensor-foto.jpg` (300×288, el jugador con la camiseta violeta de Defensor, sin el botón "+"; foto chica: preparar una vertical con la foto a ~700 px de alto, como la del Colo Ramírez).
- Datos verificados (26/12): Lucas Paul de los Santos Ruiz Díaz, uruguayo de Paysandú, 25 años (n. 26/07/2001), volante que también juega de central (FutbolEcuador; FotMob lo pone de central). Formado en Defensor Sporting; pasó por Puebla y Celaya (México) y volvió a Defensor en 2025. 2026 en la Liga AUF: 27 partidos (22 de titular), 0 goles, 0 asistencias, 3 amarillas y 2 rojas (FotMob). Contrato con Defensor hasta el 31/12. Rumor de Musetti y de Nicolás Ayala (FutbolEcuador): acuerdo de palabra, pedido de Alfredo Arias, sin anuncio del club. No hay registro de que Arias lo haya dirigido.
- Escudo de Defensor Sporting: todavía NO está en `lotes/img/escudos/` (Commons y TheSportsDB no se alcanzan desde la sesión).
