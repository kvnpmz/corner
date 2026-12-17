"""Original miniature for nylon strings, church bell, waves and a cat."""

import numpy as np
from scipy import signal
from scipy.io import wavfile

sr = 48000
rng = np.random.default_rng(207)


def axis(seconds):
    return np.arange(round(seconds * sr)) / sr


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def band(t, f, g):
    z = signal.sosfilt(
        signal.butter(3, [f, g], fs=sr, btype="band", output="sos"), rng.normal(size=t.size)
    )
    return z / z.std()


def s(x):
    return np.sin(2 * np.pi * x)


def add(track, f, at, vol, pan=0):
    i = round(at * sr)
    y = f[max(0, -i) : max(0, len(track) - i)]
    track[max(0, i) : max(0, i) + len(y)] += y[:, None] * np.sqrt([1 - pan, 1 + pan]) * vol


def guitar(note):
    t = axis(4)
    freq = 440 * 2 ** ((note - 69) / 12) * rng.uniform(0.9991, 1.0009)
    # Pick impulse at roughly a fifth of the string, followed by bridge dispersion.
    y = 0 * t
    point = rng.uniform(0.17, 0.26)
    for k in range(1, 26):
        h = freq * k * np.sqrt(1 + 0.000015 * k * k)
        partial = abs(s(point * k * 0.5)) * abs(s(k * 0.435 * 0.5)) / k**1.34
        phase = h * (t + 0.00005 * (1 - np.exp(-54 * t)) + 0.000009 * s(t * 4.4) * smooth((t - 0.32) * 4))
        y += (
            partial
            * np.exp(-t * (1.38 + 0.15 * k + 0.007 * k * k))
            * (s(phase + 0.2) + 0.22 * s(phase * 1.0013 + 0.13))
        )
    y += 0.013 * band(t, 1050, 4190) * np.exp(-96 * t)
    y += 0.093 * band(t, 90, 330) * np.exp(-52 * t)
    return y * smooth(t / 0.003) * smooth((4 - t) / 0.29)


def chime():
    t = axis(5)
    y = 0 * t
    for h, vol, rate in [
        (0.5, 0.47, 0.84),
        (1, 0.57, 1),
        (1.189, 0.33, 1.24),
        (1.514, 0.12, 1.41),
        (2, 0.37, 1.18),
        (2.68, 0.13, 2.76),
        (3.02, 0.17, 3.13),
        (4.1, 0.11, 3),
    ]:
        y += vol * np.exp(-t * rate) * (s(440 * h * t) + 0.42 * s(440.51 * h * t))
    return y * smooth(t / 0.008)


def call():
    t = axis(0.56)
    f = np.interp(
        t, [0, 0.047, 0.12, 0.18, 0.225, 0.31, 0.42, 0.54], [504, 665, 709, 728, 721, 673, 433, 309]
    )
    f = f * (1 + 0.017 * s(10 * t) + 0.007 * band(t, 12, 81))
    p = f.cumsum() / sr
    y = 0 * t
    for k in range(1, 13):
        q = k * f
        w = (
            0.36 / k
            + np.exp(-(((q - 808) / 353) ** 2))
            + 0.74 * np.exp(-(((q - 1780 + 720 * t) / 497) ** 2))
            + 0.42 * np.exp(-(((q - 3294 + 905 * t) / 580) ** 2))
        )
        y += w * (s(p * k + 0.036 * k) + 0.1 * s(p * k * 1.007)) / k**0.48
    return (y + 0.047 * band(t, 861, 3810)) * smooth(t / 0.063) * smooth((0.49 - t) / 0.295)


def main():
    t = axis(5)
    acoustic = np.zeros((len(t), 2))
    # A short falling phrase over D major, held in the air on the ninth.
    for at, note, vol in [
        (-0.39, 45, 0.132),
        (-0.18, 57, 0.103),
        (0.025, 66, 0.176),
        (0.065, 62, 0.081),
        (0.38, 57, 0.102),
        (0.69, 52, 0.092),
        (0.74, 64, 0.093),
        (1.37, 50, 0.16),
        (1.42, 62, 0.157),
        (1.66, 57, 0.097),
        (1.92, 66, 0.143),
        (2.126, 69, 0.135),
        (2.24, 71, 0.124),
        (2.51, 69, 0.203),
        (2.831, 62, 0.093),
        (3.067, 43, 0.164),
        (3.11, 59, 0.103),
        (3.134, 67, 0.181),
        (3.37, 62, 0.104),
        (3.65, 66, 0.195),
        (3.947, 45, 0.129),
        (4.03, 61, 0.137),
        (4.191, 64, 0.13),
        (4.47, 50, 0.154),
        (4.493, 57, 0.083),
        (4.525, 61.99, 0.148),
        (4.555, 66, 0.097),
    ]:
        add(acoustic, guitar(note), at, vol, -0.14 + 0.08 * s(at))
    add(acoustic, chime(), -0.093, 0.061, 0.48)
    add(acoustic, call(), 0.857, 0.054, 0.31)
    audio = acoustic.copy()
    for i in range(2):
        tr = axis(1.46)
        impulse = band(tr, 113, 4730) * np.exp(-tr * 4.1) * smooth((tr - 0.026) / 0.021)
        impulse *= 0.206 / np.linalg.norm(impulse)
        audio[:, i] += signal.fftconvolve(acoustic[:, i], impulse)[: len(t)]
        audio[:, i] += (band(t, 73, 480) * 0.005 + band(t, 451, 5800) * 0.0022) * (
            0.97 + 0.28 * s(0.372 * t) + 0.17 * s(0.62 * t)
        )
    for x in np.arange(0.12, 5, 0.376):
        a = axis(0.22)
        c = s((4411 + rng.normal() * 109) * a + 2 * s(18 * a)) * (np.clip(s(21 * a), 0, 1) ** 2)
        add(
            audio,
            c * smooth(a / 0.057) * smooth((0.217 - a) / 0.068),
            x,
            rng.uniform(0.001, 0.004),
            rng.uniform(-1, 1),
        )
    p = 25 * t + 0.43 * s(0.71 * t) + 0.6 * s(1.46 * t)
    add(
        audio,
        (0.33 * s(3 * p) + 0.44 * s(4 * p) + 0.6 * band(t, 89, 268))
        * (0.6 + 0.46 * s(p))
        * (1 + 0.19 * s(0.78 * t))
        * smooth((t - 1.79) / 0.74),
        0,
        0.023,
        0.31,
    )
    for at in [0.83, 1.45, 2.24, 2.85, 3.52, 4.02]:
        a = axis(0.43)
        add(audio, band(a, 331, 1574) * np.hanning(len(a)), at, 0.004, 0.17)
    audio *= np.minimum(smooth(t / 0.031), smooth((5 - t) / 0.22))[:, None]
    audio = np.tanh(1.41 * audio)
    audio *= 0.87 / np.max(abs(audio))
    wavfile.write("assets/vespro.wav", sr, np.int16(audio * 32767))


if __name__ == "__main__":
    main()
