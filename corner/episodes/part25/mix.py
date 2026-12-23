"""Feel the Burn: a tinny aerobics loop from the laptop, Foley on the contact frames, a small spy pulse.

Every sound is synthesised here from numpy noise and sine partials. The loop plays from frame 64
until the lid shuts. The pulse runs from the street until the cut away from the window.
"""
import numpy as np
import sound
import blocking

GAIN = 1.8                   # integrated loudness into the -16.5..-13.8 LUFS window
SR = 48000
SPF = 1600
LAPTOP = ("T", "C")
INNER = ("agent", "move")
LOOP_IN = 64                 # the first frame after the isolated "One!"


def levels(e):
    if e["speaker"] == "T":
        return dict(db=-21.0, pan=0.0, fade=0.002)
    if e["speaker"] == "C":
        return dict(db=-22.5, pan=0.0, fade=0.002)
    if e["id"] in INNER:
        return dict(db=-17.4, pan=0.0, fade=0.002)
    db = {"one": -17.2, "song": -19.4, "okay": -18.8, "again": -19.0, "lotion": -18.2}.get(e["id"], -18.2)
    return dict(db=db, pan=-0.06 if e["speaker"] == "G" else 0.03, fade=0.002)


def laptop(x):
    """A small laptop speaker: no lows, a peaky middle, a little crunch."""
    y = sound.filt(x, [430, 5600])
    y = y + 0.55 * sound.filt(y, [1500, 3300])
    return np.tanh(sound.norm(y, -14) * 2.1)


def process(e, x):
    if e["speaker"] in LAPTOP:
        return laptop(x)
    y = sound.speech(x)
    if e["id"] in INNER:
        # Close and dry: a little more chest, none of the room.
        y = 0.82 * y + 0.3 * sound.filt(y, [120, 420])
    if e["speaker"] == "G":
        y = 0.7 * y + 0.26 * sound.filt(y, [210, 5900]) + 0.12 * sound.filt(y, [1270, 3140])
    return y


def reflection(s, e, x):
    if e["id"] in INNER or e["speaker"] in LAPTOP or e["id"] == "one":
        return
    car = e["start"] >= blocking.marks(s.events)["street"]
    taps = ((331, -41, 0.2), (719, -45, -0.25)) if car else ((587, -38, -0.28), (1213, -42, 0.3), (2049, -46, -0.12))
    for dt, g, pan in taps:
        s.add("atmosphere", sound.filt(x, [300, 4200]), line=e["id"], offset=dt, db=g, pan=pan)


