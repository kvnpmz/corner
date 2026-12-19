"""Claire in garnet satin with a high twist, Nell in teal with a dark bob."""

import numpy as np
from model import A, ease, mix, norm
from ensemble import gus, men, formal, figure
from ensemble.men import build as build, pose as pose
from ensemble.bones import SIDES

DESIGN = dict(head=gus.DESIGN["head"])


def paint(key):
    import paint as series

    men.shared()
    painter = men.wear(key, formal.DUTY)
    men.LIBRARY[key + "paint"] = gus.portrait(painter)
    men.LIBRARY[key + "head"] = gus.headmap(np.random.default_rng(men.SEED[key]))
    men.LIBRARY[key + "locks"] = gus.locks(painter) * (
        [0.48, 0.26, 0.26] if key == "C" else [0.18, 0.14, 0.22]
    )
    men.PLAIN["eye" + key] = np.asarray(series.eyes("D")).copy()
    return dict(
        eye="eye" + key,
        bind=dict(portrait=key + "paint", cloth=key + "weave", skin="flesh", key=key + "key"),
    )


def shape(p, x, y, z, brow):
    p[:, 0] *= 1 - 0.235 * ease((-y - 0.03) / 0.065) * ease((z + 0.035) / 0.085)
    p[:, 2] -= 0.008 * ease((z - 0.093) / 0.023) * np.exp(-(((y + 0.037) / 0.019) ** 2))
    p[:, 1] += 0.009 * ease((-y - 0.076) / 0.041) + 0.004 * np.exp(-(((y - 0.021) / 0.015) ** 2))
    p[:, 1] += 0.002 * brow * np.exp(-(((x + 0.03) / 0.025) ** 2))


def bob(p, x, y, z, brow):
    shape(p, x, y, z, brow)
    p[:, 0] *= 1 + 0.08 * ease((-y - 0.008) / 0.06)
    p[:, 1] *= 1 - 0.018 * ease((-y - 0.01) / 0.07)


def cast(key, materials):
    maps = dict(
        gus.DESIGN["maps"], head=key + "head", hair=key + "locks", coat=key + "front", legs=key + "weave"
    )
    design = dict(
        gus.DESIGN,
        maps=maps,
        fit=shape if key == "C" else bob,
        face=11,
        hand="b26f54" if key == "C" else "844530",
    )
    design["hair"] = dict(
        gus.HAIR,
        locks=gus.HAIR["locks"][5:],
        sweep=None,
        rings=[
            (87, 50, 102, 0),
            (87, 72, 103, 0),
            (76, 97, 94, -4),
            (55, 120, 73, -9),
            (32, 131, 41, -8),
            (0, 136, 0, -5),
        ],
    )
    return men.cut(key, materials, design, gus.CROWN, 1.0)


