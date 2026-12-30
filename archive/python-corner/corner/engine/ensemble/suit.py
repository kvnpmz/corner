"""What both men wear after Part 14, painted and cut for the V4 figure.

A suit is three small maps on the study's one-piece coat: a `weave` on the study's cloth chart
(sleeves, back, shoulders, trousers), a painted `front` on the study's chest chart (shirt, big
collar wings, lapels, pocket square, button and, for Marv, dried icing) and a `key` that says
where the front is painted over the weave and how the weave is shaded beside it.  The brush
and fold tone of every map is taken from the study's own painted cloth, and each map goes
through the study's reduction and wash, so the suits sit in the same paint as the study's coat.

The tie, the paper crown, the shirt cuffs and the eyes are small meshes of their own.  The
tie is laid on the coat by casting onto the posed cloth, and the crown is fitted round the
hair it sits on, so neither can cut into what is under it.
"""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

import art
from model import A, cross3, Mesh, Rigid, Y, col, mix, norm, pi, rx, ry
from ensemble import maps
from ensemble.bones import CAST, SIDES
from ensemble.figure import dome, neckband

LUMA = A([0.299, 0.587, 0.114])

MARV = dict(
    kind="pinstripe",
    cloth="1f3b3b",
    stripe="3f6360",
    pane=None,
    lapel=1.14,
    collar="1a3233",
    shirt="c7b38f",
    wing="d9ccb0",
    gold="d9a640",
    button="141f20",
    icing=True,
)
GUS = dict(
    kind="check",
    cloth="502f2e",
    stripe="603b39",
    pane="764945",
    lapel=1.47,
    collar="482729",
    shirt="c7b38f",
    wing="d9ccb0",
    gold="d9a640",
    button="241516",
    icing=False,
)


def cloth_tone(n):
    """Fold and brush tone of the study's painted cloth at n texels, around 1."""
    tone = art.size(maps.read("oil")[633:1248, 634:1249], n) @ LUMA.astype("f")
    return (tone / tone.mean())[:, :, None]


@lru_cache(maxsize=4)
def brush(n=627):
    """Fine brush marks of the study's painted cloth at full size, around 1."""
    tone = np.pad(maps.read("oil")[633:1248, 634:1249] @ LUMA.astype("f"), 6, mode="reflect")[:n, :n]
    fine = tone / gaussian_filter(tone, 5)
    broad = gaussian_filter(tone, 14)
    return (np.clip(fine, 0.8, 1.25) * (1 + 0.55 * (broad / broad.mean() - 1)))[:, :, None]


def weave(look, paint):
    """The suit cloth on the study's cloth chart: thirteen stripes to a sleeve."""
    n = 65
    y, x = np.mgrid[:n, :n]
    cloth = np.ones((n, n, 3)) * col(look["cloth"])
    cloth[x % 5 == 2] = col(look["stripe"])
    if look["pane"]:
        cloth[(x % 13 == 6) | (y % 13 == 6)] = col(look["pane"])
    return cloth * (1 + 0.8 * (cloth_tone(n) - 1)) * paint.wash(n, l=0.086)


