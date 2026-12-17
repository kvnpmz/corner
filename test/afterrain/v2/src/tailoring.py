"""Neckline and continuous jacket. Measurements below are in shoulder-local mm."""

from functools import lru_cache

from model import A, col, data, mix, np, pi

# Loop below the angle of the jaw, behind each ear and across the nape.
EDGE = A(
    [
        787,
        2958,
        2959,
        3075,
        3074,
        2960,
        3528,
        3174,
        3173,
        2938,
        2939,
        2924,
        2925,
        2976,
        2982,
        2988,
        2994,
        3000,
        3006,
        3179,
        3158,
        843,
        1008,
        1029,
        837,
        831,
        825,
        819,
        813,
        807,
        750,
        749,
        764,
        763,
        1023,
        1024,
        1380,
        788,
        914,
        915,
        786,
        785,
    ]
)
N = len(EDGE)
PHI = np.radians(
    [0, 10, 20, 30, 40, 50, 60, 68, 75, 82, 90, 98, 106, 114, 122, 130, 138, 146, 154, 163, 171, 180]
)
ANGLE = np.r_[PHI, -PHI[-2:0:-1]]
sn, cs = np.sin(ANGLE), np.cos(ANGLE)


def neckband(i):
    # The knit rises behind the neck and curves down across the sternum.
    w, drop, depth = [(72, 0, 0), (76, -1.5, 3), (79, 2, 6), (82, 26, 8), (84, 40, 10)][i]
    opening = np.maximum(cs, 0.0) ** 3.4
    x = -5 + w * sn + 1.8 * np.sin(3 * ANGLE)
    y = 84 - 24 * cs - 6 * np.maximum(cs, 0) ** 2
    y -= drop * (0.12 + 0.88 * opening)
    y += 1.4 * np.sin(3 * ANGLE + 0.37) + 1.8 * sn
    z = 51 + (82 + depth) * cs - 0.056 * drop
    return np.stack([x, y, z], axis=1)


@lru_cache(maxsize=1)
def trim():
    # Flood from the old clavicle cut up to EDGE. Leave the original
    # facial polygons and the per-corner UVs exactly as they were.
    d = np.load(data / "renzo.npz")
    f = d["faces"]
    stop = np.isin(np.arange(len(d["base"])), EDGE)
    below = np.zeros_like(stop)
    below[801] = True
    while True:
        n = below.sum()
        below[f[below[f].any(axis=1)]] = True
        below[stop] = False
        if below.sum() == n:
            break
    keep = ~below[f].any(axis=1)
    assert keep.sum() == 4094, "Unexpected head topology at the base of the neck"
    return keep


def join(u, v):
    return np.array([u, np.roll(u, -1), np.roll(v, -1), v]).T


def throat(m, d, p, S, R):
    keep = trim()
    a = (p[EDGE] @ m.rot.T + (m.pos - S)) @ R * 1000
    bottom = neckband(0)
    # Separate the turn of the skull from the turn at the collarbones.
    # A little of the arc stays in the throat. Most of the lateral flare
    # occurs near the clavicles. Both ends are constrained in 3D.
    start = a + np.stack([-3 * sn, -21 + 5 * cs, -13 - 2 * cs], 1)
    end = bottom + np.stack([-18 * sn, 13 + 6 * cs * cs, 15 - 7 * cs], 1)
    bands = np.linspace(0, 1, 8)[1:]
    indices = EDGE
    faces, points, colors, tags = [d["faces"][keep]], [p], [d["base"] * 1000], [np.ones(len(p))]
    texcoords = [d["uv"][keep] * [1, -1] + [0, 1]]
    for i, u in enumerate(bands):
        neck = (
            (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * start + 3 * u * u * (1 - u) * end + u**3 * bottom
        )
        ridge = np.exp(-(((abs(ANGLE) - 1.62 + 0.991 * u) / 0.247) ** 2))
        detail = np.sin(pi * u) * (0.82 * np.cos(5 * ANGLE) + 3.5 * ridge)
        neck += detail[:, None] * np.stack([sn, sn * 0, cs], 1)
        pts = ((neck * 0.001 @ R.T) + (S - m.pos)) @ np.linalg.inv(m.rot.T)
        points.append(pts)
        colors.append(
            mix(d["base"][EDGE] * 1000, np.stack([70 * sn, -183 + sn * 0, 69 * cs - 21], 1), u)
        )
        tags.append(np.full(N, 1 + 0.4 * u))
        more = len(p) + i * N + np.arange(N)
        faces.append(join(indices, more)[:, ::-1])
        texcoords.append(np.zeros((N, 4, 2)))
        indices = more
    m.mesh(
        np.concatenate(points),
        np.concatenate(faces),
        np.concatenate(texcoords),
        np.concatenate(colors),
        "head",
        0.85,
        np.concatenate(tags),
    )


def knit(m):
    profiles = A([neckband(i) for i in range(5)]) * 0.001
    tones = A([0.54, 0.97, 1.04, 0.80, 0.67])[:, None] * col("312d39")
    m.rings(profiles, tones, "rib", 0.67, 4, tile=(2.82, 0.57))
