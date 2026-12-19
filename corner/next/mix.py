"""Hard Boiled • 'Transfer'. All times come from the locked performances and the board."""

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

import blocking
import marv_pistol
import sound
import story
from sound import filt, norm, rate, spf

GAIN = 0.0
FIRST = 64  # four full frames of additional AAC guard
TAU = 2 * np.pi


def levels(event):
    line = event["id"]
    level = {"control": -14.2, "off": -19.8, "parked": -18.7, "signoff": -20.0}
    return dict(db=level.get(line, -17.35), pan={"M": .045, "G": -.055, "D": 0}[event["speaker"]]
                if line != "control" else 0)


def process(event, x):
    x = sound.speech(x)
    if event["speaker"] == "D":
        # A small ceiling horn with a bit of grit. Zero phase keeps the consonants in sync.
        horn = butter(2, [300, 3900], "bandpass", fs=rate, output="sos")
        x = sosfiltfilt(horn, np.tanh(1.6 * sosfiltfilt(horn, x)))
    return x


def reflection(session, event, x):
    if event["id"] == "control":
        return
    k = blocking.plan(session.events)
    offsets = {"bus": (531, 998, 1491), "curb": (1871, 3156), "car": (357, 613)}
    place = k.place[event["start"]]
    for i, delay in enumerate(offsets[place]):
        level = (-45 if place == "curb" else -41) - 4 * i
        session.add("atmosphere", filt(x, [250, 3400]), line=event["id"], offset=delay,
                    db=level, pan=(-1)**i * .42, fade=.003)


def clock(seconds):
    return np.arange(round(rate * seconds)) / rate


def wave(t, hz):
    return np.sin(TAU * t * hz)


def sweep(hz):
    return np.sin(TAU / rate * np.cumsum(hz))


def noise(rng, t, lo, hi):
    return norm(filt(rng.standard_normal(len(t)), [lo, hi]), 0)


def knock(rng, base, decay, top=3900):
    t = clock(4 * decay)
    body = sweep(base * (1 + .40 * np.exp(-t * 170))) + .48 * wave(t, 2.13 * base)
    return (body + .64 * noise(rng, t, base, top) * np.exp(-t * 3 / decay)) * np.exp(-t / decay)


def rustle(rng, seconds, lo, hi):
    t = clock(seconds)
    fold = np.interp(t, np.arange(0, seconds, .013), rng.uniform(.05, 1, len(np.arange(0, seconds, .013))))
    return noise(rng, t, lo, hi) * fold**2 * np.sin(np.pi * t / seconds)


def gas_spans(k):
    return [(k.gas[0], k.gas[0] + 10), (k.gas[1], k.click)]


def vinyl(i, frames):
    # Uneven, descending pulses. The second loses pressure right up to the relay cut.
    rng = np.random.default_rng(1880 + i)
    t = clock(frames / 30)
    u = t / (frames / 30)
    jitter = np.interp(u, np.linspace(0, 1, 40), rng.normal(0, .083, 40))
    hz = ((124 - 47*u) if not i else (87 - 28*u + 6*np.sin(9*u))) * (1 + jitter)
    phase = TAU * np.cumsum(hz) / rate
    flutter = np.tanh(3.6 * (np.sin(phase) + .39 * np.sin(2*phase + .5)))
    air = noise(rng, t, 130, 1100) * (.20 + .13 * np.sin(phase))
    x = filt(flutter + air, [72, 820 if not i else 560])
    return x * (1 - .52*u) * (.86 + .14*np.cos(25*u + .4)) * (1 if i else (1-u)**.35)


def gas_level(i):
    return (-32.0, -33.5)[i]