def dress(m, man, p):
    claire = man.key == "C"
    locks = man.key + "locks"
    silk = "b52a44" if claire else "188987"
    hem = "641431" if claire else "0d4f60"
    with m.at(p["H"], p["R"]["head"]):
        if claire:
            m.ball([0, 0.105, -0.102], [0.078, 0.073, 0.073], "c88473", locks, 12, 0.8, 3)
            m.tube(
                [[-0.06, 0.117, -0.062], [0, 0.157, -0.043], [0.061, 0.12, -0.068]],
                0.007,
                "dba65e",
                "metal",
                7,
                0.6,
                8,
            )
        for i in [-1, 1]:
            for h in range(3):
                m.tube(
                    [
                        [-0.023, 0.103 + h * 0.011, 0.055],
                        [0.024 * i, 0.09 + h * 0.012, 0.085],
                        [0.061 * i, 0.072 + h * 0.011, 0.078],
                        [0.082 * i, 0.048 + h * 0.01, 0.046],
                        [0.085 * i, 0.041 + h * 0.006, -0.02],
                        [0.063 * i, 0.054, -0.09],
                    ],
                    [0.008, 0.012, 0.014, 0.01, 0.012, 0.001],
                    "f9d4c7" if h == 1 else "bb998a",
                    locks,
                    5,
                    0.46,
                    3,
                    cap=False,
                )
            if not claire:
                m.ball([0.056 * i, -0.04, -0.067], [0.062, 0.145, 0.082], "d9bac3", locks, 10, 0.77, 3)
            m.tube(
                [
                    [0.029 * i, 0.12, 0.064],
                    [0.063 * i, 0.096, 0.073],
                    [0.079 * i, 0.055, 0.064],
                    [0.078 * i, 0.011, 0.061],
                    [0.073 * i, -0.041, 0.064],
                    [0.081 * i, -0.108, 0.042],
                ],
                [0.015, 0.02, 0.017, 0.012, 0.008, 0.001]
                if claire
                else [0.03, 0.035, 0.03, 0.03, 0.031, 0.02],
                "dbb094",
                locks,
                7,
                0.64,
                3,
            )
            m.tube(
                [
                    [0.032 * i, 0.122, 0.05],
                    [0.069 * i, 0.101, 0.063],
                    [0.089 * i, 0.078, 0.034],
                    [0.086 * i, 0.029, 0.028],
                    [0.079 * i, -0.044, 0.048],
                ],
                [0.018, 0.021, 0.017, 0.008, 0.001],
                "d79a87",
                locks,
                7,
                0.51,
                3,
            )
            m.tube(
                [[0.085 * i, -0.042, 0.02], [0.087 * i, -0.082, 0.026]], 0.002, "f6b448", "metal", 5, 0.6, 8
            )
            m.ball([0.087 * i, -0.084, 0.025], [0.007, 0.012, 0.007], "fff1bc", "metal", 6, 0.6, 8)
    S, C, P = p["S"], p["C"], p["P"]
    with m.at(S, C):
        lip = figure.neckband(0) * 0.001
        bell = A([1.45, 0.54, 1.26]) * lip + [0, -0.009, -0.008]
        m.rings(A([bell, lip]), silk, "cloth", 0.7, 8)
        m.tube(np.vstack((lip, lip[:1])), 0.004, "e2b270", "metal", 5, 0.4, 8, cap=False)
        m.ball([0, -0.009, 0.169], [0.009, 0.014, 0.007], "ffe7a4", "metal", 8, 0.52, 8)
    a = np.arange(20) * np.pi / 10

    def hoop(o, r, w, h):
        return o + np.stack([w * np.sin(a), a * 0, h * np.cos(a)], 1) @ r.T

    hip = P["root"] + p["R"]["root"] @ [0, 0.02, 0.044]
    waist = mix(hip, S, 0.43) + C @ [0, 0, 0.015]
    band = hoop(waist, C, 0.148, 0.117)
    chest = [
        band,
        hoop(S + C @ [0, -0.19, 0.03], C, 0.152, 0.11),
        hoop(S + C @ [0, -0.096, 0.061], C, 0.178, 0.101),
        hoop(S + C @ [0, 0.006, 0.042], C, 0.179, 0.108),
        hoop(S + C @ [0, 0.045, 0.045], C, 0.168, 0.1),
        hoop(S + C @ [0, 0.054, 0.048], C, 0.086, 0.069),
        hoop(S + C @ [0, 0.035, 0.052], C, 0.05, 0.04),
    ]
    m.rings(A(chest), silk, "cloth", 0.77, 8, (1.65, 1.32))
    m.rings(A([band - C[:, 1] * 0.024, band + C[:, 1] * 0.01]) + (band - waist) * 0.06, hem, "rib", 0.7, 8)
    R = p["R"]["root"]
    knees = []
    feet = []
    for s, side in SIDES:
        sh, el, w, k, foot = [
            P[j + "." + side] for j in ("upperarm01", "lowerarm01", "wrist", "lowerleg01", "foot")
        ]
        m.tube(
            [sh - 0.044 * s * C[:, 0], sh, mix(sh, el, 0.34), el, mix(el, w, 0.45), w],
            [0.062, 0.067, 0.055, 0.044, 0.042, 0.031],
            silk,
            "cloth",
            9,
            0.76,
            8,
        )
        m.tube([mix(el, w, 0.933), mix(el, w, 0.96)], 0.034, "e7aa56", "metal", 8, 0.5, 8)
        knees.append(k)
        feet.append(foot)
        m.tube([k, mix(k, foot, 0.44), foot], [0.062, 0.06, 0.034], "663842", "cloth", 8, 0.7, 8)
        with m.at(foot, p["R"]["foot." + side]):
            m.ball([0, -0.045, 0.055], [0.053, 0.047, 0.121], "241529", "elm", 9, 0.56, 8)
            m.ball([0, -0.013, -0.013], [0.054, 0.048, 0.064], "301626", "elm", 8, 0.56, 8)
    K = np.mean(knees, 0)
    F = np.mean(feet, 0)
    # Bias the satin across the lap and gather the fabric under the supporting arm.
    up = norm(hip - K)
    front = R[:, 2]
    side = R[:, 0]

    def cloth(o, u, r, h):
        z = norm(np.cross(side, u))
        pleat = 1 + 0.046 * np.cos(8 * a + 0.1 * np.sin(p["t"] * 6))
        return o + (pleat * r * np.sin(a))[:, None] * side + (pleat * h * np.cos(a))[:, None] * z

    # The back shin pushes out the lower satin with each stride. Include both
    # stockings in the section before pleating. Keep the seated fold untouched.
    flare = p.get("flare", 0.0)
    span = abs((feet[0] - feet[1]) @ front) * flare
    bottom = cloth(mix(K, F, 0.58), K - F, 0.26 + 0.04 * flare, 0.18 + 0.285 * span + 0.039 * flare)
    skirt = [
        bottom,
        cloth(mix(K, F, 0.45), K - F, 0.25 + 0.04 * flare, 0.18 + 0.285 * span + 0.048 * flare),
        cloth(K, up + norm(K - F), 0.23 + 0.038 * flare, 0.158 + 0.226 * span + 0.04 * flare),
        cloth(mix(hip, K, 0.62), up, 0.22 + 0.022 * flare, 0.131 + 0.047 * flare),
        cloth(mix(hip, K, 0.27), up, 0.214, 0.144),
        hoop(hip, R, 0.207, 0.156),
        hoop(mix(hip, waist, 0.55), C, 0.179, 0.133),
        band,
    ]
    m.rings(A(skirt), silk, "cloth", 0.58, 8, (3, 3))
    m.rings(A([bottom, bottom + norm(K - F) * 0.016]), hem, "rib", 0.5, 8)
