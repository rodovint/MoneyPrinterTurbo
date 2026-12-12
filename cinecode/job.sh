#!/bin/bash
# 12/12: transcripción con tiempos por palabra de los audios 95-99 de Mui (reels legionarios, river-central, bolivar, el-oro-u13, alianza-lima)
set -e
mkdir -p cinecode/out/audios95
uv run python - <<'PY'
import json
from faster_whisper import WhisperModel
m = WhisperModel("small", compute_type="int8")
out = {}
for n in ["95", "96", "97", "98", "99"]:
    segs, _ = m.transcribe(f"lotes/audio/{n}.m4a", language="es", word_timestamps=True, vad_filter=False)
    out[n] = [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
    print(n, " ".join(x["w"] for x in out[n]), flush=True)
json.dump(out, open("cinecode/out/audios95/whisper.json", "w"), ensure_ascii=False, indent=1)
PY