class Board:
    """A square painting in chest-chart coordinates: u across, v up, the buttons on u = 0.5."""

    def __init__(self, n=627, fine=3):
        self.n, self.fine = n, fine
        self.colour = np.zeros((n, n, 3))
        self.cover = np.zeros((n, n))
        self.shade = np.ones((n, n))
        v, u = np.mgrid[:n, :n]
        self.u, self.v = (u + 0.5) / n - 0.5, 1 - (v + 0.5) / n

    def shape(self, points):
        """Coverage of a polygon given as (u - 0.5, v) points."""
        k = self.n * self.fine
        im = Image.new("L", (k, k), 0)
        ImageDraw.Draw(im).polygon([((0.5 + du) * k, (1 - v) * k) for du, v in points], fill=255)
        return np.asarray(im.resize((self.n, self.n), Image.BOX), dtype=float) / 255

    def cast(self, a, strength, reach=0.012, soft=5.0):
        """Shadow of a piece on what is already there: the light is high on the wearer's right."""
        d = round(reach * self.n)
        fallen = gaussian_filter(np.roll(a, (d, d // 2), axis=(0, 1)), soft)
        dark = 1 - strength * fallen * (1 - a)
        self.colour *= dark[:, :, None]
        self.shade *= dark

    def lay(self, a, colour, shadow=0.0, **kw):
        if shadow:
            self.cast(a, shadow, **kw)
        self.colour = self.colour * (1 - a[:, :, None]) + a[:, :, None] * colour
        self.cover = np.maximum(self.cover, a)

    def line(self, points, width, strength, cloth=True):
        """A drawn crease: darkens the paint and, with `cloth`, the weave under it."""
        k = self.n * self.fine
        im = Image.new("L", (k, k), 0)
        ImageDraw.Draw(im).line(
            [((0.5 + du) * k, (1 - v) * k) for du, v in points], fill=255, width=max(1, round(width * k))
        )
        a = gaussian_filter(np.asarray(im.resize((self.n, self.n), Image.BOX), dtype=float) / 255, 0.8)
        self.colour *= (1 - strength * a)[:, :, None]
        if cloth:
            self.shade *= 1 - strength * a


def mirror(points, side):
    return [(side * du, v) for du, v in points]


def front(look, paint, rng):
    """The painted chest: colour map and key map (red: painted over the weave, green: weave shade)."""
    b = Board()
    u, v = b.u, b.v
    cloth, shirt, wing = col(look["cloth"]), col(look["shirt"]), col(look["wing"])
    opening = [(0.15, 1.0), (0.08, 0.6), (0.0, 0.215), (-0.08, 0.6), (-0.15, 1.0)]
    b.lay(b.shape(opening), shirt * (0.86 + 0.14 * np.clip((v - 0.2) / 0.6, 0, 1))[:, :, None])
    b.line([(0.012, 0.84), (0.012, 0.22)], 0.004, 0.10, cloth=False)
    b.line([(-0.012, 0.84), (-0.012, 0.22)], 0.004, 0.07, cloth=False)
    for height in (0.64, 0.47, 0.31):
        dot = np.exp(-(((u) / 0.008) ** 2 + ((v - height) / 0.010) ** 2))
        b.colour *= (1 - 0.32 * dot)[:, :, None]
    for side in (1, -1):
        lapel = [
            (0.15, 1.0),
            (0.08, 0.6),
            (0.0, 0.215),
            (0.012, 0.19),
            (0.10, 0.30),
            (0.20, 0.45),
            (0.285, 0.58),
            (0.345, 0.665),
            (0.275, 0.715),
            (0.335, 0.775),
            (0.33, 0.90),
            (0.36, 1.0),
        ]
        a = b.shape(mirror(lapel, side))
        across = (side * u * 0.475 - v * 0.333) / 0.58
        stripe = ((across / 0.048) % 1.0) < 0.2
        paint_ = np.ones_like(b.colour) * cloth * look["lapel"]
        paint_[stripe] = col(look["stripe"]) * look["lapel"]
        if look["pane"]:
            along = (side * u * 0.333 + v * 0.475) / 0.58
            pane = (((across / 0.048 + 0.5) % 2.6) < 0.2) | (((along / 0.048) % 2.6) < 0.2)
            paint_[pane] = col(look["pane"]) * look["lapel"]
        leaf = b.shape(
            mirror(
                [(0.15, 1.0), (0.115, 0.80), (0.275, 0.715), (0.335, 0.775), (0.33, 0.90), (0.36, 1.0)],
                side,
            )
        )
        paint_ = paint_ * (1 - leaf[:, :, None]) + leaf[:, :, None] * col(look["collar"])
        roll = np.exp(-(((side * u - 0.19 * (v - 0.215) - 0.018) / 0.022) ** 2))
        paint_ *= (1 + 0.16 * roll)[:, :, None]
        b.lay(a, paint_, shadow=0.42, reach=0.014, soft=6.0)
        b.line(mirror([(0.115, 0.80), (0.275, 0.715)], side), 0.006, 0.38, cloth=False)
        b.line(
            mirror(
                [
                    (0.012, 0.19),
                    (0.10, 0.30),
                    (0.20, 0.45),
                    (0.285, 0.58),
                    (0.345, 0.665),
                    (0.275, 0.715),
                    (0.335, 0.775),
                    (0.33, 0.90),
                ],
                side,
            ),
            0.004,
            0.25,
        )
        point = [(0.016, 0.835), (0.205, 0.615), (0.19, 1.0), (0.016, 1.0)]
        a = b.shape(mirror(point, side))
        fold = np.exp(-(((side * u - 0.19) / 0.03) ** 2))
        b.lay(
            a,
            wing * (1 - 0.10 * fold - 0.07 * np.clip((0.8 - v) / 0.2, 0, 1))[:, :, None],
            shadow=0.5,
            reach=0.016,
            soft=5.0,
        )
        b.line(mirror([(0.016, 0.835), (0.205, 0.615), (0.19, 0.99)], side), 0.004, 0.16, cloth=False)
    b.line([(0.275, 0.535), (0.385, 0.552)], 0.007, 0.4)
    square = [
        (0.283, 0.538),
        (0.288, 0.605),
        (0.312, 0.568),
        (0.33, 0.622),
        (0.35, 0.574),
        (0.372, 0.607),
        (0.378, 0.552),
    ]
    a = b.shape(square)
    b.lay(
        a,
        col(look["gold"]) * (0.8 + 0.5 * np.clip((v - 0.54) / 0.08, 0, 1))[:, :, None],
        shadow=0.35,
        reach=0.008,
        soft=3.0,
    )
    b.line([(0.312, 0.568), (0.318, 0.545)], 0.003, 0.25, cloth=False)
    b.line([(0.35, 0.574), (0.352, 0.549)], 0.003, 0.25, cloth=False)
    button = np.clip(1.5 - np.hypot((u + 0.006) / 0.021, (v - 0.186) / 0.027) * 1.5, 0, 1)
    b.cast(button, 0.4, reach=0.008, soft=3.0)
    glint = np.exp(-(((u + 0.011) / 0.008) ** 2 + ((v - 0.196) / 0.009) ** 2))
    b.lay(button, col(look["button"]) * (1 + 1.6 * glint)[:, :, None])
    if look["icing"]:
        cream = A([0.95, 0.90, 0.76])
        grain = gaussian_filter(rng.standard_normal(u.shape), 2.2)
        grain /= grain.std()
        smear = np.exp(
            -((((u + 0.185) * 0.82 - (v - 0.585) * 0.57) / 0.052) ** 2)
            - (((u + 0.185) * 0.57 + (v - 0.585) * 0.82) / 0.024) ** 2
        )
        a = np.clip((smear + 0.20 * grain - 0.42) * 6, 0, 1) * b.shape(
            mirror([(0.0, 0.2), (0.5, 0.2), (0.5, 1.0), (0.0, 1.0)], -1)
        )
        b.lay(
            a,
            cream * (0.9 + 0.07 * np.clip(grain, -1.5, 1.5))[:, :, None],
            shadow=0.3,
            reach=0.004,
            soft=1.5,
        )
        chips = [
            (0.205, 0.512, 0.021, 0.014, 25),
            (0.31, 0.712, 0.017, 0.012, -30),
            (-0.305, 0.642, 0.019, 0.013, 12),
            (-0.262, 0.418, 0.017, 0.011, -18),
            (0.232, 0.352, 0.019, 0.012, 40),
            (-0.098, 0.318, 0.015, 0.010, -35),
            (0.142, 0.662, 0.013, 0.010, 8),
            (-0.345, 0.492, 0.014, 0.011, 55),
            (0.086, 0.402, 0.012, 0.009, -10),
            (-0.215, 0.742, 0.015, 0.010, 30),
            (0.395, 0.455, 0.014, 0.010, -22),
            (-0.135, 0.862, 0.012, 0.009, 15),
        ]
        for cu, cv, w, h, turn in chips:
            c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
            jitter = rng.uniform(0.75, 1.2, 4)
            corners = [(-w * jitter[0], -h), (w, -h * jitter[1]), (w * jitter[2], h), (-w, h * jitter[3])]
            a = b.shape([(cu + x * c - y * s, cv + x * s + y * c) for x, y in corners])
            b.lay(a, cream * rng.uniform(0.9, 1.0), shadow=0.34, reach=0.004, soft=1.2)
    marks = brush(b.n)
    colour = art.size((b.colour * (1 + 0.8 * (marks - 1))).astype("f"), 101) * paint.wash(101, l=0.084)
    key = art.size(
        np.dstack([b.cover, b.shade * (1 + 0.5 * (marks[:, :, 0] - 1)), np.ones_like(b.cover)]).astype("f"),
        101,
    )
    return colour, key


def tie(paint):
    """The novelty tie: 105 mm across and 330 mm long, a texel a little over a millimetre."""
    k = 6
    w, h = 96 * k, 288 * k
    im = Image.new("RGB", (w, h), "#1e1627")
    d = ImageDraw.Draw(im)
    for i in range(-h, w + h, 20):
        d.line([(i, 0), (i + h, h)], fill="#291f37", width=5)
    block = Image.new("RGBA", (w * 2, w * 2), (0, 0, 0, 0))
    e = ImageDraw.Draw(block)
    font = ImageFont.truetype(str(CAST / "DejaVuSerif-Bold.ttf"), 118)
    for i, word in enumerate(("NO", "PLANS", "TODAY")):
        e.text(
            (w, w - 150 + 150 * i),
            word,
            font=font,
            anchor="mm",
            fill="#f3e7c1",
            stroke_width=2,
            stroke_fill="#f3e7c1",
        )
    for y, thick in [(-262, 7), (-240, 4), (240, 4), (262, 7)]:
        e.line([(w - 250, w + y), (w + 250, w + y)], fill="#c9a257", width=thick)
    block = block.rotate(9, resample=Image.BICUBIC)
    im.paste(block, (w // 2 - w, round(h * 0.60) - w), block)
    tone = art.size(maps.read("oil")[633:1248, 634:1249], 96, 288) @ LUMA.astype("f")
    tone = (tone / tone.mean())[:, :, None]
    return (
        art.size(np.asarray(im, dtype="f") / 255, 96, 288)
        * (1 + 0.6 * (tone - 1))
        * paint.wash(96, 288, l=0.06)
    )


def paper(paint):
    """Gold paper for the crowns: an embossed zigzag above a red band."""
    k = 8
    n = 64 * k
    im = Image.new("RGB", (n, n), "#eab23c")
    d = ImageDraw.Draw(im)
    for row in range(0, n, 64):
        for x in range(-64, n + 64, 32):
            d.line([(x, row + 64), (x + 32, row), (x + 64, row + 64)], fill="#f7cf62", width=9)
            d.line([(x + 6, row + 64), (x + 38, row), (x + 70, row + 64)], fill="#c98d27", width=5)
    stripe = 19 / 132
    d.rectangle([0, n - round(stripe * n), n, n], fill="#d2262f")
    for y, thick, colour in [
        (stripe, 12, "#ffdf7c"),
        (stripe + 0.02, 5, "#b9791e"),
        (0.018, 12, "#ffdf7c"),
    ]:
        d.line([(0, n - y * n), (n, n - y * n)], fill=colour, width=thick)
    return art.size(np.asarray(im, dtype="f") / 255, 64) * paint.wash(64, l=0.07)


def eyeball(tex, scale=28.0):
    """One painted globe per eye.  The texture is the series eye, laid flat across the gaze
    axis at the series scale and turned with the gaze, under the study's lids."""

    def draw(m, s, gaze, look):
        turn = ry(gaze + 10 * s) @ rx(-look)

        def chart(p):
            q = p @ turn
            return 0.5 + scale * q[:, :2]

        dome(
            m,
            0,
            [0.0169, 0.0146, 0.0154],
            [1, 0.86, 0.84],
            12,
            [22, 43, 66, 104],
            tag=15,
            tex=tex,
            uv=chart,
        )

    return draw


def cast_on(points, surface, faces):
    """Depth of the cloth in front of each (x, y) of the chest frame: the nearest hit along z."""
    a, b, c = surface[faces].transpose(1, 0, 2)
    e1, e2 = (b - a)[:, :2], (c - a)[:, :2]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-12
    out = np.full(len(points), -np.inf)
    dx = points[:, 0:1] - a[:, 0]
    dy = points[:, 1:2] - a[:, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = (dx * e2[:, 1] - dy * e2[:, 0]) / det
        v = (e1[:, 0] * dy - e1[:, 1] * dx) / det
    i, j = np.nonzero(ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9))
    z = a[j, 2] + u[i, j] * (b[j, 2] - a[j, 2]) + v[i, j] * (c[j, 2] - a[j, 2])
    np.maximum.at(out, i, z)
    return out


class Tie:
    """Knot under the collar and a rumpled blade lying on the posed coat."""

    BLADE = [
        (0, 12, 0, 0),
        (40, 22, 3, 7),
        (88, 33, 9, -11),
        (140, 44, 17, 13),
        (194, 51, 25, -9),
        (244, 51, 31, 8),
        (274, 30, 34, 0),
    ]
    LENGTH, WIDTH = 330.0, 105.0

    def __init__(self, lean=1.0, tex="tie"):
        self.lean, self.tex = lean, tex

        ring = {i: neckband(i)[0] for i in (0, 1, 4)}
        top, low = ring[0][1] + 1.0, ring[4][1] - 8.0
        back, face = ring[1][2] - 5.0, ring[4][2] + 14.0
        self.TOP = low + 8.0
        rows, chart, flat = [], [], []
        for t, w, drift, twist in self.BLADE:
            xc = -5.0 + self.lean * drift
            y = self.TOP - t
            for k in (-1, 0, 1):
                flat.append((xc + k * w, y))
                chart.append((0.5 + k * w / self.WIDTH, 1 - (t + 22) / self.LENGTH))
                rows.append(
                    (
                        2.5
                        + 2.2 * (k == 0)
                        + max(0.0, k * self.lean * w * np.sin(np.radians(twist)))
                        + 0.012 * t
                    )
                )
        tip = (-5.0 + self.lean * 36, self.TOP - 298)
        flat.append(tip)
        chart.append((0.5, 1 - 322 / self.LENGTH))
        rows.append(7.0)
        self.flat = A(flat) * 0.001
        self.chart = A(chart)
        self.offset = A(rows) * 0.001
        self.front = (face - 5.0) * 0.001
        quads = []
        n = len(self.BLADE)
        for r in range(n - 1):
            for k in range(2):
                i = r * 3 + k
                quads.append((i + 3, i + 4, i + 1, i))
        last = (n - 1) * 3
        self.faces = np.vstack(
            [np.vstack([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) for q in quads]
            + [[[len(flat) - 1, last + 1, last], [len(flat) - 1, last + 2, last + 1]]]
        )
        k = (
            A(
                [
                    [-5 - 22, top, face - 9],
                    [-5 + 22, top, face - 9],
                    [-5 + 14, low, face],
                    [-5 - 14, low, face],
                    [-5 - 22, top, back],
                    [-5 + 22, top, back],
                    [-5 + 14, low, back + 4],
                    [-5 - 14, low, back + 4],
                ]
            )
            * 0.001
        )
        uv = A(
            [
                [0.28, 0.995],
                [0.72, 0.995],
                [0.64, 0.93],
                [0.36, 0.93],
                [0.2, 0.995],
                [0.8, 0.995],
                [0.72, 0.93],
                [0.28, 0.93],
            ]
        )
        tones = np.array([1.36, 1.17, 0.84, 0.98, 0.64, 0.59, 0.53, 0.52])
        self.knot = Rigid()
        self.knot.mesh(
            k,
            [[3, 2, 1, 0], [0, 4, 7, 3], [2, 6, 5, 1], [7, 6, 2, 3], [0, 1, 5, 4]],
            uv,
            tones[:, None] * np.ones(3),
            self.tex,
            0.3,
            18,
        )

    def draw(self, m, a):
        surface, _ = a["coat"]
        depth = cast_on(self.flat, surface, a["chest_faces"])
        assert np.isfinite(depth).all(), "the tie has left the coat"
        p = np.column_stack([self.flat, depth + self.offset])
        p[:3, 2] = np.maximum(p[:3, 2], self.front)
        with m.at(a["S"], a["C"]):
            m.mesh(p, self.faces, self.chart, "ffffff", self.tex, 0.55, 18)
            self.knot.draw(m)


class Crown:
    """A paper crown fitted round the hair it sits on: a zigzag strip, three stones and tips."""

    def __init__(
        self,
        figure,
        centre,
        tilt,
        points=7,
        band=19.0,
        valley=50.0,
        tip=132.0,
        flare=0.2,
        margin=4.0,
        tex="paper",
    ):
        self.centre, self.tilt, self.tex = A(centre, dtype=float), tilt, tex
        self.heights = (band, valley, tip)
        self.flare = flare
        n = self.n = points * 2
        scratch = Mesh()
        figure.hair(scratch, 0.0)
        under = [np.concatenate(v)[:, :3] for v in scratch.batches.values()] + [figure.d["base"]]
        q = (np.concatenate(under) * 1000 - self.centre) @ tilt
        hair = (np.concatenate(under[:-1]) * 1000 - self.centre) @ tilt
        other = np.roll(hair.reshape(-1, 3, 3), 1, axis=1).reshape(-1, 3)
        hit = hair[:, 1] * other[:, 1] < 0
        a, b = hair[hit], other[hit]
        q = np.vstack([q, a + (b - a) * (a[:, 1:2] / (a[:, 1:2] - b[:, 1:2]))])
        angle, height, radius = np.arctan2(q[:, 0], q[:, 2]), q[:, 1], np.hypot(q[:, 0], q[:, 2])
        self.theta = theta = 2 * pi * np.arange(n) / n
        inside = (height > -4) & (height < tip)
        slope = 1 + flare * np.clip(height, 0, None) / tip
        need = np.zeros(n)
        for k in range(n):
            near = inside & (np.abs((angle - theta[k] + pi) % (2 * pi) - pi) < 1.2 * 2 * pi / n)
            need[k] = (radius[near] / slope[near]).max() + margin
        basis = np.stack(
            [np.ones(n), np.cos(theta), np.sin(theta), np.cos(2 * theta), np.sin(2 * theta)], 1
        )
        fit = basis @ np.linalg.lstsq(basis, need, rcond=None)[0]
        self.radius = fit + (need - fit).max()
        self.clear = float((self.radius - need + margin).min())
        self.paper = Rigid()
        self._cut(self.paper)

    def ring(self, height, k=None):
        k = np.arange(self.n) if k is None else k
        r = self.radius[k] * (1 + self.flare * height / self.heights[2])
        return np.stack([r * np.sin(self.theta[k]), height + 0 * r, r * np.cos(self.theta[k])], 1) * 0.001

    def draw(self, m, a):
        with m.at(a["H"], a["R"]["head"] * 1.055), m.at(self.centre * 0.001, self.tilt):
            self.paper.draw(m)

    def _cut(self, m):
        n = self.n
        band, valley, tip = self.heights
        top = np.where(np.arange(n) % 2, tip, valley)
        low, high = self.ring(0.0), self.ring(top)
        k = np.arange(n)
        j = (k + 1) % n
        faces = np.stack([k, j, n + j, n + k], 1)
        u = 3 * k / n
        uv = np.stack(
            [
                np.stack([u, 0 * u], 1),
                np.stack([u + 3 / n, 0 * u], 1),
                np.stack([u + 3 / n, top[j] / tip], 1),
                np.stack([u, top / tip], 1),
            ],
            1,
        )
        shade = np.r_[np.full(n, 0.9), np.where(np.arange(n) % 2, 1.08, 0.97)]
        m.mesh(np.vstack([low, high]), faces, uv, shade[:, None] * np.ones(3), self.tex, 0.2, 19)
        lozenge, corners = [], []
        for i in np.arange(1, n, 2):
            c = high[i]
            out = norm(c * [1, 0, 1])
            side = cross3(Y, out)
            up = norm(Y + self.flare * out)
            lozenge.extend(
                [
                    c + up * 0.012,
                    c + side * 0.0055 + up * 0.0045,
                    c - up * 0.002,
                    c - side * 0.0055 + up * 0.0045,
                ]
            )
            corners.append(len(lozenge) - 4 + np.arange(4))
        m.mesh(
            A(lozenge), A(corners), np.full((len(lozenge), 2), [0.5, 0.62]), "ffe08a", self.tex, 0.0, 19.3
        )
        for turn, stone in [(0.0, "1c8f77"), (2 * pi / 7 * 1.0, "c3202e"), (-2 * pi / 7 * 1.0, "c3202e")]:
            r = np.interp(
                turn % (2 * pi), np.r_[self.theta, 2 * pi], np.r_[self.radius, self.radius[0]]
            ) * (1 + self.flare * band / tip)
            out = A([np.sin(turn), 0, np.cos(turn)])
            side = cross3(Y, out)
            c = (r + 1.5) * 0.001 * out + band * 0.001 * Y
            p = A(
                [
                    c + out * 0.006,
                    c + Y * 0.0125,
                    c + side * 0.0085,
                    c - Y * 0.0125,
                    c - side * 0.0085,
                    c - out * 0.002,
                ]
            )
            f = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
            m.mesh(p, f, np.zeros((6, 2)), stone, "flat", 0.0, 19.3)


def cuffs(colour="d9ccb0", tex="cloth", sides=8):
    """Shirt cuffs showing past the sleeves."""

    theta = 2 * pi * np.arange(sides) / sides
    u, r = A([(0.93, 0.043), (1.075, 0.036), (1.076, 0.021)]).T[:, :, None]
    width = (r * np.sin(theta))[..., None]
    depth = (0.9 * r * np.cos(theta))[..., None]
    tone = np.repeat([0.86, 1.0, 0.53], sides)[:, None] * col(colour)

    def draw(m, a):
        P, C = a["P"], a["C"]
        for s, side in SIDES:
            e, w = P["lowerarm01." + side], P["wrist." + side]
            axis = norm(w - e)
            x = norm(cross3(axis, C[:, 2] if abs(axis @ C[:, 2]) < 0.9 else C[:, 1]))
            z = cross3(x, axis)
            world = mix(e, w, u)[:, None] + width * x + depth * z
            if a.get("press"):
                a["press"](world.reshape(-1, 3))
            m.rings(world, tone, tex, 0.5, 8, tile=(1.2, 0.3))

    return draw
