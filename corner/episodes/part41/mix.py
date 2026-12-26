"""Inside a parked coupe: a low radio, paper, and then the wash arriving on every side."""
import subprocess

import numpy as np

import blocking
import sound
from directions import when

NEON, SKYLINE = "audio/music/neon_drive.wav", "audio/music/skyline_car.mp3"
GAIN = 0.2
RATE, SPF = sound.rate, sound.spf


def inputs():
    return [NEON, SKYLINE]


def song(path, seconds):
    """Both channels of an owner's song from its first sample."""
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-t", f"{seconds:.4f}", "-i", path,
                                    "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"])
    return np.frombuffer(data, "<f4").reshape(-1, 2).astype(float)


def curve(n, *points):
    """A smooth level for n samples through (frame, value) points."""
    f = np.arange(n) / SPF
    x, y = zip(*points)
    k = np.clip(np.searchsorted(x, f, "right") - 1, 0, len(x) - 2)
    x, y = np.array(x, float), np.array(y, float)
    u = np.clip((f - x[k]) / (x[k + 1] - x[k]), 0, 1)
    return y[k] + (y[k + 1] - y[k]) * u * u * (3 - 2 * u)


def levels(e):
    return dict(db=-15.6 if e["id"] == "shout" else -18., pan=.05 if e["speaker"] == "M" else -.05)


def reflection(session, e, x):
    """Two short bounces off glass and vinyl. The shout gets the whole small cabin back."""
    loud = e["id"] == "shout"
    for lag, pan, drop in ((150, .35, 0), (262, -.4, 3), (431, .2, 6)):
        session.add("atmosphere", sound.filt(x, [260, 5200]), line=e["id"], offset=lag, pan=pan,
                    db=(-28.5 if loud else -39) - drop)
    if loud:
        rng = np.random.default_rng(410)
        t = sound.clock(.20)
        tail = rng.standard_normal(len(t)) * np.exp(-t * 34)
        wet = np.convolve(sound.filt(x, [320, 3600]), tail)[:len(x) + len(t) - 1]
        session.add("atmosphere", wet, line=e["id"], offset=500, db=-33)


def ducked(session, depth, before=5, after=9):
    """1 between the lines, down to depth under them."""
    n = session.samples
    g = np.ones(n)
    for e in session.events:
        a, b = e["startSample"], e["endSample"]
        i, j = max(0, a - before * SPF), min(n, b + after * SPF)
        f = np.arange(i, j)
        ramp = np.minimum(np.clip((f - i) / max(1, a - i), 0, 1), np.clip((j - f) / max(1, j - b), 0, 1))
        g[i:j] = np.minimum(g[i:j], 1 - (1 - depth) * ramp * ramp * (3 - 2 * ramp))
    return g


def radio(session):
    """Neon Drive low out of the dash until the knob turns. Then Skyline, all of it."""
    n = session.samples
    turn = when("moment.knob") + 5
    cut = turn * SPF - 1400
    x = song(NEON, n / RATE)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    mono = x.mean(1, keepdims=True)
    x = sound.filt(.72 * mono + .28 * x, [170, 4600])
    x += .5 * sound.filt(x, [700, 2600])
    x *= (ducked(session, .66) * curve(n, (0, .92), (90, 1.), (when("moment.spin"), 1.), (when("moment.deep"), 1.12), (n / SPF, 1.12)))[:, None]
    x[cut:] = 0
    x[cut - 700:cut] *= np.linspace(1, 0, 700)[:, None]
    session.stems["music"][:n] += sound.norm(x[:cut], -31.5).astype("f") if cut >= n else np.pad(
        sound.norm(x[:cut], -31.5), ((0, n - cut), (0, 0))).astype("f")
    left = n - turn * SPF
    y = song(SKYLINE, left / RATE)[:left]
    f = np.arange(left) / SPF
    small = sound.filt(y.mean(1, keepdims=True) * np.ones(2), [210, 3800])
    w = np.clip(f / 11, 0, 1)[:, None]
    w = w * w * (3 - 2 * w)
    y = small * (1 - w) * .55 + y * w
    y *= np.clip((left / SPF - f) / 4., 0, 1)[:, None] ** .7
    session.stems["music"][turn * SPF:turn * SPF + left] += sound.norm(y, -15.2).astype("f")