def transport(session, k, rng):
    def bed(a, motor, db, pan=0):
        session.add("atmosphere", motor, frame=a, db=db, pan=pan, fade=.055)

    for a, b in ((FIRST, k.bus_end), (k.bus_end, k.car_start), (k.pull, k.car_start), (k.car_start, k.n)):
        t = clock((b - a) / 30)
        if a == FIRST:
            run = np.interp(a + 30*t, np.arange(k.n), k.bus_speed) / story.BUS_SPEED
            hz = 42 + 41*run + 1.1*wave(t, .35)
            motor, road = -38, -41
        elif a == k.bus_end:
            hz = 41 + .84*wave(t, 1.38) + .5*wave(t, .46)
            motor, road = -42, -45
        elif a == k.pull:
            hz = 54 + 74*np.minimum(1, t/1.8)
            motor, road = -34, -41
        else:
            hz = 94 + 2.1*wave(t, .43) + 1.7*wave(t, .21)
            motor, road = -39, -39
        phase = TAU * np.cumsum(hz) / rate
        x = np.sin(phase) + .5*np.sin(2*phase) + .26*np.sin(3*phase) + .12*np.sin(5*phase)
        bed(a, x * (1 + .10*wave(t, 6.7)), motor)
        for pan in (-.53, .53):
            hiss = noise(rng, t, 145, 730) + .21*noise(rng, t, 900, 3600)
            bed(a, hiss * (1 + .15*wave(t, .87 + .2*pan)), road - 4, pan)
    for f, pan in ((749, -.45), (756, -.42), (835, .32), (1070, -.5), (1076, -.48), (1186, .3)):
        t = clock(.13)
        bird = sweep(2950 + 585*wave(t, 5.6) + rng.uniform(-300, 300)) * np.sin(np.pi*t/.13)**2
        session.add("atmosphere", bird, frame=f, db=-49, pan=pan)


def bus_cues(add, k, rng):
    for f in (111, 190, 362, 474, 535, 649, 682):
        t = clock(.19)
        x = sweep(386 + 65*wave(t, 5.5)) + .5 * noise(rng, t, 420, 1350)
        add(f, x * np.sin(np.pi*t/.19)**2, -47, rng.uniform(-.4, .4))
    add(k.bite, knock(rng, 318, .03), -38)
    for f in (k.bite+4, k.bite+16, k.bite+27, k.bite+33):
        add(f, rustle(rng, .095, 550, 2550), -40)
    for f in (k.beats["offer"]["start"], k.take-6, k.take, k.tucked-6):
        add(f, rustle(rng, .31, 640, 6100), -39, -.25)
    for i, (a, b) in enumerate(gas_spans(k)):
        add(a, vinyl(i, b-a), gas_level(i), -.21, .009)
    add(k.click, knock(rng, 745, .021), -26)
    add(k.click+1, knock(rng, 1260, .012), -33)
    stop = k.line["off"]["end"] + 2
    add(k.click, noise(rng, clock((stop - k.click)/30), 600, 5200), -45)
    add(stop, knock(rng, 685, .015), -33)
    t = clock(1.13)
    add(k.stop-19, noise(rng, t, 480, 5700) * np.exp(-t*2.1), -34, .21, .045)
    add(k.stop, knock(rng, 71, .087), -32)
    t = clock(.56)
    add(k.doors, (noise(rng, t, 200, 1780) + .7*sweep(268+49*wave(t, 1.7))), -36, -.32, .04)
    for f in (k.doors, k.doors+15, k.doors+17):
        add(f, knock(rng, 146, .054), -32, -.32)


