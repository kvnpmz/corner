"""Gus sings the first line of “Happy Birthday to You” (public domain) from his own spoken take.

Pocket TTS speaks but cannot sing, and the venv has no pitch library. Each syllable of a javert
take is found from its energy, each vowel is retuned to the melody and held to the beat with
pitch-synchronous overlap-add on the original waveform, and every consonant is kept exactly as
he recorded it. numpy and scipy only. The line dies on “you”: the last note sags and fades.

tune1 stretched his whole spoken “you”, which glides so slowly out of its “y” that the loud
part of the held note was an “ee” and the word heard as “me”. tune2 plays that glide quickly
and holds the steady “oo” from the end of his own “to” instead (held_you).
"""
import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 48000
HOP = 240  # 5 ms analysis frames
# Sol sol la sol do ti, as semitones above sol.
STEPS = (0, 0, 2, 0, 5, 4)
# Three-four with a dotted pickup. “You” is cut short where the song dies.
BEATS = (0.75, 0.25, 1.0, 1.0, 1.0, 1.55)


def yin(x, fmin=62.0, fmax=320.0, win=1536, threshold=0.18):
    """Per 5 ms frame: f0 in Hz (0 when unvoiced), aperiodicity and RMS."""
    tmin, tmax = int(SR / fmax), int(SR / fmin) + 2
    n = max(0, (len(x) - win - tmax) // HOP)
    f0, ap, rms = np.zeros(n), np.ones(n), np.zeros(n)
    size = 1 << int(np.ceil(np.log2(win + tmax)))
    for i in range(n):
        s = x[i * HOP: i * HOP + win + tmax].astype(float)
        rms[i] = np.sqrt(np.mean(s[:win] ** 2))
        cs = np.concatenate(([0.0], np.cumsum(s * s)))
        taus = np.arange(tmax)
        energy = cs[win] + (cs[taus + win] - cs[taus])
        acf = np.fft.irfft(np.fft.rfft(s, size) * np.conj(np.fft.rfft(s[:win], size)), size)[:tmax]
        d = np.maximum(energy - 2 * acf, 0)
        d[0] = 0
        cm = np.ones(tmax)
        run = np.cumsum(d[1:])
        cm[1:] = d[1:] * np.arange(1, tmax) / np.maximum(run, 1e-12)
        below = np.flatnonzero(cm[tmin:tmax - 1] < threshold)
        if below.size:
            t = tmin + below[0]
            while t + 1 < tmax - 1 and cm[t + 1] < cm[t]:
                t += 1
        else:
            t = tmin + int(np.argmin(cm[tmin:tmax - 1]))
        a, b, c = cm[t - 1], cm[t], cm[t + 1]
        shift = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) > 1e-12 else 0.0
        ap[i] = b
        if b < threshold * 1.6:
            f0[i] = SR / (t + np.clip(shift, -0.5, 0.5))
    return f0, ap, rms


def voiced_mask(f0, rms):
    return (f0 > 0) & (rms > 0.06 * rms.max())


def syllables(x, count=6):
    """Split the take into `count` syllables at its deepest energy dips. Returns
    (start, vowel_start, vowel_end, end) in samples for each."""
    f0, ap, rms = yin(x)
    level = np.convolve(rms, np.ones(3) / 3, mode="same")
    db = 20 * np.log10(np.maximum(level, 1e-6) / level.max())
    speech = db > -32
    idx = np.flatnonzero(speech)
    first, last = idx[0], idx[-1] + 1
    # Word regions: speech with gaps no longer than 60 ms.
    regions, a = [], first
    for i in range(first + 1, last):
        if speech[i - 1] and not speech[i]:
            gap_end = i
            while gap_end < last and not speech[gap_end]:
                gap_end += 1
            if gap_end - i > 12:
                regions.append([a, i])
                a = gap_end
    regions.append([a, last])
    # Split at the deepest internal dips until there are enough syllables.
    while len(regions) < count:
        best = None
        for r, (a, b) in enumerate(regions):
            for v in range(a + 10, b - 10):
                if db[v] <= db[v - 1] and db[v] <= db[v + 1]:
                    depth = min(db[a:v].max(), db[v:b].max()) - db[v]
                    if best is None or depth > best[0]:
                        best = (depth, r, v)
        if best is None:
            raise ValueError("could not find enough syllables")
        _, r, v = best
        a, b = regions[r]
        regions[r:r + 1] = [[a, v], [v, b]]
    if len(regions) != count:
        raise ValueError(f"expected {count} syllables, found {len(regions)}")
    out = []
    for a, b in regions:
        # The vowel is the loud core of the syllable. His voice is creaky, so voicing
        # alone cannot find it.
        peak = db[a:b].max()
        core = np.flatnonzero(db[a:b] > peak - 9.0) + a
        va, vb = core[0], core[-1] + 1
        if vb - va < 6:
            raise ValueError("syllable without a vowel")
        out.append(tuple(int(v * HOP) for v in (a, va, vb, b)))
    return out, f0


