import sys
import wave
from pathlib import Path

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
from radio import track

out = Path(__file__).resolve().parent
p5 = out / "radio5.wav"
track(p5)
with wave.open(str(p5), "rb") as w:
    params = w.getparams()
    data = w.readframes(w.getnframes())
with wave.open(str(out / "radio60.wav"), "wb") as w:
    w.setparams(params)
    w.writeframes(data * 12)
print("audio written", p5.stat().st_size, (out / "radio60.wav").stat().st_size)