def machine(session, rng):
    """Motor, wet ribbons and spray, heard through steel and glass and close behind the foam."""
    n = session.samples
    a, z = when("moment.spin"), when("moment.clear")
    state = [blocking.weather(f) for f in range(n // SPF)]
    at = np.arange(n) / SPF
    near = np.interp(at, range(len(state)), [np.exp(-((s["z"] - .5) / 1.5) ** 2) for s in state])
    run = np.interp(at, range(len(state)), [s["run"] for s in state])
    sealed = np.interp(at, range(len(state)), [s["gloom"] for s in state])
    t = np.arange(n) / RATE
    duck = ducked(session, .52, 6, 10)
    pitch = 2 * np.pi * np.cumsum(38 + 21 * run) / RATE
    hum = np.sin(pitch) + .5 * np.sin(2 * pitch + .6) + .22 * np.sin(5 * pitch) + .10 * np.sin(9.03 * pitch)
    hum *= 1 + .07 * np.sin(2 * np.pi * 1.7 * t)
    session.stems["atmosphere"] += (sound.norm(hum * run, -45) * (.5 + .5 * near) * duck)[:, None].astype("f")
    spin = 2 * np.pi * 9.3 * 30 / 360
    for side, drift in ((-1, 0.), (1, 1.9)):
        flap = .62 + .38 * np.sin(spin * 5 * t + drift) + .22 * np.sin(spin * 1.0 * t + 2 * drift)
        x = sound.air(rng, n, 130, 1500) + .45 * sound.air(rng, n, 900, 3600) * (1 - .55 * sealed)
        x = sound.norm(x * flap * run * (.16 + .84 * near), -40.5) * duck
        session.stems["atmosphere"] += (x[:, None] * [1 + .55 * -side, 1 + .55 * side]).astype("f")
    wet = sound.air(rng, n, 1300, 6400) * (1 + .5 * sound.filt(np.abs(rng.standard_normal(n)), 9, "lowpass"))
    spray = curve(n, (0, 0), (a + 10, 0), (a + 34, 1), (when("moment.shut"), .7), (when("moment.deep"), .22), (z - 30, .12), (z, .0), (n / SPF, 0))
    session.stems["atmosphere"] += (sound.norm(wet * spray, -44) * duck)[:, None].astype("f")


def design(session):
    rng = np.random.default_rng(41041)
    clock, air, sine = sound.clock, lambda t, lo, hi: sound.air(rng, len(t), lo, hi), lambda t, h: np.sin(2 * np.pi * h * t)
    n = session.samples

    def fx(frame, x, db, pan=0., fade=.0015, stem="foley"):
        session.add(stem, x, frame=int(round(frame)), db=db, pan=pan, fade=fade)

    radio(session)
    machine(session, rng)
    # The street outside before the foam, and a car going by.
    out = when("moment.front")
    t = clock((out + 40) / 30)
    session.add("atmosphere", air(t, 90, 700) + .15 * air(t, 700, 2600), db=-49, fade=.5, pan=-.15)
    session.fx("traffic", 96, seconds=4., db=-44)

    def rustle(a, b, db, pan=-.12):
        t = clock((b - a) / 30)
        body = np.sin(np.pi * t / t[-1]) ** .7
        crackle = (rng.random(len(t)) > .9986) * rng.uniform(.4, 1., len(t)) * 26
        x = air(t, 420, 3300) * body * (.6 + .4 * np.abs(np.sin(31 * t + 2 * np.sin(9 * t))))
        fx(a, x + sound.filt(crackle * body, [900, 6200]), db, pan, .012)

    def tap(f, db):
        t = clock(.09)
        fx(f, (sine(t, 310) + .5 * sine(t, 470)) * np.exp(-t * 85) + .5 * air(t, 700, 4200) * np.exp(-t * 130), db, -.1, .0008)

    tap(when("moment.tap"), -31)
    tap(when("moment.tap") + 9, -33)
    m = lambda k: when("moment." + k)
    rustle(m("trace") - 8, m("traced") + 4, -45)
    rustle(m("lift") + 32, m("lift") + 48, -41)
    rustle(m("lower"), m("lower") + 15, -40)
    rustle(m("drop"), m("drop") + 20, -42)
    rustle(m("hide") - 3, m("hide") + 15, -33, -.2)

    # The programme starts: a relay, a cheerful chime, the motor.
    s = m("spin")
    t = clock(.16)
    fx(s - 7, (sine(t, 118) + .6 * sine(t, 236)) * np.exp(-t * 38) + .5 * air(t, 300, 2600) * np.exp(-t * 90), -39, .1)
    for i, h in enumerate((784., 1046.5)):
        t = clock(.8)
        fx(s - 3 + 5 * i, (sine(t, h) + .3 * sine(t, 2 * h) + .12 * sine(t, 3.01 * h)) * np.exp(-t * 6.5), -35, .12, .003, "atmosphere")
    # Foam slides over the glass in long soft washes, with nothing in them that could pass for a knock.
    for f, sec, db, pan in ((m("front") - 2, 1.5, -39, 0.), (m("side") - 6, 1.6, -40, -.35), (m("shut") - 4, 1.4, -41, .3)):
        t = clock(sec)
        body = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 1.6
        fizz = (rng.random(len(t)) > .9975) * rng.uniform(.3, 1., len(t)) * 9
        fx(f, (air(t, 260, 1700) + .35 * air(t, 1700, 5200) + sound.filt(fizz, [2200, 7800])) * body, db, pan, .08, "atmosphere")
    # Two blunt blows of a fist on glass packed with foam.
    session.fx("cloth", int(m("thump1")) - 19, seconds=.45, db=-38, pan=-.2)
    for f, db, h in ((m("thump1"), -17.5, 98.), (m("thump2"), -16., 91.)):
        t = clock(.46)
        x = 1.25 * np.sin(2 * np.pi * (h * t - 22 * t * t)) * np.exp(-t * 11)
        x += .75 * np.sin(2 * np.pi * (2.1 * h * t - 60 * t * t) + .5) * np.exp(-t * 17)
        x += .80 * air(t, 90, 420) * np.exp(-t * 26) + .34 * air(t, 420, 1500) * np.exp(-t * 48)
        shiver = np.sign(sine(t, 63)) * air(t, 500, 2100) * np.exp(-((t - .05) / .045) ** 2)      # the pane in its rubber
        fx(f, (x + .10 * shiver) * np.clip(t / .004, 0, 1), db, -.22, .0006)
    # The knob: two detents and a breath of static between the stations.
    k = m("knob")
    for f, db in ((k, -30), (k + 3, -32)):
        t = clock(.05)
        fx(f, (sine(t, 1420) + .6 * sine(t, 2300)) * np.exp(-t * 170) + .5 * air(t, 900, 5200) * np.exp(-t * 200), db, .03, .0006)
    t = clock(.15)
    fx(k + 1, air(t, 700, 5200) * np.clip(t * 40, 0, 1) * np.clip((t[-1] - t) * 30, 0, 1), -30, 0, .004)
    # Clean water takes the foam away.
    c = m("clear")
    t = clock(1.7)
    fx(c - 6, (air(t, 300, 5200) + .5 * air(t, 120, 700)) * np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 1.3, -36, 0, .05, "atmosphere")
    for f in rng.integers(m("sun") + 24, n // SPF - 6, 14):
        t = clock(.06)
        fx(f, sine(t, rng.uniform(900, 2100)) * np.exp(-t * 75), -46, rng.uniform(-.6, .6), .001, "atmosphere")
