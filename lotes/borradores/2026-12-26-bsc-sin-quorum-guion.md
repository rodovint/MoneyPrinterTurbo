# Reel · Barcelona SC sin quórum (26/12/2026) — PENDIENTE DEL OK DE MUI (guion y portada)
Duración estimada: 35 s de voz (102 palabras a 175 ppm). Red principal: TikTok.
## Guion
1. (mui) Ofrecieron buses, desayuno y sorteos, pero al Ídolo le faltó algo.
2. (andrea) Desde las 08:00 hubo largas filas, con Uquillas y el Chanfle Muñoz. [dicho: ocho]
3. (andrea) Rafael Verduga llegó como candidato único, sin nadie que le compitiera.
4. (andrea) Para elegirlo debían presentarse 2.035 socios. [dicho: dos mil treinta y cinco]
5. (mui) Se acreditaron apenas 1.257, y no hubo votación. [dicho: mil doscientos cincuenta y siete]
6. (andrea) La nueva cita sería el domingo 17 de enero, sin exigir un mínimo de asistentes.
7. (andrea) Pero el reloj corre, porque 14 contratos vencen este 31 de diciembre.
8. (andrea) Sigue a Guineo Comunicaciones para no perderte esta novela torera.
9. (mui) ¿Tú harías la fila el próximo mes?
## Datos
1.257 y anuncio pasadas las 10:00: Studio Fútbol (un solo medio). 2.035 de 4.068 socios: El Universo, La República. Filas desde las 08:00, Uquillas y Muñoz: El Universo. 14 contratos: Primicias.
17 de enero: Mui dice que se decidió en sesión extraordinaria; Studio Fútbol la publica como tentativa, falta oficializar. Si se confirma, "sería" pasa a "será".
Sin nombrar a Emelec: va como reel aparte.
Portadas: A Verduga (img/verduga/verduga.jpg) "FALTÓ ALGO | EN EL MONUMENTAL"; B urna (img/reels-1412/urna.png) "LA URNA | SE QUEDÓ ESPERANDO".
Clip candidato: https://www.youtube.com/watch?v=LXPFNyrIjXE (Studio Fútbol; YouTube, puede bloquearse). Laptop no conectada a las 10:20.
## Emelec (aparte)
Corte de las 10:16: 187 socios de 2.996 habilitados dentro del Capwell (Extra; La República dice 2.727). Sin resultado encontrado.

# ▶️ TRASPASO (26/12): lo termina la versión con laptop
Mui aprobó la portada B, pidió poner el comunicado oficial de @BarcelonaSC en el reel y ajustar el guion a él. El guion vigente es el de lotes/borradores/2026-12-26-bsc-quorum.json (10 frases, ~38 s); reemplaza al de arriba. No lo ha objetado ni aprobado expresamente. El comunicado NO menciona el 17 de enero: es tentativo.
- Voces hechas: clon en lotes/audio/clon/ y Andrea en lotes/voces/bsc-quorum/. Si cambia una frase, hay que rehacer su voz.
- Imágenes y animaciones hechas: lotes/img/2026-12-26/ (portada-bsc-quorum, filas, contratos, barras, calendario, comunicado).
- Falta: clip de las filas del Monumental para la escena 2 (máx. 3 s, ventana TV, crédito). Candidato: https://www.youtube.com/watch?v=LXPFNyrIjXE (Studio Fútbol; YouTube puede bloquear, buscar en X o TikTok).
- Armar: copiar el JSON a lotes/privado-bsc-quorum.json, poner el clip en lotes/privado/bsc-quorum/ y correr: REMOTION_CHROME=<chrome-headless-shell> uv run python lotes/voces/bsc-quorum/armar.py lotes/privado-bsc-quorum.json <salida> (antes: uv sync --frozen y npm ci en scripts/guineo/remotion). El render NO se ha probado.
- Revisar el mp4 y entregarlo con los textos SEO de las 3 redes. Emelec va en reel aparte y Mui pidió esperar el resultado de la votación.
- (26/12, 12:12) YA BAJADO en la laptop: `listos\EN VIVO … [LXPFNyrIjXE].mp4` (1,8 GB, no volver a bajarlo ni traerlo entero). Es la transmisión oficial "Asamblea de Elecciones BSC" desde el Monumental, con 2 presentadores: verificar el canal antes del crédito. Revisados 0:03:00, 0:20:00 y 0:45:00 (cortes en listos): NO se ven filas. Sirve como plano del estadio y del rótulo de la asamblea (0:03:12 a 0:03:20). Para las filas, buscar en X o TikTok, o pedir otros "corte INICIO-FIN LXPFNyrIjXE".

# ✅ REEL ARMADO (26/12, 12:15) — falta el visto bueno de Mui
- Sesión sin laptop: la escena 2 lleva el dibujo de las filas, sin clip. El mp4 se entregó en el chat y NO se copió a guineo-reels.
- 39,6 s, -14,6 LUFS. Cambios: Andrea 10 % más rápida (salía de 42,6 s), comunicado y calendario bajados unos píxeles para no rozar la etiqueta, y volumen subido. La voz clonada no se tocó.
- La fecha del 17 de enero seguía tentativa a esa hora (Vistazo, Studio Fútbol). Si el club la confirma o cambia, corregir la frase 7 y el calendario.
- Textos SEO: 2026-12-26-bsc-quorum-textos.txt. Nada publicado.
