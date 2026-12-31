# Lectura semanal de métricas (Mui eligió "Las 6", 31/12/2026)

Para la revisión programada de cada lunes (la del canal "viralidad", lunes 12:47 desde el 4/1/2027; Mui dijo "Pasa las 5" el 31/12). Cumple la regla de GANCHOS VIRALES:
"Lectura de métricas con los 3 mejores y 3 peores por red cada semana".

## Qué leer en Metricool (marca guineocomunicaciones, id 7695435, zona America/Guayaquil)
Semana: lunes a domingo anteriores. Con `getAnalyticsDataByMetrics`:
- **TikTok** (red principal de LigaPro y polémica): TKPO02 fecha, TKPO05 texto, TKPO06 duración, TKPO07 vistas, TKPO09 comentarios,
  TKPO10 compartidos, TKPO13 vio completo, TKPO15 tiempo medio. Si TKPO13/TKPO15 vienen vacíos, decirlo: sin retención solo se
  puede juzgar si entraron (vistas) y si comentaron (cierre), no si se fueron rápido.
- **Instagram reels**: IGRE02, IGRE03, IGRE23 vistas, IGRE07 comentarios, IGRE24 tiempo medio, IGRE30 se saltaron en 3 s, IGRE27 retención.
- **YouTube** (videos publicados en el rango): YTVP02, YTVP17 título, YTVP06 vistas, YTVP08 duración media vista, YTVP11 comentarios.
- **Facebook** no está conectado en Metricool (31/12): esa red se pide a Mui o se lee de su página si hay acceso.
Si una red devuelve 0 filas, decir que Metricool no trajo datos de esa red (no que no se publicó nada).

## Cómo se diagnostica (de las reglas de ganchos)
- Entran y se van rápido (muchas vistas, poco tiempo medio o mucho salto en 3 s) → el gancho prometió de más.
- Se quedan pero entran pocos (buen tiempo medio, pocas vistas) → falla el gancho: portada, primer cuadro o título.
- Se quedan y no comentan (buen tiempo, comentarios casi en cero) → falla el cierre (la pregunta).
- Ningún gancho salva un tema aburrido: si los 3 peores comparten tema, se dice que hay que cambiar de tema.
- Un tema repetido (resubido) se compara con su primera vez.

## Dónde se anota
1. `lotes/metricas/AAAA-MM-DD_al_DD.md`: por red, los 3 mejores y los 3 peores con sus cifras, el diagnóstico de cada uno en 1 línea
   y 1 a 3 lecciones de la semana.
2. `lotes/ganchos/banco.md`: si un reel de los 6 usó una entrada del banco (dice "estilo G-00N" en su borrador), llenar su "Resultado".
3. Lecciones que cambian cómo se hacen los reels → RECURSOS.md (sección de métricas), con fecha. Commit con `[skip ci]`.
4. A Mui, en su chat: 3 a 5 líneas con lo que funcionó, lo que no y qué se cambia; sin tablas largas.
