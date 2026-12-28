# Habilidades y recursos para los reels de Guineo · qué hay y cómo elegir (23/12/2026)

Para TODOS los agentes (noticias, tendencias, SRF, Animación, Rebobina, informes, personajes virales). Mui, 23/12: "incorpora todo a la lista de las habilidades y úsalas con los diferentes agentes que generan reel".
Las reglas de RECURSOS.md mandan sobre este archivo. Esto es un menú: NO se usa todo en cada reel.

## 1. Cómo elegir (en este orden; parar cuando el reel ya está resuelto)
1. **¿Qué historia es?** La fila de la tabla 2 da el recurso principal. UNO solo manda en cada reel.
2. **¿Qué material real hay?** Clip con crédito > foto real > dibujo de Cloudflare. Gol, atajada o jugada sin clip: avisar a Mui antes, no taparlo con efectos.
3. **¿Qué dice cada frase?** Número → `cifra` (con `fichas` si se desglosa). Monto de plata → `billetes`; racha → `racha`; comparación de 2–5 → `barras` (28/12, cifras visibles). Comparación → `estadisticas`. Posición → `tabla`. Resultado → `marcador`. Previa → `partido` con hora. Declaración → `cita`. Jugada sin clip en efemérides → `tv` o `retro`. Resto → `titular`.
4. **¿Qué se usó hoy?** Leer "Recursos usados" de los borradores del día y elegir otra combinación.
5. **¿Vale lo que cuesta?** Noticia urgente: solo lo que ya hace generar.py. Lo 3D o lo que se programa a mano queda para Animación, informes y especiales aprobados por Mui.
6. **Máximo por reel:** 1 recurso principal + 2 de apoyo + 1 momento de cine + 2 o 3 stickers. Si algo no ayuda a entender o a quedarse, sobra.

Al proponer el guion, una línea: "Recursos: principal … · apoyo … · por qué …". Al cerrar el borrador: "Recursos usados: …".

## 2. Qué usar según el tipo de video
| Video | Principal | Apoyo | No usar |
|---|---|---|---|
| Noticia o polémica | foto o clip + `portada` | `titular`, `cita`, sticker | 3D |
| Gol o jugada | clip en ventana TV; sin clip, receta J avisando antes a Mui | `marcador`, cámara lenta | recreación sin rótulo |
| Previa | `partido` con hora | `tabla`, alineación | cifras sin fuente |
| Datos del partido | `estadisticas` | `cifra` con `fichas`, `marcador` | más de 5 filas |
| Resumen de año, torneo o jugador | receta A "Tu año en el fútbol" | `cifra`, `tabla`, confeti | colores o nombre de Spotify |
| Efeméride (Rebobina) | gol recreado en 3D (receta J) o jugada `retro` / `tv` | foto de Commons | estética de noticia |
| Guineo Animación | Cine 3D (three.js) + receta C, o receta I (Mundo 3D) | receta D, efectos Lottie | tarjetas sobre escena fija |
| Informe especial 16:9 | clips + escudos | Manim, apertura 3D, recetas D y E | fondo negro, misma pantalla > 2,5 s |
| Personajes virales | motor 2D o Blender del repo | Rigby2D si hay dibujo por capas | caras o frases ofensivas |
| Legionarios | foto del jugador + `cifra` | `tabla`, ruta en mapa | escudo del club equivocado |
| Transmisión, web o servicio de la agencia | cinecode | receta B | estilo de noticia |

## 3. Lo que ya está funcionando
- **Datos:** conector API-Football (`futbol_*`) y football-docs. **Gráficos de datos:** dataviz.
- **Motor:** `generar.py` + capa Remotion (karaoke, gancho, hora, SÍGUENOS) + movimiento de Cinetic + 14 Lottie propios + efectos, sonidos y transiciones de `guineo_fx.py`.
- **Imagen:** fotos de Commons, fotos de Mui, escudos (`lotes/img/escudos`), Dibujos de Cloudflare, arte-y-gifs (Trópico Tipográfico), guineo-miniaturas, portadas con IA externa.
- **Clips:** descargar-videos (buzón de la laptop), ventana TV, cortes y tramos.
- **Voz:** grabación de Mui, su clon (Chatterbox) y Andrea.
- **Animación:** `animar.py` (plastilina), Cine 3D, Blender (`bpy`), cinecode, video-making.
- **Informes:** Manim, apertura `Informe3D`, música propia.
- **Control:** `revisar_lote.py`, hoja de contacto, muestra de portada antes de renderizar.

## 4. Lo nuevo (23/12): 16 repos revisados
Se incorporan las IDEAS como recetas propias, escritas aquí. No se instaló ni se ejecutó código de esos repos, y no se han probado todavía en un reel. Antes de instalar alguno: permiso de Mui.