def curb_cues(add, k, rng):
    for f in range(k.bus_end, k.pull):
        if story.hazard(f) != story.hazard(f-1):
            add(f, knock(rng, 1050 if story.hazard(f) else 740, .013), -43, .32)
    t = clock(.62)
    add(k.beats["breathe"]["peak"]-13, noise(rng, t, 420, 2150)*np.sin(np.pi*t/.62), -36, .18)
    for f in (k.beats["step"]["peak"]+19, k.beats["step"]["peak"]+32, k.beats["go"]["peak"]):
        add(f, knock(rng, 132, .044), -36)
        add(f-1, rustle(rng, .13, 300, 2900), -42)
    add(k.dip-6, rustle(rng, .49, 560, 5900), -35)
    add(k.beats["draw"]["peak"]-7, rustle(rng, .25, 340, 2100), -38)
    add(k.release-4, rustle(rng, .20, 130, 1050), -35)
    hz, cue = wavfile.read(marv_pistol.SOUND)
    assert hz == rate and cue.shape == (marv_pistol.FRAMES * spf, 2)
    add(k.pistol, cue.astype(float)/32768, -23.7, 0, 1/rate)
    add(k.flash+1, rustle(rng, .22, 950, 7700), -32)
    add(k.flash+4, knock(rng, 383, .028), -31)
    add(k.beats["empty"]["peak"]-8, rustle(rng, .28, 400, 2200), -39)
    from staging import crumb_lands
    for i in range(3):
        add(crumb_lands(k, i), knock(rng, (934, 760, 1230)[i], .019), -36-i, .18)
    for f, pan in ((k.pull-2, -.32), (k.pull+3, .32)):
        add(f, knock(rng, 79, .089), -28, pan)
        add(f+1, knock(rng, 368, .026), -32, pan)


def car_cues(add, k, rng):
    t = clock(.32)
    add(k.beats["sniff"]["peak"]-4, noise(rng, t, 900, 3350)*np.sin(np.pi*t/.32)**1.7, -33, -.20)
    add(k.fetch-5, rustle(rng, .28, 380, 2600), -38, -.18)
    add(k.crack, knock(rng, 276, .034), -26, -.18)
    for j in (0, 1, 3):
        add(k.crack+j, knock(rng, 1740+200*j, .011, 9000), -27-3*j, -.20)
    for j in (9, 14, 23, 31):
        add(k.beats["peel"]["peak"]+j, rustle(rng, .083, 1600, 7600), -41, -.25)


def transfer(session, k, rng):
    """A muted five-note line on the bus. Same rhythm turns into a major-sixth vamp in the car."""
    def note(f, x, db, pan=0):
        session.add("music", x[:(end-f)*spf], frame=f, db=db, pan=pan, fade=.002)

    def string(f, midi, length, db, pan=0):
        t = clock(length)
        hz = 440 * 2**((midi-69)/12)
        part = sum(wave(t, hz*h*(1+.00028*h))*np.exp(-t*(2.3+h**1.2)/length)/h for h in range(1, 6))
        note(f, part, db, pan)

    end = k.click
    for i, f in enumerate(range(FIRST, end, 8)):
        j = i % 16
        note(f, knock(rng, 1230 if j%4 == 0 else 813, .019), -44 if j%2 else -41, (-1)**j*.26)
        if j in (0, 3, 6, 10, 14):
            string(f, {0:38, 3:45, 6:50, 10:41, 14:39}[j], .34, -37 if j else -34)
        if j in (6, 10):
            string(f, (65 if j == 6 else 64), .25, -44, .3)
    end = k.crack
    for i, f in enumerate(range(k.pull+6, end, 8)):
        j = i % 16
        if j in (0, 3, 6, 10, 14):
            string(f, {0:38, 3:45, 6:50, 10:42, 14:47}[j], .38, -32)
        if j in (2, 7, 12):
            for h in ((62, 66, 71) if j != 7 else (61, 64, 69)):
                string(f, h, .23, -40, .19)
        if j % 4 == 0:
            note(f, knock(rng, 90, .049), -35)
        t = clock(.085)
        note(f, noise(rng, t, 4200, 11300)*np.exp(-t*32), -42 if j%2 else -47, -.31)


def design(session):
    k = blocking.plan(session.events)
    rng = np.random.default_rng(1818)

    def add(f, x, level, pan=0, fade=.001):
        session.add("foley", x, frame=f, db=level, pan=pan, fade=fade)

    transport(session, k, rng)
    bus_cues(add, k, rng)
    curb_cues(add, k, rng)
    car_cues(add, k, rng)
    transfer(session, k, rng)
