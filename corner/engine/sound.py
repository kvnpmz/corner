"""Recordings, simple sound building and the final mix. Sound is mono or stereo samples at 48 kHz."""

from functools import lru_cache
import tempfile
import json, subprocess as sp, hashlib, os, re
from pathlib import Path
import numpy as np
from scipy.io import wavfile

fps = 30
rate = 48000
spf = rate // fps
cast = {"M": ("marv", "marv"), "G": ("gus", "javert")}
speakers = {
    "pocket": (Path("/workspace/tools/pocket-tts/say"), "pocket-tts 3.3.0"),
    "phonon": (Path("/workspace/tools/phonon/say"), "ptts 0.9.0"),
}
hearer = Path("/workspace/tools/parakeet/hear")
MARV_REVISION = "deadpan-tone-v1"
MARV_PREFIX = f"pocket-marv-{MARV_REVISION}-"


class _FinishedSpeech(np.ndarray):
    """A cached take that already includes the dialogue treatment used by mix.process."""


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1) + "\n")


def digest(path):
    """SHA-256 of a file."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def raw(path):
    """Decode any recording to mono samples at 48 kHz."""
    return np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1", "-i", path, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"]
        ),
        np.float32,
    )


def wav(path):
    """A recording as mono samples at 48 kHz, without the silence around it."""
    name = Path(path).name
    x = _trim(str(path), digest(path), tuple(map(tuple, rest_edits.get(name, ())))).copy()
    return x.view(_FinishedSpeech) if name.startswith(MARV_PREFIX) else x


@lru_cache(maxsize=96)
def _trim(path, sha, edits):
    x = raw(path)
    if len(x) < 480 or not np.isfinite(x).all() or digest(path) != sha:
        raise ValueError(f"{path}: invalid or changing recording")
    start, end = trim_bounds(x, path)
    x = x[start:end]
    for a, b in reversed(edits):
        x = _remove(x, a * 480, b * 480)
    return x


def _remove(x, i, j):
    if not 96 <= i < j <= len(x)-96 or np.abs(x[i:j]).max() >= 0.013 * abs(x).max():
        raise ValueError("shorten: choose only quiet samples inside the pause, leave both syllables intact")
    x = np.r_[x[:i], x[j:]]
    fade = np.linspace(1, 0, 96)
    x[i - 96 : i] *= fade
    x[i : i + 96] *= fade[::-1]
    return x


def shorten(raw, first, end):
    """Cut quiet take frames [first, end) from a raw recording. In voices.json use "shorten": [28, 68]."""
    if type(first) is not int or type(end) is not int:
        raise ValueError("shorten: use whole take frames")
    start, stop = trim_bounds(raw)
    middle = _remove(raw[start:stop], first * spf, end * spf)
    return np.r_[raw[:start], middle, raw[stop:]]


def trim_bounds(x, path="take"):
    """Keep the original core, then look nearby for quiet fricatives and delayed stops."""
    e = np.sqrt(np.mean(x[: len(x) // 480 * 480].reshape(-1, 480) ** 2, axis=1))
    ix = np.flatnonzero(e > e.max() * 0.036)
    if not ix.size:
        raise ValueError(f"{path}: silent recording")
    start, end = max(0, int(ix[0]) - 2), int(ix[-1]) + 5
    quiet = e > e.max() * 0.005
    pairs = np.flatnonzero(quiet[:-1] & quiet[1:])
    before = pairs[(pairs >= start - 10) & (pairs < start)]
    after = pairs[(pairs >= end - 1) & (pairs < end + 19)]
    if before.size:
        start = max(0, int(before[0]) - 1)
    if after.size:
        end = int(after[-1]) + 3
    return start * 480, min(len(x), end * 480)


# Legacy filename -> ranges in 10 ms units. New films use shorten on an individual read.
rest_edits = {}


def speaker(voice):
    # Keep Jean's original cache paths available to earlier films.
    return "pocket" if voice in ("marv", "javert", "jean") else "phonon"


def takekey(voice, text, alt):
    key = [speakers[speaker(voice)][1], voice, text, alt]
    if voice == "marv":
        key.append(MARV_REVISION)
    return hashlib.sha256(json.dumps(key).encode()).hexdigest()


def takepath(voice, text, alt):
    slug = re.sub("[^a-z0-9]+", "-", voice.lower()).strip("-")
    prefix = MARV_PREFIX if voice == "marv" else f"{speaker(voice)}-{slug}-"
    return Path("library/vo/cache") / f"{prefix}{takekey(voice, text, alt)[:24]}.wav"


def hear(*paths):
    from recognition import batch

    def ask(first, fds):
        env = dict(os.environ)
        if fds:
            env["CORNER_TRANSCRIBE_FD"] = str(fds[0])
        else:
            env.pop("CORNER_TRANSCRIBE_FD", None)
        with tempfile.TemporaryFile() as marker:
            env["CORNER_SERVER_MARKER"] = str(marker.fileno())
            try:
                out = sp.check_output([hearer, *(paths[i] for i in first)], text=True, env=env,
                                      pass_fds=(*fds, marker.fileno()))
            finally:
                if marker.tell() and os.getenv("CORNER_RUN_ID"):
                    from cornerctl.telemetry import note
                    note("server", starts=1)
        return [json.loads(line)["text"] for line in out.splitlines()]

    return batch("transcription", map(digest, paths), ask)


def schedule(episode, lines, gaps, alts=None, generate=False, voices=cast, deliveries=None):
    t = 0
    events = []
    alts = alts or {}
    hits = 0
    for k, w, text, direction in lines:
        voice = voices[w][1]
        alt = alts.get(k, "main")
        read = (deliveries or {}).get(k, text)
        path = takepath(voice, read, alt)
        tool, version = speakers[speaker(voice)]
        if not path.exists():
            if not generate:
                raise FileNotFoundError(f"{k} has no recording at {path}, restore it or run corner build N voices")
            if sp.check_output([tool, "--version"], text=True).strip() != version:
                raise ValueError(f"{tool}: restore pinned {version}")
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(f".{os.getpid()}.tmp.wav")
            try:
                cmd = [tool, voice, read, tmp, str(int(takekey(voice, read, alt)[:8], 16))]
                if os.getenv("CORNER_RUN_ID"):
                    from cornerctl.telemetry import timed
                    with timed("synthesis"):
                        sp.run(cmd, check=True)
                else:
                    sp.run(cmd, check=True)
                wav(tmp)
                try:
                    os.link(tmp, path)
                except FileExistsError:
                    if path.is_symlink() or not path.is_file():
                        raise ValueError(f"invalid voice cache entry {path}")
                    wav(path)
                    hits += 1
            finally:
                tmp.unlink(missing_ok=True)
        else:
            hits += 1
        n = len(wav(path))
        a = t + gaps[k]
        t = a + (n + spf - 1) // spf
        events.append(
            dict(
                id=k,
                speaker=w,
                text=text,
                **({"delivery": read} if read != text else {}),
                direction=direction,
                voice=voice,
                engine=version,
                take=alt,
                path=str(path),
                sha256=digest(path),
                start=a,
                end=t,
                samples=n,
            )
        )
        if generate:
            print(k, a, t, round(n / rate, 2), text, flush=True)
    assert len(set(r["id"] for r in events)) == len(events)
    print(f"{episode}: {hits} cached, {len(events) - hits} generated")
    return events


import scipy.signal as sig
from scipy.ndimage import gaussian_filter1d


def norm(x, db):
    """Scale a sound to an RMS level of db below full scale."""
    return x * (10 ** (db / 20) / max(1e-7, np.sqrt((x * x).mean())))


def filt(x, f, typ="bandpass"):
    """Filter a sound: a band [low, high] in Hz, or one cutoff for highpass or lowpass."""
    return sig.sosfilt(sig.butter(2, f, typ, fs=rate, output="sos"), x, axis=0)


def clock(seconds):
    """Seconds at every sample of a sound, starting at zero."""
    return np.arange(round(rate * seconds)) / rate


def air(rng, n, low, high):
    """Filtered noise for n samples, from low to high Hz, at unit RMS."""
    return norm(filt(rng.standard_normal(n), [low, high]), 0)


def room(t, rng):
    """Quiet room tone, with a shared low bed and softer diffuse air."""
    bed = air(rng, len(t), 90, 540)
    return np.column_stack([bed + 0.32 * air(rng, len(t), 470, 2080) for _ in range(2)])


def knock(t, rng):
    """Short wooden knock with a noisy attack and a hollow decay."""
    phase = 2*np.pi*rng.uniform(135, 205)*t
    hit = air(rng, len(t), 400, 4200) * np.exp(-155*t)
    body = np.sin(phase) + .46*np.sin(1.68*phase) + .18*np.sin(3.5*phase)
    return hit + (body + .7*air(rng, len(t), 90, 480)) * np.exp(-38*t)


def cloth(t, rng):
    """Soft clothing movement with a longer release."""
    u = t / t[-1]
    return (air(rng, len(t), 290, 1500) + .19*air(rng, len(t), 1750, 3700)) * np.sin(np.pi*u**.8)**1.7


def paper(t, rng):
    """Paper sliding with its edge catching."""
    chatter = .34 + .66*np.sin(2*np.pi*(14*t + 36*t*t))**4
    return air(rng, len(t), 710, 5900) * chatter * np.sin(np.pi*t/t[-1])**2


def traffic(t, rng):
    """A passing vehicle, road noise and a motor dropping in pitch, left to right."""
    u = t / t[-1]
    phase = 2*np.pi*rng.uniform(83, 135)*t*(1.07 - .085*u)
    motor = np.sin(phase) + .38*np.sin(phase*2) + .14*np.sin(phase*3)
    road = air(rng, len(t), 160, 1050) + .2*air(rng, len(t), 650, 2600)
    car = (road + .52*motor) / (1 + (5.8*(u-.42))**2)
    side = .32*np.tanh(6*(u-.42))
    return np.column_stack([car*(1-side), car*(1+side)])


def click(t, rng):
    """A button or a small switch."""
    return (air(rng, len(t), 900, 4500) + 1.7*np.sin(2*np.pi*rng.uniform(650, 715)*t)) * np.exp(-111*t)


def latch(t, rng):
    """A catch or a door handle: a light clack, then a heavier one a frame later."""
    def clack(delay, hz, size, level):
        u = np.maximum(t-delay, 0)
        y = u/size
        ring = np.sin(2*np.pi*hz*u)*np.exp(-19*y) + .51*np.sin(2*np.pi*1.61*hz*u)*np.exp(-28*y)
        grain, hit = air(rng, len(t), .6*hz, 4.7*hz)*np.exp(-22*y), air(rng, len(t), 550, 5300)*np.exp(-95*y)
        return level*(t >= delay)*(ring + .68*grain + .53*hit)
    return clack(0, 768, .28, .71) + clack(1/fps, 351, .53, 1)


def door(t, rng):
    """A car or house door shutting, with the frame answering a frame later."""
    def thud(delay, low, high, hz, decay, level):
        u = np.maximum(t-delay, 0)
        body = .78*np.sin(2*np.pi*hz*u)*(1 + .4*np.sin(86*u)) + .66*air(rng, len(t), low, high)
        return level*(t >= delay)*body*np.exp(-u/decay)
    return (thud(0, 108, 1622, 94, .069, 1) + thud(1/fps, 78, 339, 68, .12, .71)
            + thud(1/fps, 757, 4257, 603, .058, .32))


def starter(t, rng):
    """A starter motor straining before the engine catches."""
    phase = 2*np.pi*np.cumsum(443 + 53*np.sin(42*t) + 176*t)/rate
    return (np.sin(phase) + .46*np.sin(2*phase) + air(rng, len(t), 180, 1400)) * (.66 + .32*np.cos(42*t))


def motor(t, rng, leave=None):
    """A car engine: a burst of revs as it catches, then idling. From leave, in seconds, it pulls away and the revs climb."""
    away = np.maximum(t-leave, 0) if leave is not None else 0
    phase = 2*np.pi*np.cumsum(53 + 65*np.exp(-2.9*t) + 64*away + 1.75*np.sin(24*t))/rate
    body = sum(np.sin(i*phase + .11*i*i)/i**.88 for i in range(1, 16))
    body += .39*air(rng, len(t), 78, 345) + .15*air(rng, len(t), 355, 871)*(.65 + .35*np.cos(phase))
    return body * (1 + .88*np.exp(-6*t))


def near(x):
    """Music from a small speaker beside us: no deep bass, no sparkle and a dip in the middle."""
    x = filt(x, [150, 5800])
    return x - .35*filt(x, [600, 3300])


def muffled(x):
    """A sound through glass or a wall: the bass comes through and little else."""
    return filt(x, [46, 1100]) + .28*filt(x, [160, 3350])


def distant(x):
    """A sound from far off or down a phone line, thin and without bass."""
    return filt(x, [430, 2600])


HEARD = {"near": near, "muffled": muffled, "distant": distant, "full": lambda x: x}

# Renderer, stem, duration in seconds (None fills the edit), edge fade in seconds.
EFFECTS = {
    "room": (room, "atmosphere", None, .09),
    "traffic": (traffic, "atmosphere", 3.6, .24),
    "knock": (knock, "foley", .18, .001),
    "cloth": (cloth, "foley", .4, .009),
    "paper": (paper, "foley", .32, .006),
    "click": (click, "foley", .084, .001),
    "latch": (latch, "foley", .22, .001),
    "door": (door, "foley", .72, .002),
}


def add(b, x, t, db, pan=0, fade=0.01):
    """Mix a sound into the stereo array b at t seconds, at an RMS level of db, with short fades. pan runs from -1, left, to 1, right."""
    start = round(t * rate)
    n = min(len(x), len(b) - start)
    assert start >= 0 and n > 0
    x = norm(x[:n], db)
    u = np.arange(n)
    if x.ndim == 1:
        x = x[:, None]
    b[start : start + n] += (
        x * np.clip(np.minimum(u, n - 1 - u) / (rate * fade), 0, 1)[:, None] * [1 - pan, 1 + pan]
    )


def speech(x):
    """Take the rumble out of a voice, lift its presence and soften its peaks."""
    # Both the default mixer and custom episode mixes call speech on a take.
    # Leave their own effects and level controls in place for finished dialogue.
    if isinstance(x, _FinishedSpeech):
        return np.asarray(x)
    x = filt(x, 80, "highpass")
    return np.tanh(norm(x + 0.16 * filt(x, [1500, 4300]), -14) * 1.55)


def shapes(x):
    """A voice's mouth values on every frame: jaw, hiss, round and wide."""
    def energy(x):
        a = np.pad(x, (0, (-len(x)) % spf)).reshape(-1, spf)
        return np.sqrt((a * a).mean(1))

    e = energy(x)
    normed = np.clip((e / np.percentile(e, 90)) ** 0.85, 0, 1)
    hi = energy(filt(x, 3100, "highpass"))
    hiss = np.clip(hi / (e + 0.06) * 3, 0, 1)
    low = energy(filt(x, [230, 920]))
    mid = energy(filt(x, [1360, 2800]))
    wide = np.clip(mid / (e + 0.024) * 2 - 0.36, 0, 1) * (1 - hiss * 0.72)
    rnd = np.clip((low - mid) / (e + 0.02) * 1.8 - 0.68, 0, 1)
    jaw = gaussian_filter1d(normed * (1 - 0.56 * hiss), 0.51)
    return np.stack((jaw, hiss, gaussian_filter1d(rnd, 0.96), gaussian_filter1d(wide, 0.95)), axis=1)


def master(folder, stems, gain):
    """Write the stems, the premix and the limited mix.wav to a folder."""
    mix = sum(stems.values())
    for k, v in {**stems, "premix": mix}.items():
        wavfile.write(str(folder) + "/" + k + ".wav", rate, v.astype("f"))
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(folder) + "/premix.wav",
            "-af",
            f"volume={gain}dB,alimiter=limit=0.79:attack=4:release=80:level=false:latency=true",
            "-ar",
            "48000",
            "-c:a",
            "pcm_s24le",
            str(folder) + "/mix.wav",
        ],
        check=True,
    )
