#!/bin/bash
# 15/12: transcribir el audio de Mui del reel Pipa en Clank!
set -e
mkdir -p cinecode/out/mui
uv run python - <<'PY'
import json
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8")
segs,_=m.transcribe("lotes/audio/pipa-clank.m4a",language="es",word_timestamps=True)
segs=list(segs)
json.dump([{"w":w.word,"s":round(w.start,2),"e":round(w.end,2)} for s in segs for w in s.words],open("cinecode/out/mui/palabras.json","w"),ensure_ascii=False)
print("\n".join(f'{s.start:6.2f}-{s.end:6.2f} {s.text}' for s in segs))
PY
