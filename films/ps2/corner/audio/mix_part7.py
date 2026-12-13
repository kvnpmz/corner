from sound import *

S = rate
p = json.load(open("part7/performance.json"))
N = json.load(open("part7/shots.json"))["frames"] * spf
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
    if k == "yeah":
        # Retain Jean's pitch. Ease back the low resonances on the single vowel.
        x = filt(x, 110, "highpass") + 0.125 * filt(x, [1150, 3200])
    a = shapes(x)
    for pos, shape in {
        "shout": [(0.23, 3), (0.82, 3)],
        "food": [(0.13, 0), (0.31, 0), (0.49, 0), (0.63, 2)],
        "slept": [(0.38, 2), (0.56, 0), (0.85, 2)],
        "fit": [(0.07, 2), (0.71, 3)],
        "met": [(0.42, 0), (0.69, 0)],
        "no": [(0.2, 2)],
        "shop": [(0.48, 0)],
        "both": [(0.63, 2)],
        "effort": [(0.51, 3), (0.65, 0)],
        "change": [(0.08, 2), (0.68, 3)],
        "did": [(0.15, 2), (0.51, 3)],
    }.get(k, []):
        weight = np.exp(-(((np.arange(len(a)) - pos * len(a)) / 1.7) ** 2))
        if shape == 0:
            a[:, 0] *= 1 - weight
        else:
            a[:, shape] = np.maximum(weight, a[:, shape])
    if k == "shout":
        a[:, 0] = np.clip(a[:, 0] * 1.44, 0, 1)
        x = np.tanh(1.38 * x + 0.31 * filt(x, [1100, 4100]))
        for delay, level in ((0.042, -26), (0.084, -30), (0.125, -34)):
            add(room, filt(x, [250, 4300]), T(k) + delay, level, 0.21)
    act[w][r["start"] : r["end"]] = a
    if w == "D" or k == "again":
        x = filt(x, [315, 4510]) + 0.14 * filt(x, [720, 1760])
        x = np.tanh(x * 2.7) + 0.091 * np.roll(x, 353)
    add(
        vo,
        x,
        T(k),
        -18
        + dict(
            shout=4.5,
            hello=-1,
            again=-0.5,
            hell=0.65,
            video=-1.6,
            help=-0.8,
            two=-1,
            effort=-1,
            yeah=-0.4,
        ).get(k, 0),
        {"G": 0.065, "M": -0.065, "D": -0.018}[w],
        0.004,
    )
dump("part7/articulation.json", {k: v.round(5).tolist() for k, v in act.items()})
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
# A bell wakes Marv. His landing gets the same weight as the door.
clink(T("shout", -20), 1290, -29, 0.34)
clink(T("shout", -15), 1900, -33, 0.25)
swish(T("shout", -16), 0.43, -27, -0.18)
# End the call. Two short disconnect tones, the pillow and the phone on wood.
swish(T("food", -191), 0.276, -35)
beep(T("food", -176), 647, 0.064, -31)
beep(T("food", -173), 441, 0.059, -32)
swish(T("food", -168), 0.46, -27, 0.12)
thud(T("food", -156), -21)
clink(T("food", -154), 383, -36, 0.098, 0.33)
swish(T("food", -152), 0.34, -34, 0.24)
x = u(0.42)
add(
    fx,
    (0.6 * np.sin(2 * np.pi * (92 * x + 41 * x * x)) + hiss(0.42, [240, 1000]))
    * np.sin(np.pi * x / 0.42) ** 2,
    T("food", -155),
    -34,
    0.1,
)
# Place the paw and settling cues before the clock. Keep the synthesis
# order so the seeded noises in the rest of the mix stay unchanged.
cuts = {s["id"]: s["start"] for s in json.load(open("part7/shots.json"))["shots"]}
clock_in = cuts["hours"]
cat_in = clock_in - 34
for j in [9, 20, 31, 41, 49]:
    t = (clock_in + j) / fps
    swish(t, 0.049, -38, 0.18, [840, 3600])
    clink(t, 814 if j < 49 else 1235, -41 if j < 49 else -34, 0.145, 0.14)
swish((clock_in + 5) / fps, 2.1, -43, -0.17, [140, 720])
for i in [2, 7, 12, 17]:
    swish((cat_in + i) / fps, 0.114, -39 + i * 0.31, -0.12, [340, 2100])
