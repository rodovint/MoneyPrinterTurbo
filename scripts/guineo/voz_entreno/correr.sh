#!/bin/bash
# Entrenamiento de la voz clonada de Mui (17/12). Lo corre .github/workflows/entrenar-voz.yml.
set -euo pipefail
INICIO=$(date +%s)
D=scripts/guineo/voz_entreno
MODO=$(grep -oP '^modo=\K\w+' $D/orden.txt); SEGUIR=$(grep -oP '^seguir=\K\w+' $D/orden.txt)
if [ "$MODO" = referencia ]; then LIMITE=340; MAXA=""; PASOS=0; NFR=0
elif [ "$MODO" = completo ]; then LIMITE=340; MAXA=""; PASOS=$(grep -oP '^pasos=\K\d+' $D/orden.txt || echo 0); NFR=0; else LIMITE=55; MAXA=4; PASOS=30; NFR=2; fi
# ajustes del LoRA (orden.txt): r=, lr=, capas=atencion|todas, guardar=200,400
export VOZ_R=$(grep -oP '^r=\K\d+' $D/orden.txt || echo 16) VOZ_LR=$(grep -oP '^lr=\K[0-9.e-]+' $D/orden.txt || echo 1e-4)
export VOZ_GUARDAR=$(grep -oP '^guardar=\K[0-9,]+' $D/orden.txt || echo "")
grep -q '^capas=atencion' $D/orden.txt && export VOZ_OBJETIVOS=q_proj,k_proj,v_proj,o_proj || true
OUT=voz-out; mkdir -p $OUT/muestras
DATOS=.voz-datos-$MODO; [ "$MODO" = referencia ] && DATOS=.voz-datos-completo
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper num2words
PY=/tmp/cb/bin/python
$PY $D/preparar.py $DATOS $MAXA 2>&1 | grep -v Sampling
cp $DATOS/informe-datos.txt $OUT/
# plan B (18/12): sin entrenar, probar los mejores trozos de su voz como referencia del clon
if [ "$MODO" = referencia ]; then
  NREF=$(grep -oP '^candidatas=\K\d+' $D/orden.txt || echo 6)
  $PY $D/referencias.py $DATOS $OUT/referencias $NREF 2>&1 | grep -v Sampling
  echo "listo en $(( ($(date +%s) - INICIO) / 60 )) min"; exit 0
fi
# clave para guardar el LoRA cifrado (el repo es público: la voz entrenada nunca queda a la vista)
CLAVE=""; [ -n "${HF_TOKEN:-}" ] && CLAVE=$(printf '%s' "${HF_TOKEN}voz-mui" | sha256sum | cut -c1-64)
export CLAVE
PREVIO=""
if [ "$SEGUIR" = si ] && [ -n "$CLAVE" ] && git fetch -q --depth 1 origin voz-entreno-out; then
  git show FETCH_HEAD:mui-lora.enc > /tmp/previo.enc && \
  openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:CLAVE -in /tmp/previo.enc -out /tmp/previo.pt && PREVIO=/tmp/previo.pt
fi
FIN=$((INICIO + (LIMITE - 70) * 60))  # deja ~1 h para las muestras de 3 versiones
$PY $D/entrenar.py $DATOS /tmp/mui-lora.pt $FIN $PASOS $PREVIO 2>&1 | tee $OUT/entreno-log.txt
if [ -n "$CLAVE" ] && [ "$MODO" = completo ]; then
  openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:CLAVE -in /tmp/mui-lora.pt -out $OUT/mui-lora.enc
elif [ -z "$CLAVE" ]; then
  echo "::warning::Sin HF_TOKEN no se puede guardar el LoRA cifrado"
fi
EXTRA=$(for p in ${VOZ_GUARDAR//,/ }; do echo /tmp/mui-lora-p$p.pt; done)
$PY $D/muestras.py $DATOS $OUT/muestras $NFR /tmp/mui-lora.pt $EXTRA 2>&1 | grep -v Sampling
echo "listo en $(( ($(date +%s) - INICIO) / 60 )) min"
