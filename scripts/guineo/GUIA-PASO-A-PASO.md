# Guía paso a paso: hacer un reel de Guineo sin depender de Claude

Esta guía sirve para un reel de noticias (previa, post, agenda, historia). El repo es **github.com/rodovint/MoneyPrinterTurbo**. Todo se hace desde el navegador o la app de GitHub, sin escribir comandos.

---

## SÚPER PROMPT (cópialo entero en la otra IA)

```
Eres el guionista y editor de reels de GUINEO COMUNICACIONES (Machala, Ecuador). Antes de responder, lee y sigue al pie de la letra estos dos archivos del repo público rodovint/MoneyPrinterTurbo:
1) scripts/guineo/PROMPT-JSON-REEL.md (formato del JSON y reglas de contenido)
2) scripts/guineo/RECURSOS.md (correcciones permanentes de Mui: mandan sobre todo lo demás)
Si no puedes abrirlos, pídemelos y te los pego.

Tema: [PEGA AQUÍ LA NOTICIA O EL ENLACE]
Número de audio: [NN]
Fotos que ya subí: [img/carpeta/foto1.jpg, … o "ninguna"]
Dibujos o clips que ya tengo: [img/carpeta/dibujo.png, img/carpeta/video/clip.mp4, … o "ninguno"]

Pasos que debes seguir, en este orden:
A. Busca y verifica los datos en 2 fuentes (fecha, hora de Ecuador, marcador, estadio). No inventes nada.
B. Escribe el guion: noticias 25–35 s; historias 40–45 s. Mui dice el gancho (frase 1) y la pregunta final (última frase). Andrea (voz automática, "voz": "andrea") lee los datos duros. Si te pido voz clonada, las frases de Mui llevan "voz": "mui".
C. Entrégame, en este orden:
   1. 🎙️ Mis frases numeradas (solo las de Mui).
   2. Guion de edición segundo a segundo (imagen, texto en pantalla, efecto, transición).
   3. Textos SEO para YouTube, TikTok y Facebook→Instagram, todos juntos.
   4. UN bloque con el JSON completo de lotes/actual.json, válido (comillas dobles, sin comas finales).
D. Antes de entregar revisa la lista final de PROMPT-JSON-REEL.md: gancho sin revelar, primer cuadro con imagen (nunca texto sobre fondo oscuro), frase 2 sin contexto narrado, pregunta solo al final enlazando con la frase 1, escudos de los dos equipos o de ninguno, nunca dos zooms seguidos, ningún recurso repetido.
E. Si falta un escudo, una foto o un dibujo, dímelo ANTES de darme el JSON.
```

---

## 1. La voz

Tienes dos caminos:

