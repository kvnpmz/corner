import sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, "shorts/scripts")
import vo
from kokoro_onnx import Kokoro
k = Kokoro("/workspace/voices/kokoro-v1.0.int8.onnx", "/workspace/voices/voices-v1.0.bin")
d = Path("tmp/t96/fitw"); d.mkdir(parents=True, exist_ok=True)
for t in ["so", "so,", "now", "mm", "huh", "and", "in", "right", "right.", "then", "go"]:
    out = []
    for s in (1.0, 1.3):
        samples, sr = k.create(t, "am_michael", speed=s, lang="en-us")
        raw = d / "raw.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        x = vo.convert(raw, d / "c.wav")
        peak = float(np.abs(x).max()) or 1.0
        e = vo.silence_run(x, peak * 10 ** (-50 / 20.0))
        seg = x[max(0, e[0] - int(vo.HEAD*48000)):min(len(x), e[1] + int(vo.TAIL*48000))]
        out.append("%.3f" % (len(seg)/48000.0))
    print("%-8r %s" % (t, out))
