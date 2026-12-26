"""Gus loses his composure once in this film. Pocket's javert only ever speaks, so his own most
urgent reading is pushed up into a shout: pitch-synchronous overlap-add on the original waveform
lifts and holds each word, the voice gets the forward, edgy tilt of a raised larynx, and the
consonants stay his. numpy and scipy only.
"""
import numpy as np
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

SR = 48000
HOP = 240


def f0_track(x, lo=62.0, hi=330.0, win=1920):
    """Fundamental in Hz every 5 ms, zero where the voice is unvoiced or silent."""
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


def marks_of(x, f0):
    """One analysis mark per period where he is voiced and every 5 ms where he isn't."""
    low = sosfiltfilt(butter(4, 700, fs=SR, output="sos"), x)
    marks, voiced, t = [], [], HOP
    while t < len(x) - HOP:
        f = f0[min(len(f0) - 1, t // HOP)]
        if f > 0:
            T = SR / f
            a, b = int(t - 0.22 * T), int(t + 0.22 * T)
            a, b = max(0, a), min(len(x), b)
            t = a + int(np.argmax(low[a:b]))
            marks.append(t)
            voiced.append(True)
            t = int(t + T)
        else:
            marks.append(int(t))
            voiced.append(False)
            t += HOP
    return np.array(marks), np.array(voiced)


def shelf(x, f, db):
    """A gentle high shelf, by adding the band above f."""
    high = sosfilt(butter(1, f, "high", fs=SR, output="sos"), x)
    return x + (10 ** (db / 20) - 1) * high


def bell(x, f, q, db):
    band = sosfilt(butter(1, [f / 2 ** (0.5 / q), f * 2 ** (0.5 / q)], "band", fs=SR, output="sos"), x)
    return x + (10 ** (db / 20) - 1) * band


def level(x, win=0.03):
    k = int(win * SR)
    return np.sqrt(np.convolve(x * x, np.ones(k) / k, mode="same") + 1e-10)


def louder(raw, start, end, *, up=1.06, hold=(), edge=6.0, drive=1.7, squash=0.35, body=140):
    """A reading that is already strained, taken the last step to a shout without touching its melody.

    Throat and pitch rise together by `up`. hold lists [(from s, to s, factor)] vowels to lengthen,
    pitch-synchronously, inside the reading's own voice.
    """
    x = np.asarray(raw[int(start * SR):int(end * SR)], float)
    fade = np.linspace(0, 1, 240)
    x[:240] *= fade
    x[-240:] *= fade[::-1]
    if hold:
        f0, _ = f0_track(x)
        pieces, at = [], 0
        for a, b, factor in hold:
            i, j = int((a - start) * SR), int((b - start) * SR)
            marks, _ = marks_of(x[i:j], f0[i // HOP:j // HOP])
            period = int(np.median(np.diff(marks)))
            add = int(round((factor - 1) * (j - i) / period))
            pieces.append(x[at:i])
            pieces.append(repeat(x[i:j], marks, add))
            at = j
        pieces.append(x[at:])
        x = join(pieces)
    x = resample_poly(x, 100, int(round(100 * up)))
    y = sosfiltfilt(butter(2, body, "high", fs=SR, output="sos"), x)
    y = shelf(y, 1000, edge)
    y = bell(y, 1300, 1.1, 3.5)
    y = bell(y, 2900, 1.4, 3.5)
    y /= np.abs(y).max()
    env = level(y)
    y *= (np.maximum(env, 0.05 * env.max()) / env.max()) ** -squash * (env / (env + 0.012 * env.max()))
    y = np.tanh(drive * y / np.abs(y).max()) / np.tanh(drive)
    y = sosfiltfilt(butter(4, 10500, fs=SR, output="sos"), y)
    return (0.8 * y / np.abs(y).max()).astype("f")


def repeat(x, marks, add):
    """Lengthen a held vowel by walking its own periods more slowly, crossfading period to period."""
    n = len(marks)
    if n < 4 or add <= 0:
        return x
    order = np.round(np.linspace(1, n - 2, n - 2 + add)).astype(int)
    T = int(np.median(np.diff(marks)))
    y = np.zeros(int(marks[1] + T * (len(order) + 2) + len(x) - marks[-2]))
    w = np.zeros_like(y)
    t = marks[1]
    for k in order:
        a = marks[k] - T
        g = x[max(0, a):marks[k] + T]
        win = np.hanning(2 * T)[:len(g)]
        s = t - T
        if s >= 0 and len(g) == 2 * T:
            y[s:s + 2 * T] += g * win
            w[s:s + 2 * T] += win
        t += int(np.diff(marks)[min(k, n - 2)])
    y = y[:t] / np.maximum(w[:t], 0.5)
    head, tail = x[:marks[1]], x[marks[-2]:]
    return join([head, y[marks[1]:t], tail])


def join(pieces, n=96):
    out = pieces[0]
    for p in pieces[1:]:
        if len(out) < n or len(p) < n:
            out = np.concatenate([out, p])
            continue
        u = np.linspace(0, 1, n)
        out = np.concatenate([out[:-n], out[-n:] * (1 - u) + p[:n] * u, p[n:]])
    return out


def lifted(x, ratio, stretch):
    """x with its own melody, creak and all, raised by ratio(s) and slowed by stretch(s), s in seconds."""
    f0, lev = f0_track(x)
    on = lev > 0.08 * lev.max()
    idx = np.flatnonzero(f0)
    for p, q in zip(idx, idx[1:]):                 # creak between two voiced frames is still his voice
        if 1 < q - p <= 24 and on[p:q].all():
            f0[p:q + 1] = np.linspace(f0[p], f0[q], q - p + 1)
    marks, voiced = marks_of(x, f0)
    period = np.diff(marks, append=marks[-1] + HOP).astype(float)
    slow = np.array([stretch(m / SR) if v else 1.0 for m, v in zip(marks, voiced)])
    warp = np.concatenate(([0.0], np.cumsum(period * slow)))
    y, w = np.zeros(int(warp[-1]) + 9600), np.zeros(int(warp[-1]) + 9600)
    t = 0.0
    while t < warp[-2]:
        k = int(np.searchsorted(warp, t, side="right")) - 1
        if k + 1 < len(marks) and warp[k + 1] - t < t - warp[k]:
            k += 1
        T = int(np.clip(period[min(k, len(period) - 1)], 120, 800))
        if voiced[k]:
            step = T / ratio(marks[k] / SR)
            half = T
        else:
            step = half = HOP
        a, b, at = marks[k] - half, marks[k] + half, int(round(t)) - half + 4800
        if a >= 0 and b <= len(x) and at >= 0:
            g = np.hanning(2 * half)
            y[at:at + 2 * half] += x[a:b] * g
            w[at:at + 2 * half] += g
        t += step
    y /= np.maximum(w, 0.6)
    return y[4800:4800 + int(warp[-1])]


def cry(raw, start, end, *, ratio, stretch, up=1.08, edge=7.0, drive=2.0, squash=0.4, body=150):
    """raw[start:end] seconds as a real shout: his own melody lifted, vowels held, throat tight.

    ratio and stretch are [(source seconds, factor)].
    """
    x = np.asarray(raw[int(start * SR):int(end * SR)], float)
    fade = np.linspace(0, 1, 240)
    x[:240] *= fade
    x[-240:] *= fade[::-1]
    a, b = np.array(ratio, float).T, np.array(stretch, float).T
    y = lifted(x, lambda s: float(np.interp(s + start, *a)) / up, lambda s: float(np.interp(s + start, *b)) * up)
    return louder(y, 0, len(y) / SR, up=up, edge=edge, drive=drive, squash=squash, body=body)


# Seconds in the "Fire! Get out! Get out! Terry! I'm in here too!" reading: Terry 4.26 to 4.76,
# I'm in here 5.28 to 5.84, too 5.94 to 6.35. The lead-in only exists to work him up.
CALL = (4.20, 4.86)
REST = (5.20, 6.47)
LIFT = [(4.2, 1.36), (4.6, 1.46), (4.8, 1.29), (5.28, 1.65), (5.8, 1.72), (6.0, 1.90), (6.35, 1.65)]
HOLD = [(4.2, 1), (4.36, 1), (4.45, 1.45), (4.70, 1.45), (4.8, 1), (5.95, 1), (6.05, 1.3), (6.3, 1.3), (6.4, 1)]
READINGS = {
    "cry1": dict(scale=1.0, edge=7.0, drive=2.0, squash=.40, gap=.26),
    "cry2": dict(scale=1.0, edge=5.5, drive=1.4, squash=.30, gap=.26),
    "cry3": dict(scale=.62, edge=7.0, drive=2.0, squash=.40, gap=.26),
}


def reading(key, name, raw):
    """The two halves of the shout, lifted and closed up to one breath."""
    assert key == "shout"
    o = READINGS[name]
    ratio = [(t, 1 + (r - 1) * o["scale"]) for t, r in LIFT]
    parts = [cry(raw, a, b, ratio=ratio, stretch=HOLD, edge=o["edge"], drive=o["drive"], squash=o["squash"])
             for a, b in (CALL, REST)]
    parts[0] = parts[0] * .97
    return np.concatenate([parts[0], np.zeros(int(o["gap"] * SR), "f"), parts[1]]).astype("f")
