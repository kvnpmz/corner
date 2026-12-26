"""The wash: an open bay under a canopy at the edge of the old town. The coupe stands at the origin
facing +Z, its left (+X) to the tiled wall and its right (-X) open to the street, where Terry works.

The bay stands still. A gantry with two upright rollers and one lying across rides over the car.
"""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from model import A, Mesh, rx, ry, rz
from motion import ease
import rue

WALL = 2.05                                   # face of the tiled wall
POST = A([-1.93, 0, .74])                     # Terry's control post
WARM, CREAM, BLUE = "b9a78c", "efe3c6", "2f6388"
PAIR = {"side": ("2458a6", "5fb4dc", "173c78"), "top": ("c23a34", "f0a63a", "8a2228")}


def textures(scope):
    rue.textures(scope)
    rng = np.random.default_rng(4102)
    im = Image.new("RGB", (384, 384), "#8e9a92")
    d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            c = np.clip(A([222, 219, 201]) + rng.normal(0, 11) + rng.normal(0, 3, 3), 0, 255).astype(int)
            if j == 3:
                c = np.clip(A([62, 118, 152]) + rng.normal(0, 13), 0, 255).astype(int)
            d.rectangle((i * 48 + 2, j * 48 + 2, i * 48 + 45, j * 48 + 45), fill=tuple(c))
            d.line((i * 48 + 5, j * 48 + 5, i * 48 + 40, j * 48 + 5), fill=tuple(np.minimum(c + 22, 255)), width=2)
    scope.map("tiles", np.asarray(im) / 255 * rng.normal(1, .05, (384, 384, 1)))
    foam(scope)


