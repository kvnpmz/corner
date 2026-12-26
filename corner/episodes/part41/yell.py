"""Gus loses his composure once in this film. Pocket's javert only ever speaks, so one of his own clean
readings becomes a frightened call: pitch-synchronous overlap-add on the original waveform puts each
period of his voice on a high, uneven contour, the throat tightens and some air comes in. The words,
the consonants and the voice stay his. numpy and scipy only.
"""
import numpy as np
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

SR = 48000
HOP = 240                                      # 5 ms


def f0_track(x, lo=62.0, hi=330.0, win=1920):
    """Fundamental in Hz every 5 ms, zero where the voice is unvoiced or silent, and the level beside it."""
    n = max(1, (len(x) - win - SR // 60) // HOP)
    size = 1 << int(np.ceil(np.log2(2 * win + SR // 60)))
    low = sosfiltfilt(butter(4, 1000, fs=SR, output="sos"), x)
    out, level = np.zeros(n), np.zeros(n)
    a, b = int(SR / hi), int(SR / lo)
    for i in range(n):
        s = low[i * HOP:i * HOP + win + b + 2]
        w = s[:win]
        level[i] = np.sqrt(np.mean(w * w))
        r = np.fft.irfft(np.fft.rfft(s, size) * np.conj(np.fft.rfft(w, size)), size)[:b + 2]
        e = np.concatenate(([0.0], np.cumsum(s * s)))
        lag = np.arange(a, min(b + 1, len(s) - win))
        norm = np.sqrt(np.maximum((e[lag + win] - e[lag]) * max(e[win], 1e-12), 1e-18))
        q = r[lag] / norm
        k = int(np.argmax(q))
        near = np.flatnonzero(q > 0.88 * q[k])
        k = int(near[0]) if len(near) else k          # the shortest strong period, against octave drops
        while k + 1 < len(q) and q[k + 1] > q[k]:
            k += 1
        if q[k] > 0.45:
            out[i] = SR / lag[k]
    out[level < 0.05 * level.max()] = 0
    # Fill holes shorter than 40 ms and smooth the creak out of the track, never out of the wave.
    idx = np.flatnonzero(out)
    if len(idx):
        for p, q in zip(idx, idx[1:]):
            if 1 < q - p <= 8:
                out[p:q + 1] = np.linspace(out[p], out[q], q - p + 1)
        full = out.copy()
        for i in np.flatnonzero(out):
            around = out[max(0, i - 5):i + 6]
            full[i] = np.median(around[around > 0])
        out = full
    return out, level


def level(x, win=0.03):
    k = int(win * SR)
    return np.sqrt(np.convolve(x * x, np.ones(k) / k, mode="same") + 1e-10)


def steady(f0, on):
    """His own period all through a word: octave slips and croak borrow the pitch around them."""
    v = (f0 > 0) & on
    if not v.any():
        return np.full(len(f0), 110.)
    mid = np.median(f0[v])
    i = np.flatnonzero(v & (f0 > mid / 1.45) & (f0 < mid * 1.45))
    k = np.hanning(9)
    return np.convolve(np.pad(np.interp(np.arange(len(f0)), i, f0[i]), 4, mode="edge"), k / k.sum(), mode="valid")


def frightened(x, contour, stretch, seed, tremor=.012, rate=6.3, drift=.022, jitter=.006):
    """x on another melody. contour(s) is Hz and stretch(s) a factor, s in seconds of x.

    The unevenness is what a real throat does: a slow random drift, a little jitter from period to
    period, a faint tremor and a scoop up into every vowel. Noisy consonants keep their own wave.
    """
    f0, lev = f0_track(x)
    n, on = len(f0), lev > .10 * lev.max()
    base = steady(f0, on)
    hiss = level(sosfiltfilt(butter(3, 3200, "high", fs=SR, output="sos"), x), .012) / level(x, .012)
    talk = on & (hiss[np.arange(n) * HOP] <= .62)
    since, c = np.zeros(n), 99.
    for i in range(n):
        c = 0. if talk[i] and i and not talk[i - 1] else c + .005
        since[i] = c
    low = sosfiltfilt(butter(4, 700, fs=SR, output="sos"), x)
    marks, voiced, t = [], [], HOP
    while t < len(x) - 4 * HOP:                       # one mark for each of his periods, every 5 ms in noise
        i = min(n - 1, t // HOP)
        if talk[i]:
            T = SR / base[i]
            a, b = max(0, int(t - .2 * T)), min(len(x), int(t + .2 * T))
            t = a + int(np.argmax(low[a:b]))
            marks.append(t)
            t = int(t + T)
        else:
            marks.append(int(t))
            t += HOP
        voiced.append(bool(talk[i]))
    marks, voiced = np.array(marks), np.array(voiced)
    period = np.diff(marks, append=marks[-1] + HOP).astype(float)
    slow = np.array([stretch(m / SR) if v else 1. for m, v in zip(marks, voiced)])
    warp = np.concatenate(([0.], np.cumsum(period * slow)))
    rng = np.random.default_rng(seed)
    k = np.hanning(23)
    wander = np.convolve(rng.standard_normal(int(warp[-1] / SR * 200) + 130), k / k.sum(), "same")
    wander /= wander.std()
    y, w = np.zeros(int(warp[-1]) + 9600), np.zeros(int(warp[-1]) + 9600)
    t = 0.
    while t < warp[-2]:
        k = int(np.searchsorted(warp, t, side="right")) - 1
        if k + 1 < len(marks) and warp[k + 1] - t < t - warp[k]:
            k += 1
        half = int(np.clip(period[min(k, len(period) - 1)], 140, 760)) if voiced[k] else HOP
        step = HOP
        if voiced[k]:
            u = t / SR
            scoop = 1 - .16 * np.exp(-since[min(n - 1, marks[k] // HOP)] / .045)
            step = SR / (contour(marks[k] / SR) * scoop * (1 + tremor * np.sin(2 * np.pi * rate * u)
                         + drift * wander[int(u * 200)] + jitter * rng.standard_normal()))
        a, b, at = marks[k] - half, marks[k] + half, int(round(t)) - half + 4800
        if a >= 0 and b <= len(x) and at >= 0:
            g = np.hanning(2 * half)
            y[at:at + 2 * half] += x[a:b] * g * (1 + .05 * rng.standard_normal())
            w[at:at + 2 * half] += g
        t += step
    return (y / np.maximum(w, .6))[4800:4800 + int(warp[-1])]


def throat(y, up, edge=2.4, drive=.8, squash=.36, air=.16, body=180):
    """A tighter, shorter throat by `up`, a brighter voice, breath in it, and a shout's even loudness."""
    y = resample_poly(y, 100, int(round(100 * up)))
    y = sosfiltfilt(butter(2, body, "high", fs=SR, output="sos"), y)
    y = y + (10 ** (edge / 20) - 1) * sosfilt(butter(1, 1100, "high", fs=SR, output="sos"), y)
    band = [2700 / 2 ** (.5 / 1.3), 2700 * 2 ** (.5 / 1.3)]
    y = y + (10 ** (3. / 20) - 1) * sosfilt(butter(1, band, "band", fs=SR, output="sos"), y)
    breath = sosfilt(butter(2, [1400, 7000], "band", fs=SR, output="sos"), np.random.default_rng(5).standard_normal(len(y)))
    y = y + air * level(y) * breath / breath.std()
    y /= np.abs(y).max()
    env = level(y)
    y *= (np.maximum(env, .05 * env.max()) / env.max()) ** -squash * (env / (env + .012 * env.max()))
    y = np.tanh(drive * y / np.abs(y).max()) / np.tanh(drive)
    y = sosfiltfilt(butter(4, 11000, fs=SR, output="sos"), y)
    return .8 * y / np.abs(y).max()


# Seconds in the "Hey! Hey! Terry! I'm in here too!" reading. The lead-in only exists to work him up.
UP = 1.10
CALL = dict(span=(3.36, 4.00), seed=3, hz=[(3.42, 300), (3.55, 335), (3.66, 330), (3.74, 385), (3.89, 315)],
            slow=[(3.42, 1.1), (3.6, 1.1), (3.66, 1.55), (3.86, 1.55), (3.9, 1)])
REST = dict(span=(4.42, 5.80), seed=8, hz=[(4.49, 300), (4.6, 325), (4.78, 335), (5.0, 375), (5.15, 335), (5.24, 360),
                                           (5.38, 425), (5.5, 405), (5.64, 300)],
            slow=[(4.49, 1), (5.24, 1), (5.32, 1.5), (5.6, 1.5), (5.66, 1)])
PAUSE = .26


def reading(key, name, raw):
    """The two halves of the shout, frightened, with room for one breath between them."""
    assert (key, name) == ("shout", "fright1")
    out = []
    for part in (CALL, REST):
        a, b = part["span"]
        x = np.array(raw[int(a * SR):int(b * SR)], float)
        fade = np.linspace(0, 1, HOP)
        x[:HOP] *= fade
        x[-HOP:] *= fade[::-1]
        hz, slow = np.array(part["hz"], float).T, np.array(part["slow"], float).T
        out.append(throat(frightened(x, lambda s: float(np.interp(s + a, *hz)) / UP,
                                     lambda s: float(np.interp(s + a, *slow)) * UP, part["seed"]), UP))
    return np.concatenate([out[0], np.zeros(int(PAUSE * SR)), out[1]]).astype("f")
