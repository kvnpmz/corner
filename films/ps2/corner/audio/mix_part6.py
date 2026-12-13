from sound import *

S = rate
p = json.load(open("part6/performance.json"))
N = json.load(open("part6/shots.json"))["frames"] * spf
marks = {r["id"]: r["start"] for r in p}


def T(k, off=0):
    return (marks[k] + off) / fps


vo, room, fx, music = [np.zeros((N, 2)) for i in range(4)]
rng = np.random.default_rng(7711)
act = {k: np.zeros((N // spf, 4)) for k in cast}
for r in p:
    k = r["id"]
    w = r["speaker"]
    x = speech(wav(r["path"]))
    assert len(x) == r["samples"]
    a = shapes(x)
    for pos, shape in {
        "bed": [(0.07, 2), (0.4, 3)],
        "who": [(0.48, 2)],
        "alone": [(0.25, 2), (0.65, 2)],
        "no": [(0.02, 0), (0.35, 2), (0.81, 3)],
        "please": [(0.15, 0), (0.53, 3)],
        "private": [(0.46, 0), (0.59, 3)],
        "know": [(0.72, 2)],
        "knew": [(0.82, 0), (0.95, 3)],
        "its": [(0.16, 3)],
    }.get(k, []):
        weight = np.exp(-(((np.arange(len(a)) - pos * len(a)) / 1.7) ** 2))
        if shape == 0:
            a[:, 0] *= 1 - weight
        else:
            a[:, shape] = np.maximum(weight, a[:, shape])
    act[w][r["start"] : r["end"]] = a
    if w == "D":
        x = filt(x, [315, 4510]) + 0.14 * filt(x, [720, 1760])
        x = np.tanh(x * 2.7) + 0.091 * np.roll(x, 353)
    add(
        vo,
        x,
        T(k),
        -18
        + dict(here=-1.6, first=-1.5, years=-1, please=-1.2, there=-1, gus=1, jesus=1, knew=-1, know=0.8).get(
            k, 0
        ),
        {"G": 0.065, "M": -0.065, "D": -0.018}[w],
        0.004,
    )
dump("part6/articulation.json", {k: v.round(5).tolist() for k, v in act.items()})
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


for t in [0]:
    add(room, hiss(end, [120, 900]), t, -50, -0.24)
    add(room, hiss(end, [80, 590]), t, -47, 0.16)
    add(room, hiss(end, [2350, 5800]), t, -62, 0.18)
for t in np.arange(0.8, end - 2, 2.87):
    j = rng.uniform(-0.6, 0.6)
    if T("please") < t < T("jesus") or t > T("seat", 59):
        continue
    clink(t, rng.uniform(680, 1820), rng.uniform(-51, -45), 0.27, j)
    clink(t + rng.uniform(0.066, 0.34), rng.uniform(490, 1330), -49, 0.19, j)
    add(room, hiss(0.86, [890, 5400]), t + 0.27, -52, j, 0.33)
for t in [2.3, 10.14, 20.26, 32.8, 39.4]:
    x = u(2.65)
    add(room, hiss(2.65, [120, 490]) + 0.04 * np.sin(650 * x - 39 * x * x), t, -43, -0.39, 1.24)
for t, d, pn in [(0.035, 0.38, -0.08), (T("first", -19), 0.68, 0.07), (T("please", 25), 0.33, 0.1)]:
    x = u(d)
    add(fx, hiss(d, [288, 1800]) + 0.09 * np.sin(4150 * x + 1600 * x * x + np.sin(52 * x)), t, -34, pn, 0.11)
clink(0.396, 1670, -26, 0.31)
clink(0.478, 891, -34, 0.19)
clink(T("call", -10), 1100, -32, 0.33)
clink(T("call", -7), 1951, -38, 0.26)
for t in [T("here", -4), T("soft", -7), T("please", 52), T("gus", 6), T("knew", -62)]:
    add(fx, hiss(0.48, [370, 3620]), t, -41, 0.07, 0.196)
add(fx, hiss(0.66, [670, 2540]), T("bed", -27), -38, -0.2, 0.3)
x = u(1.24)
slow = 2 * np.pi * (13 * x + 8 * x**2 + 0.132 * np.sin(5 * x) + 0.021 * np.sin(78 * x))
rattle = 0.45 + 0.18 * np.cos(slow) + 0.275 * np.sin(2 * slow + 0.63)
pitch = 2 * np.pi * (92 * x + 25 * x * x + 1.26 * np.sin(5 * x)) + 0.43 * np.sin(2 * slow)
hum = np.sin(pitch) + 0.37 * np.sin(2 * pitch) + 0.27 * np.sin(4 * pitch) + 0.165 * np.sin(8 * pitch)
rasp = (rattle * hiss(1.24, [280, 1990]) + 0.104 * hum * rattle + 0.025 * hum) * np.exp(
    -(((x - 0.69) / 0.382) ** 2)
)
add(fx, rasp, T("please", 64), -26, -0.09, 0.12)
add(fx, hiss(0.58, [490, 2250]), T("gus", -22), -39, -0.12, 0.233)
v = json.load(open("part6/foley.json"))["smack"]
assert digest(v["path"]) == v["sha256"]
add(fx, wav(v["path"])[:10800], T("knew", -27), -25, 0.06, 0.049)
x = u(0.128)
z = (
    np.sin(2 * np.pi * (740 * x - 6550 * x * x))
    + 0.66 * hiss(0.128, [410, 2130])
    + 0.32 * np.sin(2 * np.pi * (1030 * x - 3800 * x * x))
)
add(fx, z * np.exp(-63 * x), T("knew", -20), -20.6, -0.03, 0.0009)
add(fx, hiss(0.137, [1080, 3700]), T("knew", -20) + 0.013, -34, -0.04, 0.044)
clink(end - 0.674, 1290, -23, 0.66, -0.12)
clink(end - 0.657, 2053, -30, 0.46, -0.12)
for i in range(12):
    t = i * 2.47
    chord = [[53, 57, 60, 64, 67], [50, 57, 60, 65, 69], [43, 53, 59, 64, 69], [48, 55, 59, 62, 64]][i % 4]
    for j, note in enumerate(chord):
        x = u(2.29)
        f = 440 * 2 ** ((note - 69) / 12)
        y = np.sin(2 * np.pi * f * x + 1.6 * np.sin(4 * np.pi * f * x) * np.exp(-4 * x)) * np.exp(-2.45 * x)
        add(music, y, t + 0.013 * j, -43, 0.23, 0.029)
    for j in range(4):
        x = u(0.326)
        add(music, hiss(0.326, [3410, 7000]) * np.exp(-13 * x), t + 0.6175 * j, -52, -0.25, 0.012)
        if j in [0, 2]:
            add(
                music,
                np.sin(2 * np.pi * 440 * 2 ** ((chord[0] - 81 + j * 3.5) / 12) * x) * np.exp(-6 * x),
                t + 0.6175 * j,
                -45,
                0.05,
                0.022,
            )
music *= np.clip((T("please", 48) - np.arange(N) / S) / 0.77, 0, 1)[:, None]
for delay, g in [(670, 0.077), (1016, 0.05), (1811, 0.036), (2447, 0.018)]:
    room[delay:] += (vo[:-delay, ::-1] + fx[:-delay, ::-1]) * g
master("audio/part6", dict(dialogue=vo, atmos=room, foley=fx, music=music), 1.4)