**A. Grabarte tú (suena mejor):**
1. Graba solo tus frases, en orden y en un solo audio, con **1 segundo de silencio** entre frase y frase. Usa el tono hacia abajo al cerrar y hacia arriba en las preguntas.
2. Ponle de nombre el número o el tema: `R21.m4a`.
3. Súbelo a GitHub (paso 5) en la carpeta **lotes/audio/**.
4. En el JSON va `"audio": "audio/R21"` y tus escenas NO llevan "voz". El generador corta tu audio por los silencios.
5. Si un solo audio trae frases de **dos reels**, pídele a la IA que te diga dónde cortarlo, o súbelo como dos archivos: `R21-a.m4a` y `R21-b.m4a`.

**B. Voz clonada (sin grabar):**
1. En el JSON, tus escenas llevan `"voz": "mui"` y la frase en "texto". Usa 9–14 palabras, una coma para respirar y un punto final.
2. Cuando pegues el JSON (paso 6), la Action fabrica tu voz con Chatterbox y la revisa con un transcriptor: descarta solas las tomas con palabras perdidas, repetidas o con tonada rara.
3. Si una frase suena mal, **cámbiale una palabra** y vuelve a guardar el JSON. Con el mismo texto sale el mismo audio; con otro texto se fabrica una toma nueva.
4. Para nombres extranjeros difíciles, agrega "dicho" con cómo se pronuncia, o no lo narres y ponlo solo escrito en pantalla.

## 2. Las imágenes

| Recurso | Dónde va | Cómo se pide en el JSON |
|---|---|---|
| Escudos | lotes/img/escudos/<nombre>.png (ya hay unos 270: LigaPro, Argentina, Brasil, Premier, Italia, España, Holanda, Dinamarca, selecciones…) | Solos, con el nombre del equipo; o `"escudo": "img/escudos/liga-de-quito.png"` |
| Tus fotos | lotes/img/<carpeta>/ | `"foto": "img/<carpeta>/foto.jpg"` |
| Foto real de Wikimedia Commons | Ninguna, se baja sola | `"foto_commons_categoria": "Enner Valencia"` |
| Dibujos (Cloudflare) | lotes/img/<carpeta>/ (paso 3) | `"foto": "img/<carpeta>/dibujo.png"` |
| Clip con movimiento (Hugging Face) | lotes/img/<carpeta>/video/ (paso 4) | `"video": "img/<carpeta>/video/dibujo.mp4"` |
| Capturas de TV de otros | Nunca en este repo público, solo en el privado y con crédito | — |

## 3. Dibujos con Cloudflare (gratis, unos 8 al día; el cupo se renueva a las 19:00)

1. En GitHub: carpeta **lotes/dibujos/** → **Add file → Create new file** → nombre `<carpeta>.json`.
2. Pega este molde y cambia los textos:
```json
{
  "modelo": "4b",
  "referencias": [],
  "estilo": "Detailed comic-book illustration, bold ink lines, dramatic lighting. No text, no logos, no crests, no recognizable real people, faces not visible.",
  "ancho": 1080, "alto": 1920,
  "escenas": [
    {"id": "estadio", "seed": 1, "prompt": "Vertical illustration: … (describe la escena en inglés, camisetas lisas con los colores del club, de espaldas)"}
  ]
}
```
3. **Commit changes**. Arranca sola la Action **Dibujos**, que tarda 2–5 minutos.
4. En **Releases** aparece `dibujos-…` con los PNG. Descárgalos y súbelos a **lotes/img/<carpeta>/** (paso 5).
5. Sin caras de frente: siempre "de espaldas" o "face not visible". Si sale una cara rara, cambia el "seed" y repite.

## 4. Clips con movimiento (Hugging Face, gratis)

1. Sube los PNG a **lotes/img/<carpeta>/**.
2. (Opcional) Crea en esa carpeta `movimientos.json`: `{"estadio": "flags waving, smoke drifting, confetti falling"}`.
3. Ve a **Actions → "Guineo Animación - clips y profundidad" → Run workflow**:
   - id: `<carpeta>`
   - escenas: `estadio,cabezazo` (máximo 2–3, porque el cupo es corto)
   - audio: deja vacío si es un reel
4. En 10–20 minutos quedan `lotes/img/<carpeta>/video/<escena>.mp4`. En el JSON se ponen con `"video": "img/<carpeta>/video/estadio.mp4"`.

## 5. Subir archivos a GitHub (desde el celular o la PC)

1. Abre github.com/rodovint/MoneyPrinterTurbo y entra a la carpeta (por ejemplo lotes/img/).
2. **Add file → Upload files**. Para crear una carpeta nueva, usa **Create new file** y escribe `micarpeta/leeme.txt`.
3. Arrastra los archivos y pulsa **Commit changes**.
4. Nombres sin espacios ni tildes: `enner-cabezazo.png`, no `Enner Cabezazo (1).PNG`.

## 6. Generar el reel

1. Abre **lotes/actual.json** → lápiz ✏️ → selecciona todo → borra → pega el JSON nuevo → **Commit changes**.
2. Arranca solo **Generar reels**, que tarda 15–40 minutos (más si hay voz clonada).
3. En **Releases** aparece `reels-…` con `reel-01.mp4`, `contacto-01.jpg` (hoja de cuadros) y `portada-01.jpg`.
4. Si sale en rojo, abre la Action y busca la línea con "Error". Casi siempre es una coma de más en el JSON o un archivo con otro nombre.

## 7. Revisar antes de publicar

- La hoja de contacto: escudos correctos y de los dos equipos, ninguna cara tapada por textos, nada de texto cortado.
- El audio: ninguna palabra comida al final y ningún silencio largo.
- La duración: noticia 25–35 s; historia 40–45 s.
- Si algo está mal, corrige el JSON y vuelve al paso 6. Si es una corrección para siempre, pide que se anote en **scripts/guineo/RECURSOS.md**.

## 8. Publicar

- YouTube (Shorts; las efemérides van a la lista **Guineo Rebobina** y los cortos a **Guineo Animación**), TikTok y Facebook, compartido a Instagram. Usa los textos SEO que te dio la IA.
- Nada sale sin que tú lo apruebes.
