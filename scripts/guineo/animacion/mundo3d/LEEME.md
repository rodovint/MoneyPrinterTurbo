# Mundo 3D · un solo motor para animaciones complejas (Mui, 23/12/2026)
Junta 3 técnicas: **diorama** (`barrio.js`), **personajes con huesos que hablan** (`persona.js`) y **estadio que se construye solo** (`estadio.js`). Código propio con three.js (MIT); inspirado en los métodos de diorama, Rigby2D y threejs-architecture-effects, sin usar su código.

## Usar
```
cd scripts/guineo/animacion/mundo3d && npm ci --ignore-scripts && pip install playwright numpy scipy
python3 grabar.py barrio-estadio --cuadros 1,5,9     # revisar SIEMPRE antes de grabar
python3 grabar.py barrio-estadio --voz voz.wav       # salida/barrio-estadio.mp4, 1080x1920, -14 LUFS
```
Medido: 21 s de video = 3 min 30 s en 2 núcleos sin GPU. `--tramo i/n` reparte en varias máquinas.

## Hacer una historia nueva
Copiar `historias/barrio-estadio.js` con otro nombre y cambiar: tiempos `t`, `tomas` (cámara), poses por tramo, textos y `sonidos`.
- **Personaje:** `persona({camiseta,banda,num,short,media,piel,pelo,peinado:'corto|rulos|cola|cresta',gorra})`. Genérico, nunca la cara de una persona real.
- **Poses:** quieto, correr, patear, festejar, hablar, senalar, reir, aplaudir, asombro. Se unen con `mezcla(a,b,k)`. Cara: `boca, risa, ceja (-1 enojo, 1 sorpresa), parp, gui, mx, my`.
- **Estadio:** `estadio(s,{t0,c1,c2,publico})`, tarda 4,6 s en armarse; `luz` y `euforia` van de 0 a 1.
- **Voz:** una sola pista con cada frase ya puesta en su segundo. La boca sigue el volumen de esa pista: una sola persona habla a la vez. Sin voz, la boca sigue las sílabas y suenan balbuceos (solo para muestras).
- **Sonidos:** toque, paso, golpe, trueno, bloque, tic, pop, barrido, subida, campana, risa, hinchada:segundos.

## Futbolistas estilo anime (Mui, 23/12) — el personaje por defecto
Referencia que mandó Mui: `lotes/img/referencias/futbolista-anime-mui.jpg` (pelo en puntas, cejas marcadas, ojos de dibujo, contorno negro, sombras planas, piernas largas). El niño redondo de `persona.js` queda solo para barrio e infancia.
- Antes de grabar: `python3 -I esculpir.py && python3 -I esculpir.py leve` (segundos; crea `modelos/`, que no va al repo). Necesita `scikit-image`.
- `heroe({c1,c2,num,short,raya,media,bota,piel,pelo,mecha,iris,peinado:'puas|corto|cresta|lacio',franjas,leve,guantes,capitan,nombre})`, tras `await cargarHeroe()`. Usa las mismas poses; `plantado` es la de la referencia. `leve:true` para los de fondo.
- Cara, uniforme y número se dibujan en 2D y se pegan al cuerpo 3D: cambiar de club es cambiar colores. Sin marcas ni caras reales.
- `contorno(.003)` en primeros planos y `.0046` en tomas abiertas.

## Gol recreado (2D + 3D) para jugadas SIN clip
Modelo: `historias/gol-chilena.js` (14 s; 5 min de proceso en 2 núcleos). 2D: tribuna ilustrada, vallas, césped, líneas de cómic, estela y pizarra. 3D: jugadores, balón, arco y red.
- Se cambia: `balon(s)` (recorrido), posiciones de cada jugador, `tj` (cámara lenta), colores, números y pizarra.
- Siempre con el rótulo RECREACIÓN y en la descripción ("Recreación animada de la jugada"). Primero mirar la jugada real o una crónica con fuente: quién centra, con qué pie, a qué palo. Lo que no se sepa no se inventa.
- Si existe clip que se pueda usar, manda el clip.

## Cuidados aprendidos
- La cámara no puede quedar entre x=±9 y z=±11 mientras cae el estadio: una columna la tapa. Primero la toma cercana, luego un corte a vista alta.
- El arco cercano (`B.redes[1].n.parent.visible=false`) se esconde cuando la cámara mira desde atrás.
- Todo depende del segundo `q`, sin azar por cuadro; el azar sale de `rng(semilla)`.
- Título arriba (y 150–240), globo o SÍ/NO abajo (y 1545–1600); la cabeza empieza debajo del título.

