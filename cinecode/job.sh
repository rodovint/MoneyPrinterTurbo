#!/bin/bash
# 28/12 noche: solo baja de Commons el escudo del CE Europa (reel Europa y Real Madrid).
set -e
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf cinecode/out/cinecode
mkdir -p cinecode/out/voces-europa-madrid
uv run python - <<'PY'
import sys,shutil
sys.path.insert(0,'scripts/guineo')
import generar
generar.ESCUDO_COMMONS['ce-europa']=['Club Esportiu Europa.svg']
assert generar.escudo_de_commons('ce-europa','/tmp/esc/ce-europa.png')
shutil.copy('/tmp/esc/ce-europa.png','cinecode/out/voces-europa-madrid/ce-europa.png')
PY
