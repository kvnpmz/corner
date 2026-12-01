#!/usr/bin/env python3
"""gps3d: synth bed + ticks on cuts, mix with VO."""
import json, subprocess, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000
tl = json.loads((HERE / "timeline.json").read_text())
total = float(tl["total"]) + 0.5
n = int(total * SR)


def tone(f, m):
    t = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * 2 * f * t)
            + 0.10 * np.sin(2 * np.pi * 3 * f * t))


x = np.zeros(n)
roots = [55.0, 61.74, 55.0, 49.0, 61.74, 55.0, 49.0]
seg = n // len(roots)
for i, r in enumerate(roots):
    a, b = i * seg, min(n, (i + 1) * seg + seg // 3)
    m = b - a
    v = tone(r, m) * 0.55 + tone(r * 1.5, m) * 0.20 + tone(r * 2.0, m) * 0.12
    t = np.arange(m) / SR
    v *= 0.65 + 0.35 * np.sin(2 * np.pi * 0.04 * t + i * 1.3)
    w = np.ones(m)
    ramp = int(1.6 * SR)
    w[:ramp] = np.linspace(0, 1, ramp)
    w[-ramp:] = np.linspace(1, 0, ramp)
    x[a:a + m] += v * w

rng = np.random.default_rng(11)
noise = rng.normal(0, 1, n)
for _ in range(2):
    noise = np.convolve(noise, np.ones(200) / 200, mode="same")
x += noise * 0.55

# soft tick on every cut
for s in tl["shots"][1:]:
    i = int(float(s["start"]) * SR)
    if i + SR > n:
        continue
    m = int(0.09 * SR)
    tick = np.sin(2 * np.pi * 900 * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.016 * SR))
    x[i:i + m] += tick * 0.07

x /= max(1e-9, np.abs(x).max())
x *= 0.11
fade = int(1.0 * SR)
x[:fade] *= np.linspace(0, 1, fade)
x[-int(2.0 * SR):] *= np.linspace(1, 0, int(2.0 * SR))

with wave.open(str(HERE / "vo" / "bed.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

subprocess.run(["ffmpeg", "-v", "error", "-y",
                "-i", str(HERE / "vo" / "all.wav"),
                "-i", str(HERE / "vo" / "bed.wav"),
                "-filter_complex",
                "[0:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=8:release=180,volume=1.25[v];"
                "[1:a]volume=0.55[b];[v][b]amix=inputs=2:duration=first:normalize=0,"
                "alimiter=limit=0.95,aresample=48000[out]",
                "-map", "[out]", "-ac", "1", str(HERE / "vo" / "mix.wav")], check=True)
print("OK mix")
