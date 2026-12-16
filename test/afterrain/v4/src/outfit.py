"""Work trousers and leather deck boots attached to MakeHuman legs."""

from model import A, X, Y, col, mix, norm, np, pi
from motion import SIDES


def lower(m, a):
    P, R = a["P"], a["R"]
    # Seat panel reaches across both hips. The upper edge is tucked under
    # the coat in both standing and sitting poses.
    with m.at(P["root"], R["root"]):
        m.lathe(
            [0, 0, 0.056],
            [
                (-0.097, 0.093, 0.069),
                (-0.035, 0.176, 0.125),
                (0.054, 0.177, 0.125),
                (0.145, 0.157, 0.102),
            ],
            "353544",
            "twill",
            12,
            0.58,
            8,
            tile=(2.6, 0.65),
            power=0.83,
        )
    theta = np.arange(10) * 2 * pi / 10
    for s, side in SIDES:
        hip, knee, ankle = [P[n + "." + side] for n in ("upperleg01", "lowerleg01", "foot")]
        U, L = norm(hip - knee), norm(knee - ankle)
        belt = hip + R["root"] @ [-0.026 * s, 0.071, 0.003]
        rings, shade = [], []
        for c, axis, w, d, value in [
            (ankle + 0.005 * Y, Y, 0.071, 0.079, 0.56),
            (ankle + 0.033 * Y, Y, 0.077, 0.081, 0.98),
            (mix(ankle, knee, 0.54), L, 0.073, 0.082, 0.93),
            (mix(ankle, knee, 0.88), L, 0.072, 0.077, 0.83),
            (knee, norm(U + L), 0.076, 0.091, 1.04),
            (mix(knee, hip, 0.22), U, 0.085, 0.097, 0.96),
            (mix(knee, hip, 0.69), U, 0.096, 0.109, 1.05),
            (hip - 0.014 * s * X, norm(U + Y), 0.103, 0.121, 0.81),
            (belt, Y, 0.087, 0.104, 0.55),
        ]:
            x = norm(X - axis * axis[0])
            z = np.cross(x, axis)
            q = c + np.outer(w * np.sin(theta), x) + np.outer(d * np.cos(theta), z)
            q += np.outer(0.006 * np.cos(theta * 3 + len(rings)), axis)
            rings.append(q)
            shade.extend(
                value * (0.91 + 0.1 * np.cos(theta) - 0.13 * np.cos(2 * theta + 0.47 * len(rings)))
            )
        m.rings(A(rings), A(shade)[:, None] * col("424454"), "twill", 0.62, 8, tile=(1.9, 3.8))
        with m.at(ankle, R["foot." + side]):
            boot(m, theta, s)


def boot(m, theta, s):
    # The lower two rows form a slab sole. Offset the toe box in front
    # of the ankle and darken the welt below the russet leather upper.
    x, z = np.sin(theta), np.cos(theta)
    z = np.sign(z) * abs(z) ** 0.68
    x = np.sign(x) * abs(x) ** 0.76
    rows, colors = [], []
    for y, h, w, d, offset, base in [
        (-0.092, 0, 0, 0, 0.067, "211b23"),
        (-0.092, 0, 0.061, 0.142, 0.067, "201d26"),
        (-0.068, 0, 0.062, 0.141, 0.067, "41302c"),
        (-0.061, 0, 0.060, 0.139, 0.067, "805139"),
        (-0.03, -0.013, 0.057, 0.133, 0.067, "663d2e"),
        (0.007, -0.021, 0.053, 0.085, 0.019, "55322a"),
        (0.053, 0, 0.045, 0.056, -0.004, "3d2929"),
        (0.053, 0, 0, 0, 0, "32212a"),
    ]:
        rows.append(
            np.stack([w * (x * (1 + 0.14 * z) - s * 0.05 * z), y + h * z, d * z + offset], axis=1)
        )
        colors.extend(col(base) * (0.89 + 0.17 * z + 0.07 * x)[:, None])
    m.rings(A(rows), A(colors), "elm", 0.39, 8, tile=(0.4, 0.28))
