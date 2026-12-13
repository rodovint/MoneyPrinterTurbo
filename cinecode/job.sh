#!/bin/bash
# 13/12: transcripción con tiempos por palabra del audio "informe-especial" (informe SAD, 8:12)
set -e
mkdir -p cinecode/out/informe-sad
uv run python - <<'PY'
import json
from faster_whisper import WhisperModel
m = WhisperModel("small", compute_type="int8")
segs, _ = m.transcribe("lotes/audio/informe-especial.m4a", language="es", word_timestamps=True, vad_filter=False)
segs = list(segs)
out = {"segs": [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text} for s in segs],
       "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]}
json.dump(out, open("cinecode/out/informe-sad/whisper.json", "w"), ensure_ascii=False, indent=1)
open("cinecode/out/informe-sad/texto.txt", "w").write("\n".join(f'{x["s"]:7.2f} {x["t"]}' for x in out["segs"]))
PY