## Acabado de cine (`cine.js`, 24/12/2026) — a prueba, falta el OK de Mui
Viene del partido 3D de El Profe: césped con briznas, sombra de contacto, brillo en las luces, fondo desenfocado, color y viñeta. Apagado por defecto: las historias ya hechas salen igual.
- Probar o comparar: `python3 grabar.py <historia> --cuadros 1,5 --cine 1` (y `--cine 0`). Para grabar así: `--cine 1`, o en la historia `escena({cine:{}})`. Ajustes sueltos: `cine:{lente:0}` quita el desenfoque, `brillo`, `contraste`, `vineta`.
- Césped: `E.pasto(malla.material)`; no hace nada si el acabado está apagado.
- El foco sale del punto que mira la cámara; si lo importante está más lejos, poner `foco:metros` en la toma.
- Con niebla clara de día (toma del 1-1 en `gatos-racing`) lava los colores: ahí ajustar la niebla o dejarlo apagado.
- Costo: `gol-chilena` (14 s) tardó 8 min 16 s en 2 núcleos.
- No sirve para reels de noticias con foto o clip real: solo actúa sobre escenas 3D.

## Ambiente según el partido (`ambiente.js`, regla de Mui 24/12/2026)
Toda recreación lleva el ambiente de SU partido: la mayoría de la gente con los colores del local y un sector con los de la visita. Nunca una tribuna genérica.
- En `historias/gol-chilena.js` se cambia solo `PARTIDO={local,visita,hora:'noche|tarde|dia',gol:'local|visita',visitantes:.12}`. Para probar otro cruce sin tocar nada: `grabar.py gol-chilena --partido "orense|emelec|tarde|visita"`.
- De ahí salen gente, banderas, trapos, humo, luz, uniformes, papelitos y pizarra. Al gol salta solo la hinchada que lo hizo; la otra queda quieta.
- Los colores vienen de `PALETAS` en `generar.py`. Club que no está: agregarlo ahí (si falta, el motor avisa y para).
- En otra historia: `const A=await ambiente(E,{local,visita,hora,parteVisita})` y en cada cuadro `A.actuar(t,{local:0..1,visita:0..1})`. `lugarVisita` (grados) mueve el sector visitante; `trapos` cambia los textos.
- ANTES de recrear, comprobar con fuente: quién fue local, día u hora, si hubo hinchas visitantes (si no, `visitantes:0`), y el uniforme de ese año. El uniforme automático es liso con los 2 colores: el real se pone a mano en `uni`. Cancha neutral: `visitantes:.5`.
- El estadio es genérico; para uno real hacen falta fotos.

## Primer gol real: `historias/mena-2014.js` (24/12/2026)
Mena, Barcelona SC 1-1 Emelec, final de ida, 17/12/2014. Es la plantilla para goles reales (la chilena es inventada).
- La jugada se copió de la transmisión: se buscó el partido en YouTube con Chrome y se miró cuadro a cuadro solo para sacar posiciones, dorsales y uniformes. Hacerlo siempre: las crónicas no dicen por dónde entró el balón.
- `cancha.js` trae césped, vallas, arco con red y balón listos. Cada jugador lleva su recorrido en `pista([[segundo,x,z],...])` y el balón va con quien lo tiene.
- Dos estadios en una historia: 2 `ambiente()` y se prende uno u otro con `.grupo.visible` (Monumental mudo y Capwell festejando).
- No se vio en el video quién perdió el balón ante Lastra: ese jugador va sin número. Lo que no se sabe no se inventa.

## Fuegos artificiales y humo en el festejo (`efectos.js`, Mui: "Sí, pásalos", 31/12/2026)
Efectos 3D de 00GameDevs VFX (MIT, carpeta `vfx/`, sin descargas ni texturas). Salen con los colores del club que festeja, detrás del arco.
- Uso: `import{festejo}from'../efectos.js'`; después de `ambiente()`: `const fx=festejo(E,{desde:6.3,hasta:9.9,c1:club.c1,c2:club.c2})`; al inicio de `dibujar(t)`: `fx(t)`. Ya va en `historias/gol-chilena.js`.
- Ajustes: `x, z, y` (lugar; por defecto detrás del arco en z=-11), `escala` (.38), `cohetes` (18), `brillo` (.55), `humo:false`, `humoX` (4.6), `humoColor`.
- Las capas de halo y nubes del efecto vienen apagadas porque, con el acabado de cine, lavaban la tribuna de blanco.
- Goles REALES: solo si ese partido tuvo fuegos o bengalas, con fuente. Lo que no pasó no se pone.
- Comparar: abrir con `?efectos=0`. Costo: ~13 % más de tiempo de grabado.