**Con receta para reels**
- wrap-anything (Butter-Creatives, MIT) → receta A
- claude-copy-style (jasonc00person, MIT) → receta B
- diorama (sloemo01, MIT) → receta C
- threejs-architecture-effects (lhlGitHub, MIT) → receta D
- cutaway (Nyxera0x, MIT) → receta E
- take-one (talsiach, MIT) → receta F
- youtube-research-skills (TubeLabHQ, MIT; sus datos se pagan) → receta G
- rigby2d (jaisurya-dev-art, MIT/Apache) → receta H

**Para otros proyectos, no para reels**
- walk-in-skill (Motionsites-AI, MIT): webs de locales que se "recorren" al bajar; servicio de la agencia.
- reference-to-game (gokayfem, MIT): juegos desde una imagen; Leyendas de Barrio, Tayos.

**En reserva (anotados; no se usan)**
- openfilm: repite lo que hace Remotion.
- speech-studio: hecho para tarjetas NVIDIA; seguimos con Chatterbox.
- effekseer-vfx-skill: efectos para Godot y Unity.
- SculptForge: programa para esculpir a mano (GPL-3.0).
- splat-walkthrough: necesita el escaneo 3D de un lugar.
- factory-skill: simulador de fábricas.

## 5. Recetas

### A. "Tu año en el fútbol" (resumen con datos)
Cuándo: fin de año, fin de torneo, despedida o cumpleaños de un club o jugador. 40–45 s, 8 escenas.
1. `portada`: año + nombre + foto, sin revelar el dato mejor.
2. `cifra` grande que cuenta hacia arriba.
3. Protagonista: foto + su número.
4. Dato raro con remate corto ("El … en …: no paró").
5. `cifra` con `fichas` o `tabla`: top 3, de abajo hacia arriba.
6. Tipo de hincha o de equipo ("Fuiste del grupo SUFRIDOR"), entre 4 o 5 tipos definidos antes.
7. Revelación (60–70 %): el dato del año + confeti si es logro.
8. Pregunta cerrada + invitación a seguir.
El original deja cada escena ~7 s; aquí algo cambia cada 2–2,5 s dentro de la escena. Colores del club o de Guineo; nunca el nombre, logo ni diseño de Spotify. Cada cifra con fuente y fecha de corte ("hasta el 23/12").

### B. Ficha de estilo de un video de referencia
Cuándo: Mui manda un video y dice "quiero algo así".
Mirar máximo 1 minuto en cuadros (ffmpeg) y anotar: fondo, paleta en hex, letra, cómo entra y sale cada cosa (en segundos), cortes por minuto, plano más largo, dónde va el texto, MÁXIMO 3 movimientos firma y qué nunca hace ese editor. Se copia el ritmo y el movimiento; nunca sus imágenes, guion, logos ni cifras. Lo que choque con las reglas de Guineo se descarta. Guardar en `scripts/guineo/estilos/<nombre>.md`.

### C. Personajes con vida (Cine 3D)
Todo personaje principal tiene 5 cosas: respira o se balancea quieto; se desplaza con los pies apoyados; prepara, golpea y se recupera; reacciona; y al salir deja algo cambiado (polvo, red movida, gente de pie). Los de fondo: quieto con vida, desplazamiento y salida.
Movimiento calculado por segundo (función del tiempo), sin azar por cuadro: así se puede repartir el render en varias máquinas.
Para maquetas (estadio, barrio): lente largo, cámara en diagonal desde arriba y sombras duras.

### D. Estadio que se construye solo
Cuándo: historia de un estadio, un club que nace o un ascenso.
Orden: suelo → estructura → tribunas de abajo hacia arriba → techo y torres → banderas y luces. Las piezas grandes primero, cada una cae entera y asienta con peso, sin aparecer transparente; ninguna antes que la que la sostiene. Un solo reloj de 0 a 1 ligado a la voz. Partir de `Escena3D.tsx`.

### E. Despiece ("rayos X")
Cuándo: camiseta, balón, trofeo, botín, VAR. Siempre desde una foto de referencia. Las piezas se separan de a una cuando la voz las nombra, cada una con su propia cámara, y al final se vuelven a armar. Máximo 4 piezas en un reel.

### F. Revisión con ojos nuevos (antes de entregar)
Mirar solo la hoja de contacto y los subtítulos, como alguien que lo ve 1 vez, en el celular y sin sonido:
1. Contarlo en 1 frase. Si no se puede, el guion falla.
2. Nota de 1 a 10: gancho (2 s), lectura en pantalla chica, movimiento, variedad, composición, datos, sonido con imagen.
3. Los 3 peores problemas, con el segundo exacto.
Menos de 8 en algo: corregir eso, 1 sola ronda, y contarle a Mui lo que quede. Nunca decir que pasó si no se revisó. Pedir otro agente revisor solo en informes especiales y si Mui lo aprueba (gasta uso).

