"""Local Kokoro dialogue, speech curves and room foley, baked for playback."""

import subprocess
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

root = Path(__file__).resolve().parent
data = root / "data"
sr = 24000
frames = 375
timing = np.arange(frames) / 30
rng = np.random.default_rng(16)


def voices():
    from kokoro_onnx import Kokoro

    k = Kokoro("/workspace/voices/kokoro-v1.0.int8.onnx", "/workspace/voices/voices-v1.0.bin")
    voice = 0.68 * k.get_voice_style("bm_george") + 0.32 * k.get_voice_style("bm_daniel")
    lines = []
    for line in ["There you are.", "I saved you a seat.", "Coffee?"]:
        a, rate = k.create(line, voice, lang="en-gb", speed=0.97)
        assert rate == sr
        first, last = np.flatnonzero(abs(a) > 0.014)[[0, -1]]
        a = a[max(0, first - 1150) : last + 1700]
        lines.append(a)
        print(line, len(a) / sr)
    np.savez(root / "build/lines.npz", *lines)


def mix():
    a = np.zeros(frames * sr // 30)

    def place(t, x):
        j = round(t * sr)
        a[j : j + len(x)] += x

    for start, line in zip((3.42, 4.67, 10.73), np.load(root / "build/lines.npz").values()):
        place(start, line * 0.72 / np.max(abs(line)))

    # Follow the voiced syllables slightly ahead of their acoustic peaks.
    def envelope(low, high):
        q = signal.sosfilt(signal.butter(3, [low, high], btype="bandpass", fs=sr, output="sos"), a)
        power = np.sqrt(np.mean(q.reshape(frames, -1) ** 2, axis=1))
        return ndimage.gaussian_filter1d(power, 0.62)

    amp = envelope(100, 1150)
    teeth = envelope(3000, 8900)
    amp = np.clip((amp - 0.008) / 0.25, 0, 1) ** 0.82
    q = np.clip((teeth - 0.002) / 0.06, 0, 1)

    def vowel(t, w):
        return np.exp(-(((timing - t) / w) ** 2))

    rounding = vowel(3.89, 0.103) + vowel(5.35, 0.088) + vowel(10.87, 0.094)
    wide = vowel(3.58, 0.125) + vowel(5.03, 0.13) + vowel(5.75, 0.14) + vowel(11.13, 0.12)
    amp *= (1 - 0.7 * vowel(3.83, 0.105)) * (1 - 0.5 * vowel(5.37, 0.091)) * (1 - 0.3 * wide)
    d = np.column_stack([np.maximum(amp, 0.25 * q), rounding, wide + 0.21 * q])
    np.save(data / "speech.npy", d)

    # Damped room tail and a low bed of water against the ship.
    def noise(n, lo, hi):
        v = signal.sosfilt(
            signal.butter(2, [lo, hi], btype="bandpass", fs=sr, output="sos"), rng.normal(size=n)
        )
        return v / v.std()

    ir = noise(11520, 100, 4800) * np.exp(-np.arange(11520) / 1800)
    ir[:500] = 0
    a += 0.0048 * signal.fftconvolve(a, ir)[: len(a)]
    x = np.arange(len(a)) / sr
    a += 0.005 * noise(len(a), 48, 160) + 0.003 * noise(len(a), 220, 2150) * (
        0.8 + 0.34 * np.sin(x * 2.7)
    )

    def tap(t, hz, level, decay):
        x = np.arange(int(sr * 0.5)) / sr
        snd = (
            np.sin(2 * np.pi * hz * x)
            + 0.27 * np.sin(2 * np.pi * hz * 2.26 * x)
            + 0.33 * noise(len(x), 90, 1550)
        )
        place(t, level * np.exp(-x / decay) * snd * (1 - np.exp(-x * 730)))

    for i in range(6):
        t = 0.516 + 0.55 * i
        tap(t, 84 + i * 3, 0.088, 0.055)
        tap(t + 0.062, 159, 0.029, 0.03)
    tap(7.43, 104, 0.052, 0.09)
    tap(7.48, 290, 0.014, 0.078)
    tap(10.195, 1050, 0.03, 0.095)
    tap(10.208, 1330, 0.016, 0.083)
    for t, dur, lo, hi, level in [(6.33, 1.14, 600, 2700, 0.011), (9.31, 0.91, 380, 1410, 0.015)]:
        x = np.arange(round(sr * dur)) / sr
        place(t, noise(len(x), lo, hi) * level * np.sin(np.pi * x / dur) ** 1.4)
    samples = np.arange(len(a))
    a *= np.clip(np.minimum(samples, samples[::-1]) / 2900, 0, 1)
    wavfile.write(root / "build/Cabin.wav", sr, np.int16(np.clip(a, -1, 1) * 32760))
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(root / "build/Cabin.wav"),
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "160k",
            str(data / "Cabin.m4a"),
        ],
        check=True,
    )


if __name__ == "__main__":
    (root / "build").mkdir(exist_ok=True)
    if not (root / "build/lines.npz").exists():
        voices()
    mix()
