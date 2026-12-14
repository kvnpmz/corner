"""Part 9 direct Foley. Timing is in seconds from frame zero at the production clock."""

import numpy as np
from sound import add, filt, rate


# The pitches selected for the original terrace glasses are independent of
# the random sequence for cloth, leather and paper.
GLASS = [
    (2.48, 1592.8387335885645), (8.85, 1214.0651777692287),
    (14.70, 1438.8344458702643), (23.82, 1396.195595153624),
    (31.62, 1593.9955118927737), (38.40, 1345.0995381657597),
    (43.30, 1353.2721884847015), (48.68, 1492.4251161791894),
    (55.74, 1250.2332898683642),
]

# Each move has a first contact and sometimes a small release. The veil is
# lighter than the suiting. Times follow the movement inside the original cue.
CLOTH = [
    # cue, first contact, release offset, level, pan, upper band
    (2.82, .080, .071, -43, .24, 3900),
    (4.02, .038, .000, -45, .24, 2400),
    (9.77, .104, .095, -43, .24, 5200),
    (11.30, .118, .033, -45, .24, 4900),
    (16.87, .069, .000, -47, .24, 2600),
    (25.17, .121, .087, -46, .24, 4800),
    (29.60, .136, .043, -45, .24, 3100),
    (30.41, .065, .000, -44, .24, 2500),
    (34.20, .060, .091, -44, .24, 2750),
    (36.60, .119, .000, -47, .24, 3400),
    (37.70, .044, .078, -44, .24, 3050),
    (41.10, .070, .000, -47, .24, 2400),
    (44.66, .092, .105, -41, .24, 2850),
    (45.18, .016, .044, -44, .24, 2450),
    (49.18, .102, .000, -46, .24, 2900),
    (51.49, .080, .098, -43, .24, 3400),
    (55.14, .083, .000, -47, .24, 2450),
]

# Local buckles of the wrapper under the fingers, in milliseconds. Each
# change of grip has its own rhythm and pressure.
PAPER = [
    (1.62, -41, (12, 37, 87, 95)),
    (6.98, -43, (4, 19, 134)),
    (31.14, -38, (9, 27, 39, 98, 174)),
    (33.95, -41, (7, 60, 76, 85)),
    (34.45, -37, (0, 16, 48, 54, 104, 189)),
    (34.90, -40, (5, 19, 35, 151)),
    (35.17, -38, (12, 39, 102, 139, 148)),
    (35.63, -42, (3, 37, 91)),
    (44.36, -39, (10, 25, 67, 76, 158)),
    (52.83, -43, (5, 21, 75)),
]


def render(samples):
    fx = np.zeros((samples, 2), dtype=np.float64)
    rng = np.random.default_rng(900917)

    def strike(at, hz, level, pan, duration):
        # Preserve both door bodies and latches, heel impacts and glass tones.
        t = np.arange(round(duration * rate)) / rate
        hit = sum(
            np.sin(np.pi * 2 * hz * scale * t) * np.exp(-t / duration * damping)
            for scale, damping in [(1, 5), (1.64, 8), (2.8, 12)]
        )
        add(fx, hit, at, level, pan, .0015)

    def contact(at, level, pan, band, decay, attack):
        # A small local impulse excites the material. Decay and attack are in ms.
        length = round((attack + 6 * decay) * rate / 1000)
        t = np.arange(length) * 1000 / rate
        surface = filt(rng.standard_normal(length), band)
        tap = surface * (-np.expm1(-t / attack)) * np.exp(-t / decay)
        add(fx, tap, at, level, pan, .00045)

    for at, pan in [(.14, .26), (.73, -.43)]:
        strike(at, 87, -20, pan, .34)
        strike(at + .033, 421, -32, pan, .106)
        contact(at - .013, -29, pan, [430, 3500], 4.5, .55)
        contact(at + .017, -34, pan, [860, 5200], 2.1, .18)
        contact(at + .002, -36, pan, [100, 370], 15, 1.2)

    for j in range(13):
        for offset, pan in [(0, -.32), (.17, .24)]:
            at = .86 + .52 * j + offset
            strike(at, 164 + pan * 110, -31 - j % 2 * 3, pan, .105)
            # Leather heel on stone, followed by the ball of the foot settling.
            weight = rng.uniform(-1.6, 1.4) - (j % 2) * 1.3
            contact(at - .003, -37 + weight, pan, [700, 4250], rng.uniform(3, 5), .30)
            contact(at + rng.uniform(.067, .097), -42 + weight, pan,
                    [325, 1660], rng.uniform(4, 7), .65)

    for at, first, release, level, pan, high in CLOTH:
        # Brief folds catching against another surface, with a softer let-go.
        contact(at + first, level, pan, [680, high], rng.uniform(6, 11), rng.uniform(2, 4))
        if release:
            contact(at + first + release, level - rng.uniform(3, 6), pan,
                    [830, high * 1.1], rng.uniform(3, 6), 1.5)

    for at, level, folds in PAPER:
        pan = -.24 if at < 44 else .32
        for j, ms in enumerate(folds):
            contact(at + ms / 1000, level - (rng.uniform(2, 8) if j else 0), pan,
                    [rng.uniform(1050, 1700), rng.uniform(5200, 8500)],
                    rng.uniform(1.4, 3.5), .22)
        contact(at + .004, level - 5, pan, [530, 2450], 6.7, .92)

    for at, hz in GLASS:
        strike(at, hz, -43, .59, .47)
    return fx.astype("f")