### G. Títulos, miniaturas y estructura
- Título: máx. 60 caracteres. Marcar "probado" (la fórmula ya funcionó en Guineo, con el dato de Metricool o YouTube) o "por probar". No llamar probada a una fórmula sin dato.
- El espacio del título se llena con lo que quiere el hincha, no con lo que enorgullece al club.
- Miniatura: unir 1 patrón del tema nuevo + 1 patrón de lo que ya le importa al público; muestra lo que el título calla. Máx. 3 palabras en miniatura de YouTube (informes: 4–5, como ya está aprobado).
- Guion: marcar cada frase como gancho, promesa, tensión, prueba, regancho, mini premio, revelación o cierre. Dos pruebas seguidas sin tensión: reescribir.
- Comparar siempre un video que rindió con uno flojo del mismo canal, no solo mirar el mejor.

### H. Dibujo con huesos (Rigby2D)
Cuándo: personaje 2D que se repite (canal de personajes virales). Exige un PNG transparente por parte (cabeza, ojos, boca, brazos, manos, piernas), todos del mismo tamaño y con las uniones sobrepuestas. Con un dibujo plano NO se puede: pedir las capas. Puede mover los labios con el audio. Instalarlo solo con permiso de Mui.

### I. Mundo 3D: diorama + huesos + arquitectura en una sola animación
Cuándo: una historia con personaje, lugar y transformación (barrio que se vuelve estadio, club que nace, ascenso, sueño cumplido). Motor en `scripts/guineo/animacion/mundo3d/` (leer su LEEME.md). Fórmula: gancho con el personaje en acción → dice su frase → conflicto → acción que dispara el cambio → el lugar se transforma → revelación → pregunta. No usar en noticias del día.

### J. Gol recreado 2D + 3D
Cuándo: gol o jugada importante sin clip disponible, o gol antiguo. Plantilla: `mundo3d/historias/mena-2014.js` (gol real, 20 s). Piezas listas: `cancha.js` (césped, arco, red, balón, vallas), `ambiente.js` (hinchadas, banderas y luz del partido), `cine.js` (acabado), `heroe.js` (jugadores).
Estructura que funcionó: estadio lleno → recuperación → pase visto desde atrás → carrera de frente → remate en cámara lenta → red → reacción de las 2 hinchadas → pizarra en 3 pasos → por qué importa hoy.
Reglas en RECURSOS.md ("Goles recreados en 3D"). Se graba sin laptop: Action `mundo3d.yml`; el mp4 y la hoja quedan en el Release `mundo3d`.

### K. Mirar, corregir lo más falso y volver a mirar (idea de motion-studio, seeconever, MIT)
Cuándo: Guineo Animación, Mundo 3D, goles recreados y aperturas de informes. No en noticias del día.
1. Primero figuras grises con la cámara y los tiempos finales: si 6 cuadros no cuentan la historia, se cambia la cámara antes de decorar.
2. Mirar 6 cuadros y anotar las 3 cosas MÁS FALSAS, en este orden: luz, contacto con el piso, tamaño, material, cámara, efectos. Corregir UNA por ronda, comparar antes y después, y deshacer si no mejora. Mínimo 3 rondas.
3. Movimiento: el pie que pisa no se desliza; nada salta de un cuadro a otro salvo un golpe; tras un momento grande, pausa de 0,3 a 0,6 s.
4. Peso: lo pesado arranca lento y tarda en parar; el golpe dura 1 a 3 cuadros y la reacción 8 a 20.
5. Sonido: cada golpe lleva un clic corto y un cuerpo; los repetidos cambian un poco de tono y volumen; silencio antes del momento grande.
No se instaló nada del repo. Quedan fuera Unreal, Genesis e Infinigen (piden otra computadora) y LYGIA (su licencia no permite uso comercial).

## 6. Estado
- 25/12: receta K escrita; su medición de pies se probó en El Profe, todavía no en un reel.
- 24/12: receta J probada con el gol de Mena (final de ida 2014). Sin datos de retención todavía.
- 23/12: receta I probada con "Del barrio al estadio" (21 s, muestra sin publicar); recetas A, C y D con muestras cortas. Faltan datos de retención.
- Recetas B, E, F, G y H: escritas, sin probar en un reel. La primera vez que se use una, anotar aquí fecha, video y resultado (retención y "se quedaron para mirar"). Si baja la retención frente a reels parecidos, se quita.
