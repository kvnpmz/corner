"""Original five-second cue, room tone and Foley. No samples."""

import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def track(out):
    rng = np.random.default_rng(364)
    n = 5 * SR
    t = np.arange(n) / SR
    stereo = np.zeros((n, 2))

    def band(x, lo, hi):
        return sosfilt(butter(2, [lo, hi], fs=SR, btype="band", output="sos"), x)

    def air(lo, hi):
        a = band(rng.normal(size=n), lo, hi)
        return a / np.std(a)

    def emit(a, pan=0):
        stereo[:, 0] += a * np.sqrt(1 - pan)
        stereo[:, 1] += a * np.sqrt(1 + pan)

    def osc(freq, x):
        return np.sin(2 * np.pi * freq * x)

    def keys(note, start, velocity, length=1.7):
        f = 440 * 2 ** ((note - 69) / 12)
        x = np.maximum(t - start, 0.0)
        env = (1 - np.exp(-x * 128)) * np.exp(-x * 1.55) * np.exp(-np.maximum(0, x - length) * 12)
        phase = x + 0.00021 * osc(0.68, t) + 0.00002 * osc(4.3, t)
        a = 0.65 * osc(f, phase) + 0.35 * osc(f * 1.0021, phase)
        for j, s in enumerate([0.32, 0.19, 0.055, 0.05, 0.039], 2):
            a += s * osc(f * j * (1 + j * j * 0.000071), phase) * np.exp(-x * j * 0.65)
        a += 0.029 * air(450, 1975) * np.exp(-x * 60)
        emit(a * env * velocity, (note - 60) * 0.013)

    # Muted keys and a small pickup to the last chord.
    for start, chord, duration in [
        (-0.24, [40, 55, 59, 62, 66], 1.29),
        (1.16, [33, 55, 59, 61, 66], 1.48),
        (2.77, [38, 54, 57, 61, 64], 2.25),
    ]:
        for j, k in enumerate(chord):
            keys(k, start + 0.028 * j, [0.71, 0.39, 0.32, 0.3, 0.47][j], duration)
    for at, note, l in [
        (0.52, 71, 0.52),
        (0.92, 69, 0.39),
        (1.93, 64, 0.51),
        (2.34, 61, 0.4),
        (3.02, 66, 1.12),
        (4.14, 69, 0.89),
    ]:
        keys(note, at, 0.47, l)
    stereo[:] = band(stereo.T, 58, 2650).T
    # Cabin air and soft distant crackle
    for ch in [0, 1]:
        stereo[:, ch] += 0.037 * air(90, 440) + 0.012 * air(800, 6800)
    for start in rng.uniform(0.0, 5.0, 80):
        x = np.maximum(0, t - start)
        emit(
            rng.normal(size=n) * (x > 0) * np.exp(-x * rng.uniform(150, 900)) * rng.uniform(0.012, 0.064),
            rng.uniform(-0.7, 0.4),
        )
    # Sleeve brushing, short breath and ceramic landing on the table.
    for at, d, v, lo, hi in [
        (0.75, 0.29, 0.041, 330, 1700),
        (1.91, 0.15, 0.056, 1200, 3300),
        (2.15, 0.082, 0.043, 650, 980),
        (2.82, 0.21, 0.049, 300, 1980),
        (3.56, 0.12, 0.045, 440, 1660),
    ]:
        emit(air(lo, hi) * v * np.exp(-(((t - at) / d) ** 2)), -0.16)
    for at, v in [(0.36, 0.105), (3.754, 0.74), (3.79, 0.135)]:
        x = np.maximum(0, t - at)
        a = 0.42 * air(140, 2560) * np.exp(-x * 210) * (x > 0)
        for f, amp, s in [
            (173, 1.0, 26),
            (320, 0.46, 47),
            (875, 0.26, 35),
            (1602, 0.35, 21),
            (2496, 0.28, 28),
            (4175, 0.07, 22),
        ]:
            a += amp * osc(f, x) * np.exp(-x * s)
        emit(a * v, 0.09)
    dry = stereo.copy()
    for i in range(2):
        r = rng.normal(size=SR) * np.exp(-t[:SR] * 7.3)
        r[:740] = 0
        r *= 0.23 / np.linalg.norm(r)
        stereo[:, i] += fftconvolve(dry.mean(1), r)[:n]
    stereo *= np.clip(np.minimum(t / 0.05, (5 - t) / 0.28), 0, 1)[:, None]
    stereo = 0.82 * np.tanh(stereo * 0.301)
    with wave.open(str(out), "wb") as f:
        f.setparams((2, 2, SR, 0, "NONE", ""))
        f.writeframes(np.int16(stereo * 32767).tobytes())


if __name__ == "__main__":
    track("proofs/radio.wav")