def design(s):
    rng = np.random.default_rng(2525)
    lines = {e["id"]: e for e in s.events}

    def st(k):
        return lines[k]["start"]

    def en(k):
        return lines[k]["end"]

    m = blocking.marks(s.events)
    frames = s.samples // SPF

    def time(d):
        return np.arange(int(round(d * SR))) / SR

    def wave(t, h):
        return np.sin(2 * np.pi * h * t)

    def air(t, a, b):
        return sound.norm(sound.filt(rng.normal(size=len(t)), [a, b]), -3)

    def fx(f, x, db, pan=0.0, offset=0, fade=0.0006):
        s.add("foley", x, frame=int(f), db=db, pan=pan, fade=fade, offset=offset)

    def cloth(f, d, db, pan=0.0, lo=260, hi=3400):
        t = time(d)
        fx(f, (air(t, lo, hi) + 0.3 * air(t, 2200, 6800)) * np.sin(np.pi * t / d) ** 2, db, pan)

    def click(f, h, db, pan=0.0, decay=70, offset=0):
        t = time(0.09)
        x = (0.7 * wave(t, h) + 0.45 * wave(t, h * 1.71) + 0.3 * wave(t, h * 2.9) + 0.4 * air(t, 2500, 11000))
        fx(f, x * np.exp(-decay * t), db, pan, offset)

    def knock(f, h, db, pan=0.0, decay=38, offset=0):
        t = time(0.2)
        body = wave(t, h * (1 + 0.5 * np.exp(-60 * t))) + 0.55 * wave(t, 2.13 * h) + 0.3 * air(t, 300, 1600)
        fx(f, body * np.exp(-decay * t), db, pan, offset)

    def shake(f, db, wet=0.0, pan=0.0):
        t = time(0.11)
        x = air(t, 500, 4200) * np.exp(-34 * t) + 0.6 * wave(t, 180) * np.exp(-50 * t)
        if wet:
            x = x + wet * air(t, 150, 900) * np.sin(np.pi * t / 0.11)
        fx(f, x, db, pan)

    # ---------------------------------------------------------------- atmosphere
    room_end = m["street"]
    t = time((room_end - LOOP_IN) / 30)
    s.add("atmosphere", air(t, 70, 320) + 0.12 * air(t, 900, 2600), frame=LOOP_IN, db=-52, fade=0.25)
    t = time((room_end - m["door"]) / 30)
    s.add("atmosphere", air(t, 120, 900) + 0.2 * wave(t, 100), frame=m["door"], db=-55, pan=-0.1, fade=0.4)
    t = time((frames - room_end) / 30)
    swell = 0.8 + 0.2 * np.sin(2 * np.pi * t / 6.5)
    s.add("atmosphere", (air(t, 45, 380) + 0.2 * air(t, 600, 2400)) * swell, frame=room_end, db=-46, fade=0.05)
    # A car somewhere a street away, then a door.
    t = time(3.2)
    far = air(t, 90, 700) * np.sin(np.pi * t / 3.2) ** 3
    s.add("atmosphere", far, frame=room_end + 12, db=-50, pan=0.35, fade=0.3)
    knock(room_end + 140, 95, -55, -0.4, 30)

    # ---------------------------------------------------------------- the aerobics loop (laptop)
    shut = m["shut"]
    beat = 60 / 128
    t = time((shut - LOOP_IN) / 30)
    loop = np.zeros_like(t)
    n_beats = int(t[-1] / beat) + 2
    bass_notes = [36, 36, 48, 36, 34, 34, 46, 34, 32, 32, 44, 32, 34, 34, 46, 34]
    stab_chords = [(60, 63, 67), (58, 62, 65), (56, 60, 63), (58, 62, 65)]
    for i in range(n_beats):
        on = i * beat
        a = int(on * SR)
        if a >= len(t):
            break
        seg = t[a:a + int(0.5 * SR)] - on
        k = len(seg)
        # Kick on every beat, clap on two and four, open hat off the beat.
        kick = np.sin(2 * np.pi * (55 * seg + 95 / 30 * (1 - np.exp(-30 * seg)))) * np.exp(-14 * seg)
        loop[a:a + k] += 0.9 * kick
        if i % 2 == 1:
            loop[a:a + k] += 0.5 * sound.filt(rng.normal(size=k), [1100, 5200]) * np.exp(-26 * seg)
        h = a + int(beat / 2 * SR)
        if h < len(t):
            hs = t[h:h + int(0.12 * SR)] - t[h]
            loop[h:h + len(hs)] += 0.28 * sound.filt(rng.normal(size=len(hs)), [6000, 11000]) * np.exp(-40 * hs)
        # Bass in eighths.
        for half in (0, 1):
            b0 = a + int(half * beat / 2 * SR)
            if b0 >= len(t):
                continue
            note = bass_notes[(2 * i + half) % 16]
            f0 = 440 * 2 ** ((note - 69) / 12)
            bs = t[b0:b0 + int(beat / 2 * SR)] - t[b0]
            saw = sum(np.sin(2 * np.pi * f0 * j * bs) / j for j in range(1, 7))
            loop[b0:b0 + len(bs)] += 0.42 * saw * np.exp(-6 * bs)
        # A brassy stab on the "and" of one every bar.
        if i % 4 == 0:
            c0 = a + int(beat / 2 * SR)
            if c0 < len(t):
                cs = t[c0:c0 + int(0.22 * SR)] - t[c0]
                chord = stab_chords[(i // 4) % 4]
                stab = sum(np.sin(2 * np.pi * 440 * 2 ** ((p - 69) / 12) * j * cs) / j for p in chord for j in (1, 2, 3))
                loop[c0:c0 + len(cs)] += 0.16 * stab * np.exp(-11 * cs)
    loop = laptop(loop)
    # Duck under speech in the room; a little less once Gus is in.
    env = np.ones(len(loop))
    for e in s.events:
        if e["start"] >= shut:
            continue
        g = 0.62 if e["speaker"] not in LAPTOP else 0.85
        a = max(0, (e["start"] - LOOP_IN) * SPF - 2400)
        b = min(len(env), (e["end"] - LOOP_IN) * SPF + 4800)
        if a < b:
            env[a:b] = np.minimum(env[a:b], g)
    env[(m["door"] - LOOP_IN) * SPF:] *= 0.72
    env = np.convolve(env, np.ones(1200) / 1200, mode="same")
    s.add("music", loop * env, frame=LOOP_IN, db=-30.5, pan=0.0, fade=0.004)

    # ---------------------------------------------------------------- the spy pulse
    start, stop = m["street"], m["reach"] + 8
    t = time((stop - start) / 30)
    pulse = np.zeros_like(t)
    eighth = 60 / 100 / 2
    motif = [52, 0, 55, 0, 58, 59, 0, 0, 52, 0, 55, 0, 50, 0, 0, 0]
    for i in range(int(t[-1] / eighth) + 1):
        a = int(i * eighth * SR)
        seg = t[a:a + int(eighth * SR)] - t[a]
        f0 = 41.2 if (i // 8) % 2 == 0 else 43.65
        pulse[a:a + len(seg)] += (np.sin(2 * np.pi * f0 * seg) + 0.4 * np.sin(4 * np.pi * f0 * seg)) * np.exp(-7 * seg)
        note = motif[i % 16]
        if note:
            h = 440 * 2 ** ((note - 69) / 12)
            pluck = (np.sin(2 * np.pi * h * seg) + 0.3 * np.sin(4 * np.pi * h * seg)) * np.exp(-16 * seg)
            pulse[a:a + len(seg)] += 0.22 * pluck
        if i % 4 == 2:
            pulse[a:a + len(seg)] += 0.12 * sound.filt(rng.normal(size=len(seg)), [2500, 7000]) * np.exp(-60 * seg)
    s.add("music", pulse, frame=start, db=-33.5, pan=0.0, fade=0.05)

    # ---------------------------------------------------------------- Foley, bedroom
    cloth(st("agent") + 8, 1.4, -47, 0.05)                 # the tux takes the strain on the way down
    cloth(st("burn") + 18, 0.6, -45, 0.05)
    # The rip from the laptop, then the push-up stops.
    t = time(0.95)
    rip = air(t, 700, 6500) * (0.4 + 0.6 * (rng.random(len(t)) < 0.35)) * np.minimum(1, t / 0.05) * np.exp(-1.2 * t)
    fx(en("layers") + 4, laptop(rip), -31, 0.0, fade=0.004)
    cloth(en("layers") + 14, 0.5, -46, 0.05)
    cloth(m["kneel"] + 2, 0.45, -42, 0.05)                    # down on one knee
    knock(m["kneel"] + 9, 70, -46, 0.05, 30)
    cloth(m["pocket"] - 2, 0.5, -40, 0.12, 400, 4200)         # into the trouser pocket
    click(m["out"], 1900, -46, 0.1, 90)                       # the bottle out
    click(m["flick"], 3100, -36, 0.06, 120)                   # flick of the cap
    for f in (m["tip"] + 4, m["tip"] + 8, m["soft"]):
        shake(f, -42, 0.0, 0.04)                              # nothing
    for f in (m["hard"] - 8, m["hard"] - 4, m["hard"], m["hard"] + 4):
        shake(f, -36, 0.4, 0.04)                              # harder
    t = time(0.3)
    splut = (air(t, 140, 1300) * (rng.random(len(t)) < 0.5) + 0.7 * air(t, 900, 5000)) * np.exp(-11 * t)
    fx(m["squirt"], splut, -32, 0.03)                         # one wet splutter
    t = time(0.12)
    fx(m["squirt"] + 2, air(t, 120, 900) * np.exp(-30 * t), -38, 0.0)   # the dollop lands
    knock(m["place"], 150, -40, -0.12, 45)                    # the bottle down on the carpet
    # The door, Gus's steps, Marv on his feet.
    click(m["door"] - 3, 1400, -40, -0.22, 60)
    t = time(0.55)
    creak = wave(t, 310 + 40 * np.sin(9 * t)) * air(t, 200, 2400) * np.sin(np.pi * t / 0.55)
    fx(m["door"], creak, -44, -0.22)
    knock(m["door"] + 16, 88, -42, -0.25, 26)
    for i, f in enumerate(range(st("song") - 2, m["stop"] + 1, 15)):
        hall = f < st("song") + 28
        knock(f, 120 if hall else 80, -43 if hall else -48, -0.18, 34 if hall else 22)
    cloth(m["spring"] - 2, 0.42, -35, 0.04, 300, 5200)        # springs up, hand behind him
    knock(m["spring"] + 8, 75, -42, 0.04, 26)
    cloth(m["phone"] - 9, 0.4, -42, -0.15, 400, 4000)         # the phone from his pocket
    knock(m["toe"] + 9, 210, -44, 0.03, 60)                   # the shoe on the lid
    knock(shut, 330, -31, 0.0, 55)                            # the lid shuts
    click(shut, 2300, -38, 0.0, 85)

    # ---------------------------------------------------------------- Foley, the car
    cloth(m["jacket"], 0.45, -39, 0.12, 350, 4800)            # into the jacket
    cloth(m["gun"] - 1, 0.28, -36, 0.12, 900, 7000)           # out of the holster
    cloth(m["gun"] + 8, 0.5, -44, 0.08)                       # leaning to the dash
    knock(m["clack"], 260, -26, 0.0, 30)                      # a solid clack
    click(m["clack"], 1700, -33, 0.0, 75)
    cloth(m["back"] - 8, 0.45, -40, 0.12, 350, 4800)          # back into the jacket
    click(m["bottle"], 1900, -45, 0.1, 90)
    click(m["pflick"], 3100, -36, 0.08, 120)                  # flick of the cap
    shake(m["pshake"], -40, 0.2, 0.1)                         # one shake over the palm
