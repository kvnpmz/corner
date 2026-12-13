from sound import *

S = rate
p = json.load(open("part8/performance.json"))
N = json.load(open("part8/shots.json"))["frames"] * spf
marks = {r["id"]: r["start"] for r in p}


def T(k, off=0):
    return (marks[k] + off) / fps


vo, room, fx, music = [np.zeros((N, 2)) for i in range(4)]
rng = np.random.default_rng(7711)
act = {k: np.zeros((N // spf, 4)) for k in "MG"}
for r in p:
    k = r["id"]
    w = r["speaker"]
    x = speech(wav(r["path"]))
    assert len(x) == r["samples"]
    a = shapes(x)
    for pos, shape in {
        "wait": [(0.11, 3), (0.42, 3)],
        "what": [(0.11, 2)],
        "three": [(0.018, 0)],
        "buns": [(0.39, 0)],
        "frame": [(0.61, 0)],
        "grandma": [(0.31, 0)],
        "burger": [(0.38, 0)],
        "cab": [(0.92, 0)],
    }.get(k, []):
        weight = np.exp(-(((np.arange(len(a)) - pos * len(a)) / 1.7) ** 2))
        if shape == 0:
            a[:, 0] *= 1 - weight
        else:
            a[:, shape] = np.maximum(weight, a[:, shape])
    if k == "wait":
        # Close the lips on the m of mister, then open for the short i.
        a[:, 0] = np.clip(a[:, 0] * 1.24, 0, 1)
        a[4:6, 0] *= [0.28, 0.0]
        a[4:6, 1:] *= 0.13
        x = np.tanh(1.13 * x + 0.12 * filt(x, [1100, 4100]))
        for delay, level in ((0.042, -32), (0.084, -36), (0.125, -40)):
            tail = filt(x, [250, 4300])[:round(rate * (0.655 - delay))]
            add(room, tail, T(k) + delay, level, 0.21)
    act[w][r["start"] : r["end"]] = a
    add(
        vo,
        x,
        T(k),
        -18 + dict(wait=-0.2, what=1.6, there=-1.4, grandma=-0.65, yeah=-0.75, cab=0.3).get(k, 0),
        0.074 if w == "G" else -0.074,
        0.003,
    )
dump("part8/articulation.json", {k: v.round(5).tolist() for k, v in act.items()})
end = N / S


def u(d):
    return np.arange(round(d * S)) / S


def hiss(d, band):
    return filt(rng.normal(size=round(d * S)), band)


def clink(t, hz, level, d=0.35, pan=0.2):
    x = u(d)
    y = sum(
        np.sin(2 * np.pi * x * hz * f) * a * np.exp(-x / d * dec)
        for f, a, dec in [(1, 1, 5), (2.27, 0.53, 8), (3.71, 0.34, 15), (4.4, 0.21, 20)]
    )
    add(fx, y + 0.24 * hiss(d, [1200, 8000]) * np.exp(-x * 205), t, level, pan, 0.001)


def swish(t, d=0.38, level=-34, pan=0, band=(420, 3680)):
    x = u(d)
    add(fx, hiss(d, band) * np.sin(np.pi * x / d) ** 2 * (0.82 + 0.17 * np.sin(x * 45)), t, level, pan)


def thud(t, level=-24, pan=0):
    x = u(0.25)
    add(
        fx,
        (np.sin(2 * np.pi * (114 * x - 163 * x * x)) + 0.54 * hiss(0.25, [90, 880])) * np.exp(-x * 20),
        t,
        level,
        pan,
        0.001,
    )


def motor(t, d, level):
    x = u(d)
    a = 2 * np.pi * (55 * x - 10 * np.cos(1.12 * x) - 1.8 * np.sin(2.4 * x))
    add(
        room,
        np.sin(a) + 0.32 * np.sin(2 * a) + 0.25 * np.sin(3 * a) + 1.52 * hiss(d, [46, 164]),
        t,
        level,
        0.068,
        0.23,
    )
    add(room, hiss(d, [180, 930]), t, level - 4, -0.19, 0.25)


def beep(t, f, d, level):
    x = u(d)
    add(fx, np.sin(2 * np.pi * x * f) + 0.27 * np.sin(4 * np.pi * x * f), t, level, 0, 0.014)


add(room, hiss(end, [90, 800]), 0, -53, 0.12)
c = 0
entry = end
motor(0, end, -39)
for pan in (-0.49, 0.49):
    add(room, hiss(end, [185, 1550]), 0, -48, pan)
# PA mic noise, car radio and traffic outside the window
roll = T("receipt", -70)
arr = T("back", -321)
add(room, hiss(roll, [940, 6400]), 0, -46, 0.47)
swish(0.012, 0.35, -30, -0.23)
swish(0.21, 0.21, -34, 0.18)
for t in [T("three", 1), T("double", 5), roll - 0.07]:
    swish(t, 0.16, -35, 0.32, [840, 5400])
beep(roll, 976, 0.119, -32)
beep(roll + 0.107, 1304, 0.093, -33)
for t in [roll, arr]:
    d = 2.32 if t == roll else 1.58
    x = u(d)
    rev = 2 * np.pi * (70 * x + 19 * x**2 - 9 * x**3)
    add(room, np.sin(rev) + 0.41 * np.sin(2 * rev) + 1.24 * hiss(d, [92, 680]), t, -30, 0.06, 0.36)
    swish(t + 0.2, d, -32, -0.16, [370, 2020])
    thud(t + d, -36)
for t in np.arange(roll + 0.1, roll + 2.6, 0.72):
    clink(t, 764, -36, 0.066)
    clink(t + 0.32, 513, -38, 0.064)
for t in (4, 14, 26, arr - 0.86):
    swish(t, 2.3, -34 if t > arr - 1 else -42, 0.45, [90, 1130])
motor(arr - 0.96, 1.77, -32)
for t in [T("back", -271), end - 0.37]:
    swish(t, 0.31, -29, 0.36, [360, 3130])
    clink(t + 0.27, 533, -30, 0.119, 0.33)
    thud(t + 0.29, -31, 0.33)
beep(T("back", -249), 1398, 0.104, -30)


def paper(t, d, level, pan, freq):
    h = hiss(d, [freq, 9100])
    x = u(d)
    env = sum(
        rng.uniform(0.12, 1.0) * np.exp(-abs(x - rng.uniform(0.01, d - 0.01)) / rng.uniform(0.001, 0.022))
        for _ in range(int(55 * d))
    )
    add(fx, h * env, t, level, pan)


for off, d, db, pan in [
    (-193, 0.39, -33, 0.4),
    (-174, 0.3, -30, 0.31),
    (-158, 0.47, -31, 0.1),
    (-140, 0.55, -31, -0.17),
    (-120, 0.27, -34, -0.28),
    (-108, 0.26, -33, -0.29),
    (-91, 0.38, -35, -0.31),
    (-65, 0.31, -34, -0.27),
    (-50, 0.21, -36, -0.32),
    (-34, 0.26, -33, 0.35),
    (-16, 0.4, -34, 0.22),
]:
    paper(T("back", off - 33 if off <= -80 else off), d, db, pan, 700 if off < -115 else 1650)
thud(T("back", -154), -34, -0.31)
for k, off in [
    ("wait", 3),
    ("buns", -13),
    ("grandma", -20),
    ("back", -194),
    ("back", -43),
    ("suit", -11),
    ("cab", -11),
]:
    swish(T(k, off), 0.33, -36, 0.1, [470, 2400])
paper(T("burger", 12), 0.46, -36, 0.24, 1370)
paper(T("car", -4), 0.39, -37, 0.16, 950)
# Car radio. Preserve stereo, soften the speech band and ride the music under words.
sr, radio = wavfile.read("audio/music/neon_drive_bed.wav")
assert sr == S and radio.shape[1] == 2
radio = radio.astype(float)
radio = radio[:N]
assert len(radio) == N
radio = filt(radio, 64, "highpass")
radio = radio - 0.37 * filt(radio, [840, 3980])
mask = np.zeros(len(radio))
for r in p:
    a, b = int((T(r["id"]) - c) * S), int((T(r["id"]) - c) * S) + r["samples"]
    if b > 0 and a < len(mask):
        mask[max(0, a - 3000) : b + 5400] = 1
gain = np.interp(np.arange(len(mask)), np.arange(0, len(mask), 480), gaussian_filter1d(mask[::480], 11))
radio = norm(radio, -27.6) * 10 ** (-7.6 * gain[:, None] / 20)
radio *= (
    np.clip(np.arange(len(radio)) / (S * 0.065), 0, 1)[:, None]
    * np.clip(np.arange(len(radio))[::-1] / (S * 0.22), 0, 1)[:, None]
)
music[round(c * S) : round(c * S) + len(radio)] += radio
for delay, g in [(670, 0.077), (1016, 0.05), (1811, 0.036), (2447, 0.018)]:
    room[delay:] += (vo[:-delay, ::-1] + fx[:-delay, ::-1]) * g
master(
    "audio/part8",
    {k: v.astype("f") for k, v in dict(dialogue=vo, atmos=room, foley=fx, music=music).items()},
    2.0,
)
