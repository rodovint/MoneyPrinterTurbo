#!/usr/bin/env bash
# Job 52 (2026-12-05): revisar la voz clonada de mano-suarez (whisper con tiempos y probabilidad por palabra)
set -u
mkdir -p cinecode/out/suarez
pip install -q faster-whisper numpy >/dev/null 2>&1
ffmpeg -loglevel error -y -i lotes/audio/mano-suarez-clon.wav -ac 1 -ar 16000 -f f32le /tmp/v.raw
python3 - <<'PY'
import json, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", compute_type="int8")
segs, _ = m.transcribe(np.fromfile("/tmp/v.raw", dtype=np.float32), language="es", word_timestamps=True, vad_filter=False)
out = []
for s in segs:
    ws = [[round(w.start, 2), round(w.end, 2), w.word, round(w.probability, 2)] for w in s.words]
    out.append({"a": round(s.start, 2), "b": round(s.end, 2), "t": s.text.strip(), "w": ws})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
    for w in ws:
        if w[3] < 0.5: print("   dudosa:", w)
json.dump(out, open("cinecode/out/suarez/whisper.json", "w"), ensure_ascii=False, indent=1)
PY
