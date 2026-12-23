"""T, the personal trainer. Seen only in Gus's phone photo and as a silhouette behind a sheer curtain.

Same painted pipeline as Gus: his head, his portrait at full strength on the shared face tag, an
unblurred head map. The deep tan is painted into the maps themselves. A slick black quiff, a big
white grin, a tight lime tank top over bare arms and a whistle on a cord.
"""
import numpy as np
from model import A, mix, norm
from ensemble import gus, men
from ensemble.men import build, pose  # noqa: F401  (registry operations)
from ensemble.bones import SIDES

KEY = "T"
men.SEED[KEY] = 2511
LIME, STRAP, SKIN = "b8e23a", "93c12a", "8f5534"
TANNED = np.array([1.42, 1.12, 0.86])
# Gus's cap with the front combed far higher and further forward.
LIFT = {1: (4, 4), 2: (13, 13), 3: (22, 23), 4: (14, 15)}


def quiff(p, a):
    front = np.maximum(np.cos(a), 0.0) ** 1.4
    for ring, (lift, push) in LIFT.items():
        p[ring + 2, :, 1] += lift * front
        p[ring + 2, :, 2] += push * front
    return p


HAIR = dict(gus.HAIR, sweep=quiff, lock_shade=(1.25, 0.8), breeze=0.0)
DESIGN = dict(
    gus.DESIGN,
    maps=dict(gus.DESIGN["maps"], head="Thead", hair="Tlocks", coat="Tfront", legs="Tweave"),
    hair=HAIR,
    hand=SKIN,
)


def paint(key):
    """Gus's painting pipeline at full strength, tanned in the maps themselves, with brown eyes."""
    import paint as series
    from ensemble import suit

    men.shared()
    painter = men.wear(key, dict(suit.GUS, icing=False))
    rng = np.random.default_rng(men.SEED[key] + 100)
    lib = men.LIBRARY
    lib[key + "paint"] = (gus.portrait(painter) * TANNED).astype("f")
    lib[key + "head"] = (gus.headmap(rng) * TANNED).astype("f")
    # The same strokes in blue-black, with a lifted sheen along them for the slick.
    lum = gus.locks(painter).mean(2, keepdims=True)
    lib[key + "locks"] = (0.035 + 0.30 * lum**1.6 * np.array([0.62, 0.64, 0.80])).astype("f")
    men.PLAIN["eye" + key] = np.asarray(series.eyes("M").convert("RGB")).copy()
    return dict(
        eye="eye" + key,
        bind=dict(portrait=key + "paint", cloth=key + "weave", skin="flesh", key=key + "key"),
    )


def cast(key, materials):
    man = men.cut(key, materials, DESIGN, gus.CROWN, lean=-1.0)
    face = man.d["base"].copy()
    x, y, z = face.T
    # A squarer jaw and a wider mouth for the grin.
    jaw = np.exp(-((y + 0.095) / 0.03) ** 2) * np.clip((np.abs(x) - 0.02) / 0.04, 0, 1)
    face[:, 0] += np.sign(x) * jaw * 0.006
    man.d["base"] = face
    return man


def teeth(m, p):
    """A bright upper row behind the lips, shown by the grin."""
    with m.at(p["H"], p["R"]["head"] * 1.055):
        a = np.linspace(-1, 1, 15)
        for y, r in ((-0.0695, 0.0052), (-0.0785, 0.0042)):
            pts = np.stack([0.026 * a, y + 0.004 * a * a, 0.1 - 0.016 * a * a], 1)
            m.tube(pts, r, "fffcf2", "flat", 6, 0.4, -16)


def dress(m, man, p):
    if p.get("talk", 0) > 0.05 and p.get("smile", 0) > 0.3:
        teeth(m, p)
    S, C, P, R = p["S"], p["C"], p["P"], p["R"]
    a = np.arange(20) * np.pi / 10

    def hoop(o, r, w, h, front=0.0):
        ring = np.stack([w * np.sin(a), a * 0, h * np.cos(a) + front * np.maximum(np.cos(a), 0)], 1)
        return o + ring @ r.T

    # Bare neck and shoulders: a skin yoke from the throat out over the traps.
    with m.at(S, C):
        m.lathe([0, 0, 0], [(0.075, 0.062, 0.056), (0.035, 0.085, 0.07), (0.0, 0.13, 0.085),
                            (-0.035, 0.175, 0.098), (-0.07, 0.185, 0.104)], SKIN, "flesh", 18, 0.8, 5)
    hip = P["root"] + R["root"] @ [0, 0.02, 0.044]
    waist = mix(hip, S, 0.38) + C @ [0, 0, 0.012]
    chest = [
        hoop(waist, C, 0.138, 0.098),
        hoop(S + C @ [0, -0.25, 0.02], C, 0.152, 0.106, 0.01),
        hoop(S + C @ [0, -0.15, 0.035], C, 0.172, 0.112, 0.02),
        hoop(S + C @ [0, -0.085, 0.03], C, 0.168, 0.104, 0.012),
        hoop(S + C @ [0, -0.055, 0.02], C, 0.15, 0.098),
    ]
    m.rings(A(chest), LIME, "cloth", 0.72, 8, (1.3, 1.1))
    for s, side in SIDES:
        sh, el, w = (P[n + "." + side] for n in ("upperarm01", "lowerarm01", "wrist"))
        top = S + C @ [s * 0.15, -0.02, 0.0]
        m.ball(mix(top, sh, 0.55), [0.072, 0.07, 0.072], SKIN, "flesh", 12, 0.7, 5)
        m.tube([top, sh, mix(sh, el, 0.45), el, mix(el, w, 0.5), w],
               [0.062, 0.066, 0.06, 0.046, 0.042, 0.031], SKIN, "flesh", 10, 0.7, 5)
        strap = [S + C @ [s * 0.08, -0.11, 0.105], S + C @ [s * 0.1, -0.02, 0.085],
                 S + C @ [s * 0.105, 0.02, 0.01], S + C @ [s * 0.09, -0.04, -0.085]]
        m.tube(strap, 0.014, STRAP, "cloth", 6, 0.6, 8)
    # Whistle on a white cord.
    cord = [S + C @ [-0.06, 0.04, -0.01], S + C @ [-0.075, 0.0, 0.1],
            S + C @ [-0.03, -0.12, 0.175], S + C @ [0.0, -0.17, 0.185],
            S + C @ [0.03, -0.12, 0.175], S + C @ [0.075, 0.0, 0.1], S + C @ [0.06, 0.04, -0.01]]
    m.tube(cord, 0.003, "f2efe4", "cloth", 5, 0.5, 8)
    with m.at(S + C @ [0.0, -0.19, 0.19], C):
        m.box([0, 0, 0], [0.026, 0.022, 0.016], "d6d9dc", "metal", spec=8)
        m.box([0.018, 0.004, 0], [0.018, 0.01, 0.012], "c3c7cc", "metal", spec=8)
