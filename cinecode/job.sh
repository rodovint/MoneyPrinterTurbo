#!/bin/bash
# 18/12: Guineo Animación con pulido de Remotion + efectos Lottie propios (rama guineo-animacion-remotion-lottie).
# Rehace "Final 1930" (Cine 3D) con scripts/guineo/animacion/cine3d.py: fondo 3D sin textos, colorimetría de cine,
# luces en los cortes, polvo/chispas/anillos/confeti pegados a la pelota y al trofeo, textos encima y voz a -14 LUFS.
# Deja todo en cinecode-out/animacion-fx. HASTA=segundos hace solo el comienzo (prueba rápida); 0 = corto entero.
set -e
HASTA=0
O=cinecode/out/animacion-fx; mkdir -p $O
# conserva todo lo que otros chats dejaron en cinecode-out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out && rm -rf cinecode/out/animacion-fx/* || true
guardar() {
  rm -rf scripts/guineo/remotion/node_modules scripts/guineo/remotion/bundle
  cp /tmp/cine3d/props.json $O/ 2>/dev/null || true
  if [ -f $O/final-1930-pulido.mp4 ]; then
    ffmpeg -v error -y -i $O/final-1930-pulido.mp4 -vf "fps=1/3.5,scale=270:480,tile=7x2" -frames:v 1 $O/hoja.jpg || true
  fi
  ls -la $O
}
trap guardar EXIT
python3 -m venv /tmp/pw && /tmp/pw/bin/pip install -q playwright
( cd scripts/guineo/remotion && npm ci --no-audit --no-fund && npx remotion browser ensure )
export REMOTION_GL=swangle
/tmp/pw/bin/python -I -u scripts/guineo/animacion/cine3d.py final-1930 \
  --audio $PWD/lotes/audio/final-1930-mezcla.m4a --salida $PWD/$O/final-1930-pulido.mp4 \
  --trabajadores 3 --hasta $HASTA --trabajo /tmp/cine3d