swish((cat_in + 16) / fps, 0.32, -34, -0.2, [230, 1480])
swish(T("food", -38), 0.37, -33, -0.25)
swish(T("food", -34), 0.235, -31, 0.19, [480, 2030])
x = u(0.69)
growl = np.sin(2 * np.pi * (64 * x + 17 * x * x + 0.45 * np.sin(28 * x))) + 0.53 * hiss(0.69, [72, 290])
add(fx, growl * (0.52 + 0.4 * np.sin(8 * x) ** 2) * np.sin(np.pi * x / 0.69), T("food", -51), -28, -0.1)
swish(T("food", -40), 0.4, -36)
beep(T("food", -14), 986, 0.083, -30)
for tone in (440, 480):
    beep(T("food", -11), tone, 0.24, -34)
beep(T("slept", 37), 629, 0.09, -36)
c = T("done", -42)
entry = T("ring", -27)
motor(T("done", -69), 0.91, -29)
swish(T("done", -66), 0.72, -32, -0.17, [100, 1400])
for t in [T("done", -57), T("done", -49)]:
    for hz in (377, 466, 586):
        beep(t, hz, 0.153, -34)
thud(c - 0.018, -25, 0.2)
# Incoming ring on the road, then Marv's thumb taps speaker.
for i, hz in enumerate([699, 881, 1048, 699, 881, 1048]):
    clink(T("done", -34) + 0.134 * i, hz, -32, 0.236, 0.17)
beep(T("done", -6), 732, 0.066, -34)
swish(T("done", -8), 0.24, -38)
# Car radio. Preserve stereo, soften the speech band and ride the music under words.
sr, radio = wavfile.read("audio/music/neon_drive_bed.wav")
assert sr == S and radio.shape[1] == 2
radio = radio.astype(float)
radio = radio[7 * S : 7 * S + round((entry - c) * S)]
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
motor(c - 0.35, entry - c + 0.35, -36)
swish(c - 0.22, 0.48, -28, 0, [65, 840])
thud(c, -27, 0.2)
swish(T("done", 1), T("hell", -10) - T("done", 1), -45, 0.108, [890, 3700])
for i in np.arange(c + 1, entry - 1, 3.5):
    swish(i, 1.52, -40, -0.32, [280, 1211])
    swish(i + 0.49, 0.97, -41, 0.33, [190, 732])
for j in range(4):
    clink(T("shop", 3) + j * 0.34, 556 if j % 2 else 752, -36, 0.084)
for i in range(2):
    clink(entry + 0.065 * i, 1290 + 310 * i, -25 - 3 * i, 0.87, 0.226)
add(room, hiss(end - entry, [115, 496]), entry, -49, -0.21)
for j in [-27, 21, 77, 110]:
    t = T("ring", j)
    swish(t, 0.49, -31, 0.245)
    for i in range(3):
        clink(t + i * 0.069, 723 + i * 278, -38, 0.19, 0.2)
swish(T("help", -24), 0.49, -41, 0.05, [610, 2044])
swish(T("shirts", -77), 0.59, -26, 0.2)
for j in range(8):
    clink(T("shirts", -76) + j * 0.054, 1400 + rng.normal() * 122, -37, 0.167, -0.2 + 0.047 * j)
swish(T("shirts", -61), 0.66, -29, -0.12)
swish(T("did", 17), 0.37, -36)


def chord(t, notes, db, d):
    for j, n in enumerate(notes):
        x = u(d)
        f = 440 * 2 ** ((n - 69) / 12)
        y = np.sin(2 * np.pi * f * x + 1.47 * np.sin(4 * np.pi * f * x) * np.exp(-6 * x)) * np.exp(
            -3.5 * x / d
        )
        add(music, y, t + j * 0.016, db, 0.21 - 0.08 * j, 0.012)


for i in range(6):
    chord(entry + 0.265 + 1.01 * i, [[46, 56, 60, 65], [43, 53, 59, 62]][i % 2], -46, 1.45)
for j, notes in [
    (-99, [70, 74]),
    (-86, [72, 75]),
    (-60, [48, 55, 64, 70, 74]),
    (-24, [41, 53, 57, 64, 67]),
    (24, [41, 57, 60, 67, 74]),
]:
    chord(T("shirts", j) if j < 0 else T("did", j), notes, -39 if j < -72 else -34, 1.08)
for delay, g in [(670, 0.077), (1016, 0.05), (1811, 0.036), (2447, 0.018)]:
    room[delay:] += (vo[:-delay, ::-1] + fx[:-delay, ::-1]) * g
master(
    "audio/part7",
    {k: v.astype("f") for k, v in dict(dialogue=vo, atmos=room, foley=fx, music=music).items()},
    1.45,
)
