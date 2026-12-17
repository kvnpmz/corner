"""Small original soundtrack for Hearthlight: soft fingerpicked folk arpeggio,
low room/hum pad, muffled winter wind and hearth crackle. Pure numpy, no samples."""
from pathlib import Path
import wave

import numpy as np

SR = 48000
DUR = 5.5
N = int(SR * DUR)
rng = np.random.default_rng(4411)


def ks_pluck(freq, dur, bright=0.5, decay=0.9985):
    """Karplus-Strong plucked string."""
    n = int(SR * dur)
    period = int(round(SR / freq))
    buf = rng.uniform(-1, 1, period)
    # soften the excitation: simple moving average repeated
    for _ in range(2):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n)
    idx = 0
    prev = 0.0
    for i in range(n):
        cur = buf[idx]
        out[i] = cur
        buf[idx] = decay * (bright * cur + (1 - bright) * prev)
        prev = cur
        idx = (idx + 1) % period
    t = np.arange(n) / SR
    out *= np.minimum(1.0, t / 0.004)
    out *= np.minimum(1.0, (dur - t) / 0.06).clip(0, 1)
    return out * np.exp(-t * 2.9)


def add(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(SR * t0)
    n = min(len(sig), buf.shape[1] - i)
    if n <= 0:
        return
    l = gain * np.cos((pan + 1) * np.pi / 4)
    r = gain * np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + n] += sig[:n] * l
    buf[1, i:i + n] += sig[:n] * r


def build():
    mix = np.zeros((2, N))

    # --- warm drone pad: D / A open fifth, very soft, breathing -----------
    t = np.arange(N) / SR
    pad = np.zeros(N)
    for f, g in [(73.42, 0.5), (110.0, 0.36), (146.83, 0.30), (185.0, 0.14)]:
        for det in (-0.25, 0.22):
            pad += g * np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6.28)) / 2
    pad *= 0.035 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.19 * t)) * np.minimum(1, t / 1.2) * np.minimum(1, (DUR - t) / 0.9)
    mix[0] += pad * 0.9
    mix[1] += np.roll(pad, 13) * 0.9

    # --- fingerpicked arpeggio in D major ----------------------------------
    # (time, midi)
    notes = [
        (0.10, 50), (0.42, 57), (0.72, 62), (1.02, 66), (1.30, 69),
        (1.62, 59), (1.92, 62), (2.22, 67), (2.52, 71),
        (2.84, 57), (3.14, 62), (3.44, 66), (3.74, 69), (4.02, 74),
        (4.34, 55), (4.64, 62), (4.94, 66), (5.18, 69),
    ]
    for k, (tt, midi) in enumerate(notes):
        f = 440.0 * 2 ** ((midi - 69) / 12)
        sig = ks_pluck(f, 1.8, bright=0.46 + 0.05 * (k % 2), decay=0.9972)
        accent = 1.0 if k % 4 == 0 else 0.78
        add(mix, sig, tt, 0.070 * accent, pan=0.25 * np.sin(k * 1.7))
        # soft octave-less bass on downbeats
        if k % 4 == 0:
            fb = 440.0 * 2 ** ((midi - 24 - 69) / 12)
            add(mix, ks_pluck(fb, 1.6, bright=0.35, decay=0.998), tt, 0.05, pan=0.0)

    # --- hearth crackle: sparse filtered clicks ----------------------------
    crack = np.zeros(N)
    tt = 0.08
    while tt < DUR - 0.2:
        tt += rng.exponential(0.085)
        ln = int(SR * rng.uniform(0.006, 0.028))
        i = int(tt * SR)
        if i + ln >= N:
            break
        click = rng.normal(0, 1, ln) * np.exp(-np.arange(ln) / (ln * 0.22))
        click = np.diff(np.concatenate([[0], click]))  # tilt up
        crack[i:i + ln] += click * rng.uniform(0.25, 1.0)
    # leaky lowpass the crackle bus a little
    b = 0.0
    for i in range(N):
        b = 0.72 * b + 0.28 * crack[i]
        crack[i] = b
    crack *= 0.05
    mix[0] += crack * 0.85
    mix[1] += np.roll(crack, 37) * 0.85

    # --- winter wind through the window: brown noise, slow gusts -----------
    noise = rng.normal(0, 1, (2, N))
    lp = np.zeros_like(noise)
    b0 = b1 = 0.0
    for i in range(N):
        b0 = 0.9975 * b0 + 0.0025 * noise[0, i] * 0.6 + 0.6 * noise[0, i] * 0.0022
        b1 = 0.9975 * b1 + 0.0025 * noise[1, i] * 0.6 + 0.6 * noise[1, i] * 0.0022
        lp[0, i] = b0
        lp[1, i] = b1
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t + 1.1) * np.sin(2 * np.pi * 0.11 * t + 0.3)
    gust *= np.minimum(1, t / 0.8) * np.minimum(1, (DUR - t) / 0.8)
    mix += lp * gust * 0.9

    # --- gentle small-room ambience -----------------------------------------
    ir_n = int(SR * 0.8)
    ir = rng.normal(0, 1, (2, ir_n)) * np.exp(-np.arange(ir_n) / (SR * 0.19))
    ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    wet = np.zeros_like(mix)
    nfft = 1 << int(np.ceil(np.log2(N + ir_n)))
    for ch in range(2):
        wet[ch] = np.fft.irfft(np.fft.rfft(mix[ch], nfft) * np.fft.rfft(ir[ch], nfft), nfft)[:N]
    mix = mix * 0.82 + wet * 0.22

    # master fades, soft clip, normalise
    mix *= np.minimum(1, t / 0.25) * np.minimum(1, (DUR - t) / 0.8)
    mix = np.tanh(mix * 1.4) / 1.4
    mix *= 0.62 / np.abs(mix).max()
    return mix


def main():
    mix = build()
    pcm = np.int16(np.clip(mix.T, -1, 1) * 32767)
    out = Path(__file__).resolve().parents[1] / "study" / "audio.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(out, round(len(pcm) / SR, 2))


if __name__ == "__main__":
    main()
