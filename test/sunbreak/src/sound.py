"""Harbour room tone. No dialogue, music or source recordings."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write


def atmosphere(path):
    sr = 48000
    rng = np.random.default_rng(1319)
    clock = np.arange(sr * 6) / sr
    out = np.zeros((clock.size, 2))
    tau = 2 * np.pi

    def band(lo, hi):
        filt = butter(2, [lo, hi], btype="bandpass", fs=sr, output="sos")
        y = sosfilt(filt, rng.standard_normal(len(clock)))
        return y / y.std()

    def arc(t, w):
        return np.exp(-((t / w) ** 2))

    def place(x, p):
        out[:] += x[:, None] * np.sqrt([1 - p, p])

    # Low throb of the ferry and two independent washes.
    q = clock + 0.00035 * np.sin(clock * 2.8)
    place(
        0.023 * np.sin(tau * q * 46.5)
        + 0.012 * np.sin(tau * q * 93.1)
        + 0.009 * np.sin(tau * q * 140.2),
        0.46,
    )
    place(0.018 * band(46, 179), 0.5)
    for i in range(2):
        u = clock + 0.24 * i
        spray = (
            0.51 + 0.39 * arc(u - 0.59, 0.68) + 0.65 * arc(u - 3.37, 0.79) + 0.3 * arc(u - 5.98, 0.42)
        )
        out[:, i] += spray * (
            0.022 * band(143, 567) + 0.011 * band(550, 2650) + 0.008 * band(2600, 6320)
        )
        for _ in range(260):
            a = rng.uniform(0, 6)
            start = int(a * sr)
            t = clock[start : start + 2950] - a
            pitch = rng.uniform(340, 1900)
            x = (
                0.021
                * np.sin(tau * pitch * t * (1 + 2.8 * t))
                * np.exp(-t * 111)
                * np.clip(t * 2400, 0, 1)
            )
            out[start : start + len(t), i] += x * spray[start : start + len(t)]
    # A distant mooring bell, then the faint return of its clapper.
    for moment, vol in [(1.31, 0.063), (1.68, 0.017), (4.92, 0.023)]:
        t = np.maximum(0, clock - moment)
        e = 1 - np.exp(-t * 620)
        for ratio, a, decay in [
            (1, 1, 1.39),
            (1.006, 0.56, 1.53),
            (2.011, 0.43, 1.81),
            (2.625, 0.35, 2.44),
            (3.94, 0.18, 3.26),
            (5.944, 0.11, 4),
        ]:
            wave = e * np.exp(-t * decay) * np.sin(tau * t * ratio * 369.8 + rng.uniform(0, 6))
            place(vol * a * wave, 0.66)
        for j in range(2):
            n = int(sr * (0.134 + j * 0.079))
            out[n:, j] += 0.15 * vol * e[:-n] * np.exp(-t[:-n] * 1.8) * np.sin(tau * 369.8 * t[:-n])
    # Soft timber sounds and a little fabric as he turns.
    for start, w, p in [
        (0.31, 0.105, 0.1),
        (1.995, 0.241, 0.34),
        (2.35, 0.097, 0.41),
        (4.07, 0.18, 0.52),
        (5.64, 0.16, 0.16),
    ]:
        t = clock - start
        place((0.011 * band(640, 1420) + 0.019 * band(148, 348)) * arc(t, w), p)
    out *= np.minimum(np.clip(clock / 0.12, 0, 1), np.clip((6 - clock) / 0.33, 0, 1))[:, None]
    out = np.tanh(out * 1.96)
    write(path, sr, np.int16(out * 32767))


def finish_movie(movie):
    root = Path(__file__).resolve().parents[1]
    wav = root / "Harbour.wav"
    atmosphere(wav)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(movie),
            "-i",
            str(wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(root / movie.name),
        ],
        check=True,
    )


if __name__ == "__main__":
    for name in ["Stella", "Stella_Close"]:
        finish_movie(Path(__file__).resolve().parents[1] / "proof" / (name + ".mp4"))
