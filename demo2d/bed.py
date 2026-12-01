#!/usr/bin/env python3
"""demo2d: soft ambient bed + final mix."""
import json, subprocess, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000


def note(f, n, sr=SR):
    t = np.arange(n) / sr
    return (np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * 2 * f * t)
            + 0.12 * np.sin(2 * np.pi * 3 * f * t))


def main():
    tl = json.loads((HERE / "timeline.json").read_text())
    total = float(tl["total"]) + 0.6
    n = int(total * SR)
    x = np.zeros(n)

    # slow chord bed: A2 root drifting through a few voicings
    roots = [55.0, 65.41, 55.0, 49.0, 65.41, 55.0]
    seg = n // len(roots)
    for i, r in enumerate(roots):
        a, b = i * seg, min(n, (i + 1) * seg + seg // 4)
        m = b - a
        v = note(r, m) * 0.55 + note(r * 1.5, m) * 0.22 + note(r * 2.0, m) * 0.14
        # slow breathing amplitude
        t = np.arange(m) / SR
        v *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.045 * t + i)
        w = np.ones(m)
        ramp = int(1.8 * SR)
        w[:ramp] = np.linspace(0, 1, ramp)
        w[-ramp:] = np.linspace(1, 0, ramp)
        x[a:a + m] += v * w

    # airy top: filtered noise
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 1, n)
    # one-pole low pass, twice
    for _ in range(2):
        noise = np.convolve(noise, np.ones(220) / 220, mode="same")
    x += noise * 0.9

    # gentle ticks on scene changes
    for s in tl["scenes"][1:]:
        i = int(float(s["start"]) * SR)
        if i + SR > n:
            continue
        tick = np.sin(2 * np.pi * 1200 * np.arange(int(0.06 * SR)) / SR) * \
            np.exp(-np.arange(int(0.06 * SR)) / (0.012 * SR))
        x[i:i + len(tick)] += tick * 0.10

    x /= max(1e-9, np.abs(x).max())
    x *= 0.115
    fade = int(1.2 * SR)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))

    with wave.open(str(HERE / "vo" / "bed.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

    subprocess.run(["ffmpeg", "-v", "error", "-y",
                    "-i", str(HERE / "vo" / "all.wav"),
                    "-i", str(HERE / "vo" / "bed.wav"),
                    "-filter_complex",
                    "[0:a]highpass=f=75,acompressor=threshold=-18dB:ratio=3:attack=8:release=180[v];"
                    "[1:a]volume=0.55[b];[v][b]amix=inputs=2:duration=first:normalize=0,"
                    "alimiter=limit=0.95,aresample=48000[out]",
                    "-map", "[out]", "-ac", "1", str(HERE / "vo" / "mix.wav")],
                   check=True)
    print("OK bed+mix")


if __name__ == "__main__":
    main()
