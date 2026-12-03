import json, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, "shorts/scripts")
import vo
from kokoro_onnx import Kokoro
k = Kokoro("/workspace/voices/kokoro-v1.0.int8.onnx", "/workspace/voices/voices-v1.0.bin")
tmpdir = Path("tmp/t96/fitw"); tmpdir.mkdir(parents=True, exist_ok=True)
rows = json.loads(Path(sys.argv[1]).read_text())
for cid, spec in rows.items():
    text, slot = spec["text"], float(spec["slot"])
    if not text:
        print("%s slot=%.2f MUTE" % (cid, slot)); continue
    speed = float(spec.get("speed") or 1.0)
    path = []
    for _ in range(4):
        samples, sr = k.create(text, "am_michael", speed=speed, lang="en-us")
        raw = tmpdir / "raw.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        x = vo.convert(raw, tmpdir / "c.wav")
        peak = float(np.abs(x).max()) or 1.0
        e = vo.silence_run(x, peak * 10 ** (-50 / 20.0))
        seg = x[max(0, e[0] - int(vo.HEAD * 48000)):min(len(x), e[1] + int(vo.TAIL * 48000))]
        dur = len(seg) / 48000.0
        path.append((round(speed, 3), round(dur, 3)))
        if dur > slot:
            if speed >= vo.FASTEST: break
            speed = min(vo.FASTEST, speed * dur / (slot * 0.97))
        elif slot - dur > vo.SHORTEST_GAP and speed > vo.SLOWEST:
            speed = max(vo.SLOWEST, speed * dur / (slot * 0.99))
        else:
            break
    print("%s slot=%.2f speech=%.3f gap=%.3f words=%d w/s=%.2f path=%s :: %s"
          % (cid, slot, dur, slot - dur, len(text.split()),
             len(text.split()) / dur, path, text))