def foam(scope):
    """Painted suds: R the light on the bubbles, G broad patches, B a fine ragged edge."""
    n, rng = 512, np.random.default_rng(4103)
    y, x = np.mgrid[:n, :n].astype(float)
    light = np.full((n, n), .60)
    for count, size, depth in ((340, 27, .34), (1000, 14, .30), (2300, 7, .22)):
        layer, near = np.zeros((n, n)), np.full((n, n), 9.)
        for cx, cy, r in zip(rng.uniform(0, n, count), rng.uniform(0, n, count), size * rng.uniform(.55, 1.2, count)):
            k = int(r) + 2
            ys, xs = np.arange(int(cy) - k, int(cy) + k + 1), np.arange(int(cx) - k, int(cx) + k + 1)
            dy, dx = np.meshgrid(ys - cy, xs - cx, indexing="ij")
            q = np.hypot(dx, dy) / r
            shade = np.where(q < 1, (.55 - .45 * q ** 3) - .45 * (dx + 1.2 * dy) / r * q, 0)
            spot = np.exp(-(((dx / r + .34) / .20) ** 2 + ((dy / r + .38) / .20) ** 2))
            iy, ix = np.ix_(ys % n, xs % n)
            closer = q < near[iy, ix]
            layer[iy, ix] = np.where(closer & (q < 1), shade + 1.1 * spot, layer[iy, ix])
            near[iy, ix] = np.minimum(near[iy, ix], q)
        light += depth * layer
    def field(cells):
        g = rng.normal(0, 1, (cells, cells))
        g = np.pad(g, 2, mode="wrap")
        big = np.asarray(Image.fromarray(g.astype("f")).resize(((cells + 4) * n // cells,) * 2, Image.BICUBIC))
        o = 2 * n // cells
        return big[o:o + n, o:o + n]
    patch = .5 + .22 * field(4) + .13 * field(8)
    edge = .5 + .16 * field(16) + .14 * field(32) + .1 * field(64)
    data = np.stack([light * .62 + .02 * rng.normal(0, 1, (n, n)), patch, edge], 2)
    scope.plain("foam", np.uint8(np.clip(data, 0, 1) * 255))


def slab(m, x, y, z, w, h, d, c, tex="plaster", tag=-13, scale=1.1):
    m.box([x, y, z], [w, h, d], c, tex, scale, tag)


def bay():
    """Everything that never moves."""
    m = Mesh()
    rng = np.random.default_rng(88)
    # Setts and pavement of the street, the pad under the car.
    m.quad([[-20, 0, -34], [22, 0, -34], [22, 0, 34], [-20, 0, 34]], "ffffff", "setts", (10.5, 17), spec=-12)
    slab(m, 0, .006, 1.0, 3.8, .014, 10.6, "9fa39e", "grain", -13, 2)
    for x in (-.82, .82):
        slab(m, x, .03, 1.0, .10, .05, 10.4, "d8b13f", "metal", -13, 3)
    # Tiled wall on Marv's side with pipes and the price board.
    m.quad([[WALL, 0, 7.0], [WALL, 0, -4.6], [WALL, 3.1, -4.6], [WALL, 3.1, 7.0]][::-1], "ffffff", "tiles",
           (3.1 / 1.9, 11.6 / 1.9), spec=-13)
    for y, r, c in ((2.30, .045, "b85a3a"), (2.44, .035, "cfa24a"), (.32, .05, "5c7f8a")):
        m.tube([[WALL - .09, y, -4.5], [WALL - .09, y, 6.9]], r, c, "metal", 8, .5, -13)
    for z in (-3.0, 1.9, 4.6):
        m.tube([[WALL - .09, 2.3, z], [WALL - .09, .32, z]], .03, "5c7f8a", "metal", 6, .5, -13)
        m.ball([WALL - .12, 1.5, z], .07, "c23a34", "metal", 8, .5, -13)
    y0, y1, z0, z1 = 1.055, 1.575, -1.115, -.575
    slab(m, WALL - .02, (y0 + y1) / 2, (z0 + z1) / 2, .05, y1 - y0 + .06, z1 - z0 + .06, "d9c08a", "elm", -13)
    m.quad([[WALL - .05, y0, z0], [WALL - .05, y0, z1], [WALL - .05, y1, z1], [WALL - .05, y1, z0]], "ffffff", "board",
           spec=-15, uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    # Canopy on painted posts, open towards the street.
    slab(m, 0, 3.16, 1.1, 4.5, .14, 11.8, "d7ccb0", "plaster", -13)
    for x in (-2.12,):
        slab(m, x, 3.02, 1.1, .16, .34, 11.8, "b8336b", "metal", -13)
        for z in (-4.2, -1.75, 3.25, 6.6):
            m.tube([[x, 0, z], [x, 3.0, z]], .075, CREAM, "metal", 10, .5, -13)
            m.tube([[x, .02, z], [x, .62, z]], .082, "b8336b", "metal", 10, .5, -13)
    for z in (-2.2, .6, 3.4):
        slab(m, 0, 3.06, z, .22, .06, 1.2, "fff2cf", "grain", -15)
    # Terry's post: hazard stripes, a green and a red button, a hose reel.
    for k in range(6):
        slab(m, POST[0], .10 + k * .19, POST[2], .13, .19, .13, ("e6b32f", "2a2830")[k % 2], "metal", -13)
    slab(m, POST[0], 1.28, POST[2], .20, .30, .17, "3f6f8f", "metal", -13)
    for y, c in ((1.35, "3fae62"), (1.22, "d23a2c")):
        m.ball([POST[0] + .11, y, POST[2]], [.024, .036, .036], c, "metal", 8, .6, -15)
        m.ball([POST[0], y, POST[2] - .09], [.036, .036, .024], c, "metal", 8, .6, -15)
    street(m, rng)
    return m.pack()


def street(m, rng):
    """The dense old town: shop fronts across the road and the lane closing the view ahead."""
    for i in range(-2, 5):
        with m.at([-9.4 + rng.uniform(-.15, .15), 0, i * 8.02 - 5.2], ry(90)):
            rue.building(m, (i * 2 + 5) % 9, rng, abs(i - 1) > 2)
    for j in range(-2, 4):
        with m.at([j * 8.02 - 3.1, 0, 19.6 + .5 * (j % 2)], ry(180)):
            rue.building(m, (j + 4) % 9, rng, abs(j) > 1)
    for z in np.arange(-24, 30, 1.02):
        slab(m, -8.2, .06, z, 2.0, .16, 1.0, "bc9e83", "plaster", -11)
        slab(m, -7.12, .07, z, .15, .16, .98, "e3c6a5", "plaster", -11)
    for x in np.arange(-18, 20, 1.02):
        slab(m, x, .06, 18.0, 1.0, .16, 2.4, "bc9e83", "plaster", -11)
    for z, c, van in ((-7.4, "9a4237", False), (6.7, "668489", False), (11.4, "d4b876", True), (-12.4, "396155", False)):
        rue.car(m, [-6.05, 0, z], c, van)
    for k in range(5):
        rue.bouquet(m, [-7.7, .14, .1 + k * .62], rng, ["d04a39", "efa843", "cf3156"][k % 3], .42, 7)
    for z in (-3.4, 4.6):
        with m.at([-7.35, 0, z]):
            rue.box(m, 0, 2, 0, .089, 4, .089, "2f3739")
            rue.box(m, .33, 3.97, 0, .725, .09, .155, "372d26")
            rue.box(m, .68, 3.89, 0, .302, .19, .473, "edcb99")


@lru_cache(None)
def roller(kind, length, radius):
    """A soft roller standing on its Y axis: ribbons in bands, swept back by the turning."""
    m = Mesh()
    a, b, dark = PAIR[kind]
    n, bands = 15, max(5, round(length / .17))
    m.tube([[0, 0, 0], [0, length, 0]], .075, "39424d", "metal", 8, .5, -14)
    for i in range(n):
        for j in range(bands):
            y0, y1 = length * j / bands, length * (j + 1) / bands - .006
            t0 = 2 * np.pi * (i + .5 * (j % 2)) / n
            pts = []
            for r, lag, drop in ((.07, 0, 0), (.6 * radius, .16, .01), (radius, .46, .035)):
                t = t0 - lag
                pts.append([r * np.sin(t), -drop, r * np.cos(t)])
            c = (a, b, a, dark)[(i + j) % 4]
            for (p, q), (u0, u1) in zip(zip(pts, pts[1:]), ((0, .6), (.6, 1))):
                p, q = A(p), A(q)
                m.quad([p + [0, y0, 0], q + [0, y0, 0], q + [0, y1, 0], p + [0, y1, 0]], c, "cloth", spec=-14,
                       uv=[[u0, y0 * 3], [u1, y0 * 3], [u1, y1 * 3], [u0, y1 * 3]])
    return m.pack()


@lru_cache(None)
def frame():
    """The gantry's painted steel, at z = 0 of its own axes, its face towards the waiting car (-Z)."""
    m = Mesh()
    for s in (-1, 1):
        slab(m, s * 1.885, 1.45, 0, .26, 2.9, .46, CREAM, "metal", -13)
        slab(m, s * 1.885, .55, -.236, .20, .9, .015, "b8336b", "metal", -13)
        for k in range(4):
            slab(m, s * 1.885, 1.35 + k * .2, -.238, .19, .09, .015, BLUE, "metal", -13)
        slab(m, s * 1.885, .06, 0, .34, .12, .7, "3a4048", "metal", -13)
    slab(m, 0, 2.72, 0, 3.7, .46, .50, CREAM, "metal", -13)
    m.quad([[1.18, 2.535, -.256], [-1.18, 2.535, -.256], [-1.18, 2.915, -.256], [1.18, 2.915, -.256]], "ffffff",
           "washsign", spec=-15, uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    # The spray arch that leads the way in.
    arch = [[-1.5, .4, -.42], [-1.5, 2.2, -.42], [-1.3, 2.42, -.42], [1.3, 2.42, -.42], [1.5, 2.2, -.42], [1.5, .4, -.42]]
    m.tube(arch, .028, "c98a35", "metal", 7, .5, -13)
    for p in nozzles():
        m.ball(p, .034, "3a4048", "metal", 6, .4, -13)
    return m.pack()


def nozzles():
    out = [[x, 2.42, -.45] for x in np.linspace(-1.2, 1.2, 7)]
    return A(out + [[s * 1.5, y, -.45] for s in (-1, 1) for y in (.7, 1.15, 1.6, 2.05)])


def put(m, pack, at, R):
    for name, v in pack.items():
        q = v.copy()
        q[:, :3] = v[:, :3] @ R.T + at
        q[:, 3:6] = v[:, 3:6] @ R.T
        m.batches[name].append(q)


PROFILE = A([(-2.6, .95), (-2.2, 1.02), (-1.64, 1.08), (-.85, 1.415), (.10, 1.415), (.25, 1.36), (.95, 1.0), (1.6, .97), (2.3, .90), (2.5, .60)])
REACH = .435


def contour(z):
    """The height of the lying roller's axle: as low as the ribbons can go and still only stroke the coupe's skin."""
    at = np.linspace(z - REACH, z + REACH, 61)
    top = np.interp(at, PROFILE[:, 0], PROFILE[:, 1], left=.5, right=.5)
    return max(1.36, float((top + np.sqrt(np.maximum(0, REACH ** 2 - (at - z) ** 2))).max()) + .012)


def gantry(m, z, turn, lamp, wet, f):
    """z of the gantry, turn in degrees of its rollers, lamp 0 stop to 1 go, wet 0..1 how hard it sprays."""
    put(m, frame(), A([0, 0, z]), np.eye(3))
    for s in (-1, 1):
        for y, on, c in ((2.36, lamp < .5, "ff4a36"), (2.36, lamp >= .5, "5dff8c")):
            if on:
                m.box([s * .92, y, z - .30], [.26, .15, .05], c, "grain", 3, -15)
        put(m, roller("side", 1.86, .34), A([s * 1.445, .33, z + .10]), ry(s * turn))
    lie = np.column_stack(([0, 0, 1.], [1., 0, 0], [0, 1., 0]))          # its own Y along the car's X
    put(m, roller("top", 2.15, .42), A([-1.075, contour(z + .62), z + .62]), lie @ ry(turn))
    if wet > 0:
        for i, p in enumerate(nozzles()):
            a = p + [0, 0, z]
            for k in range(9):                                           # each spurt falls for seven frames, then the next one
                rng = np.random.default_rng((41, i, k))
                step, u = divmod(f / 7. + rng.uniform(), 1.)
                rng = np.random.default_rng((41, i, k, int(step)))
                goal = skin(a, rng)
                head, tail = min(1., u * 1.12), max(0., u * 1.12 - rng.uniform(.07, .16) * wet)
                if head - tail > .01:
                    m.tube([a + (goal - a) * tail, a + (goal - a) * head], [.002, .0065],
                           ("ffd9ec", "d9f1ff", "fff6d0")[k % 3], "grain", 4, .4, -16, cap=False)


def skin(a, rng):
    """Where a jet from this nozzle lands: on the paint or the glass, never in anybody's lap."""
    z = a[2] - rng.uniform(.35, 1.0)
    if abs(a[0]) > 1.4:                                                  # an upright arm wets the car's side
        return A([np.sign(a[0]) * 1.10, a[1] - rng.uniform(.05, .35), z])
    x = a[0] * .72 + rng.uniform(-.25, .25)
    top = float(np.interp(z, [-2.2, -1.9, -.85, .30, .98, 2.3], [1.02, 1.10, 1.47, 1.47, 1.02, .92]))
    return A([np.clip(x, -.8, .8), top, z])