def pitch_marks(x, f0, a, b):
    """Analysis marks one period apart on the low-passed waveform, inside [a, b)."""
    low = sosfiltfilt(butter(4, 900, fs=SR, output="sos"), x)
    voiced = f0[a // HOP:b // HOP]
    voiced = voiced[(voiced > 55) & (voiced < 140)]
    fallback = np.median(voiced) if voiced.size else 78.0

    def period(t):
        i = min(len(f0) - 1, max(0, t // HOP))
        lo, hi = max(0, i - 6), min(len(f0), i + 7)
        local = f0[lo:hi][(f0[lo:hi] > 55) & (f0[lo:hi] < 140)]
        return SR / (np.median(local) if local.size else fallback)
    t0 = int(period(a))
    start = a + int(np.argmax(low[a:a + t0]))
    marks = [start]
    while True:
        T = period(marks[-1])
        guess = int(marks[-1] + T)
        lo, hi = int(guess - 0.2 * T), int(guess + 0.2 * T)
        if hi >= b:
            break
        marks.append(lo + int(np.argmax(low[lo:hi])))
    return np.array(marks)


def melody_hz(sources):
    """Transpose the melody to sit nearest his own spoken pitch on each syllable."""
    steps = np.array(STEPS, float)
    src = 12 * np.log2(np.array(sources) / 55.0)
    base = np.median(src - steps)
    base = np.round(base)  # an equal-tempered key
    return 55.0 * 2 ** ((base + steps) / 12)


def psola(x, marks, n_out, target, warp, seed=0, jitter=0.03, shimmer=0.09):
    """Resynthesize one vowel of n_out samples. target(t) is the output f0 in Hz at
    output sample t and warp(t) the matching input sample. Jitter and shimmer keep
    some of the creak of his speaking voice in the held notes."""
    rng = np.random.default_rng(seed)
    y = np.zeros(n_out + 2400)
    t = 0.0
    spacing = np.diff(marks)
    while t < n_out:
        src = warp(t)
        k = int(np.argmin(np.abs(marks - src)))
        Ta = int(spacing[min(k, len(spacing) - 1)]) if len(spacing) else int(SR / 100)
        m = marks[k]
        lo, hi = m - Ta, m + Ta
        if lo < 0 or hi > len(x):
            t += SR / target(t)
            continue
        grain = x[lo:hi] * np.hanning(2 * Ta) * (1 + shimmer * rng.standard_normal())
        Ts = SR / target(t) * (1 + jitter * rng.standard_normal())
        at = int(round(t)) - Ta + 1200
        if at >= 0:
            y[at:at + 2 * Ta] += grain * np.sqrt(min(1.6, Ts / Ta))
        t += Ts
    return y[1200:1200 + n_out]


def second_formant(x, a, b, order=12):
    """F2 in Hz every 10 ms over x[a:b] (30 ms windows), by LPC at 12 kHz; nan where unclear."""
    from scipy.signal import resample_poly
    from scipy.linalg import solve_toeplitz
    fs = SR / 4
    y = resample_poly(np.asarray(x[a:b], float), 1, 4)
    y = np.append(y[:1], y[1:] - 0.94 * y[:-1])
    n, hop = int(0.03 * fs), int(0.01 * fs)
    w = np.hamming(n)
    out = []
    for i in range(0, len(y) - n, hop):
        s = y[i:i + n] * w
        r = np.correlate(s, s, "full")[n - 1:n + order]
        if r[0] <= 0:
            out.append(np.nan)
            continue
        lpc = solve_toeplitz(r[:order], -r[1:order + 1])
        roots = np.roots(np.concatenate(([1.0], lpc)))
        roots = roots[np.imag(roots) > 0]
        f = np.angle(roots) * fs / (2 * np.pi)
        bw = -fs / np.pi * np.log(np.abs(roots))
        f = np.sort(f[(f > 180) & (bw < 450)])
        out.append(f[1] if len(f) > 1 else np.nan)
    return np.array(out)


def oo_span(x, part, limit=1000.0):
    """The steady "oo" inside a vowel: the longest run of 10 ms frames with F2 below `limit`."""
    a, va, vb, b = part
    f2 = second_formant(x, va, vb)
    low = np.r_[False, f2 < limit, False]
    edges = np.flatnonzero(np.diff(low.astype(int)))
    runs = list(zip(edges[::2], edges[1::2]))
    if not runs:
        raise ValueError("no steady oo in that vowel")
    i, j = max(runs, key=lambda r: r[1] - r[0])
    if j - i < 8:
        raise ValueError("oo too short to hold")
    return va + 480 * i + 720, min(vb, va + 480 * (j - 1) + 720)


def psola_mix(x, sources, n_out, target, seed=0, jitter=0.03, shimmer=0.09):
    """psola with several sources sharing one set of output pitch epochs. Each source is
    (marks, warp, gain): gain(t) weights its grain at output sample t, so a crossfade between
    two vowels stays in phase."""
    rng = np.random.default_rng(seed)
    y = np.zeros(n_out + 4800)
    t = 0.0
    while t < n_out:
        amp = 1 + shimmer * rng.standard_normal()
        Ts = SR / target(t) * (1 + jitter * rng.standard_normal())
        at = int(round(t)) + 2400
        for marks, warp, gain in sources:
            g = gain(t)
            if g <= 0:
                continue
            k = int(np.argmin(np.abs(marks - warp(t))))
            spacing = np.diff(marks)
            Ta = int(spacing[min(k, len(spacing) - 1)])
            m = marks[k]
            if m - Ta < 0 or m + Ta > len(x):
                continue
            grain = x[m - Ta:m + Ta] * np.hanning(2 * Ta) * amp * g
            y[at - Ta:at + Ta] += grain * np.sqrt(min(1.6, Ts / Ta))
        t += Ts
    return y[2400:2400 + n_out]


def held_you(x, f0, parts, nucleus, target, seed, glide=0.18, cross=(0.12, 0.20)):
    """The last note as "you", not "ee". His spoken "you" glides so slowly from its "y" that a
    held copy of that vowel stays an "ee" while the note is loud. Here the glide plays in
    `glide` seconds and the note then holds the steady "oo" from the end of his own "to",
    level-matched and crossfaded in phase."""
    a, va, vb, b = parts[-1]
    ua, ub = oo_span(x, parts[-2])
    marks_y = pitch_marks(x, f0, va, vb)
    marks_u = pitch_marks(x, f0, ua, ub)
    g = glide * SR
    c0, c1 = cross[0] * SR, cross[1] * SR
    # Level match: the "oo" against the end of the glide it replaces.
    seen = int(va + (vb - va) * min(1.0, c0 / g))
    ref = np.sqrt(np.mean(x[max(va, seen - 2400):seen + 2400] ** 2))
    gain_u = ref / max(1e-9, np.sqrt(np.mean(x[ua:ub] ** 2)))
    span_u = ub - ua

    def warp_y(t):
        return va + (vb - va) * min(1.0, t / g)

    def warp_u(t):
        # Slow ping-pong through the steady "oo", half speed, so no grain repeats in a row.
        s = max(0.0, t - c0) * 0.5
        k = (s / span_u) % 2.0
        return ua + span_u * (k if k <= 1.0 else 2.0 - k)

    def w(t):
        return 0.0 if t <= c0 else 1.0 if t >= c1 else np.sin(0.5 * np.pi * (t - c0) / (c1 - c0)) ** 2

    sources = [(marks_y, warp_y, lambda t: np.sqrt(1.0 - w(t))),
               (marks_u, warp_u, lambda t: gain_u * np.sqrt(w(t)))]
    return psola_mix(x, sources, nucleus, target, seed=seed)


def sing(x, beat=0.70, flat=False, sag=1.8, oo=False):
    """The tuned line, or a slow monotone speak-sing when flat. With oo the last note holds
    an "oo" (see held_you); without it every note stretches its own vowel."""
    x = np.asarray(x, float)
    parts, f0 = syllables(x)
    sources = []
    for a, va, vb, b in parts:
        seg = f0[va // HOP: vb // HOP]
        seg = seg[(seg > 55) & (seg < 140)]
        sources.append(np.median(seg) if seg.size else 78.0)
    notes = melody_hz(sources) if not flat else np.full(6, np.median(sources) * 0.94)
    if flat:
        notes = notes * 2 ** (-np.arange(6) * 0.25 / 12)  # a slow, deadpan drift down
    beats = np.array(BEATS) * beat * SR
    out, fade = [], 240
    onsets = [x[max(a, va - int((0.06 if i == 0 else 0.07) * SR)):va] for i, (a, va, vb, b) in enumerate(parts)]
    codas = [x[vb:min(b, vb + int(0.04 * SR))] for a, va, vb, b in parts]
    codas[-1] = codas[-1][:0]  # the song dies inside the vowel
    for i, (a, va, vb, b) in enumerate(parts):
        onset, coda = onsets[i], codas[i]
        following = len(onsets[i + 1]) if i + 1 < len(parts) else 0
        nucleus = max(int(beats[i]) - len(coda) - following, int(0.06 * SR))
        marks = pitch_marks(x, f0, va, vb)
        span = max(1, vb - va)
        f_prev = notes[i - 1] if i else notes[i]
        last = i == len(parts) - 1

        def target(t, i=i, f_prev=f_prev, last=last, n=nucleus):
            glide = min(1.0, t / (0.045 * SR))
            f = f_prev * (1 - glide) + notes[i] * glide
            u = t / SR
            f *= 2 ** (0.18 / 12 * np.sin(2 * np.pi * 5.3 * u) * min(1.0, max(0.0, (u - 0.28) / 0.25)))
            if last:
                f *= 2 ** (-sag / 12 * max(0.0, (t / n - 0.45) / 0.55) ** 1.5)
            return f

        def warp(t, va=va, span=span, n=nucleus):
            return va + span * min(1.0, t / n)

        if last and oo:
            voice = held_you(x, f0, parts, nucleus, target, seed=25 + i)
        else:
            voice = psola(x, marks, nucleus, target, warp, seed=25 + i)
        if last:
            voice *= np.clip(1.25 - 1.25 * np.arange(nucleus) / nucleus, 0, 1) ** 1.3
        for piece in (onset, voice, coda):
            out.append(np.asarray(piece, float))
    # Butt-join with short equal-power crossfades.
    y = out[0].copy()
    for piece in out[1:]:
        if len(piece) <= fade or len(y) <= fade:
            y = np.concatenate((y, piece))
            continue
        w = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
        y[-fade:] = y[-fade:] * (1 - w) + piece[:fade] * w
        y = np.concatenate((y, piece[fade:]))
    lead = np.zeros(int(0.05 * SR))
    return np.concatenate((lead, y, lead)).astype("f4"), notes, parts


def tighten(x, longest):
    """Shorten every silence longer than `longest` seconds to that length. Speech untouched."""
    x = np.asarray(x, float)
    rms = np.sqrt(np.mean(x[: len(x) // HOP * HOP].reshape(-1, HOP) ** 2, axis=1))
    quiet = rms < 0.02 * rms.max()
    keep = np.ones(len(x), bool)
    i, n, limit = 0, len(quiet), int(longest * SR / HOP)
    loud = np.flatnonzero(~quiet)
    first, last = loud[0], loud[-1]
    i = first
    while i < last:
        if quiet[i]:
            j = i
            while j < last and quiet[j]:
                j += 1
            if j - i > limit:
                cut0 = (i + limit // 2) * HOP
                cut1 = (j - limit // 2) * HOP
                keep[cut0:cut1] = False
            i = j
        else:
            i += 1
    y = x[keep]
    return y.astype("f4")


def repair(key, name, raw):
    if key != "song":
        raise ValueError(f"no repair for {key}")
    if name == "tune1":
        return sing(raw)[0]
    if name == "tune2":
        return sing(raw, oo=True)[0]
    if name == "flat1":
        return sing(raw, beat=0.62, flat=True, sag=0.8)[0]
    raise ValueError(f"unknown repair {name}")
