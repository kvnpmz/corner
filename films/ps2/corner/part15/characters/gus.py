"""Gus: his own head and face on the study's skeleton, in the study's paint.

His head is `media/cast_part15/gus.npz` (see `part15/sculpt.py`): the study's vertices, resculpted.
His paint starts from the study's own paintings and is made his: the portrait and the head map
lose the beard, the moustache and the dark hair, the brows turn dark brown and the hair swatch
turns blond.  His tan is one tone laid over the study's skin in `episode.glsl`, on face, throat
and hands alike, so the study's blend from jaw to collar carries over unchanged.
"""

import numpy as np
from scipy.ndimage import gaussian_filter

import art
from model import col, mix, rx, rz
from characters import maps, men, suit
from characters.bones import CAST
from characters.men import build, dress, pose  # noqa: F401  (registry operations)

KEY = "G"
LUMA = np.array([0.299, 0.587, 0.114])
TAN = np.array([0.47, 0.50, 0.55])      # the same tone as TAN in episode.glsl
BROW = np.array([0.145, 0.118, 0.100])     # before the tan

RINGS = [(87, 60, 104, 0), (87, 86, 103, 0), (75, 116, 94, -2), (53, 135, 70, -3), (14, 143, 22, -3), (0, 145, 0, -3)]
SWEEP = {2: (5, 6), 3: (9, 11), 4: (6, 8)}      # ring: lift and push of the pompadour, mm


def swept(p, a):
    """Comb the crown of the cap up and forward into the pompadour."""
    front = np.maximum(np.cos(a), 0.0)
    for ring, (lift, push) in SWEEP.items():
        p[ring + 2, :, 1] += lift * front
        p[ring + 2, :, 2] += push * front
    return p


def combed(phi, radii, drift=0.0, inset=5.0):
    """A strand combed up from the hairline and back over the top, lying in the cap's surface."""
    points = []
    for ring, (w, h, d, off) in enumerate(RINGS[:5]):
        a = np.radians(phi + drift * ring)
        lift, push = SWEEP.get(ring, (0, 0))
        front = max(np.cos(a), 0.0)
        x, y, z = w * np.sin(a) + off, h + 9 * np.cos(a) - 6 * np.sin(3 * a) + lift * front, d * np.cos(a) - 7 + push * front
        if ring == 0:
            # Bury the open ends above the highest part of the undulating hairline.
            x, y, z = x * 0.91, y + 12, z * 0.91
        reach = np.hypot(x, z)
        k = max(0.0, 1 - inset / max(reach, 1.0)) if ring < 4 else 1.0
        points.append((x * k, y - (2 if ring == 4 else 0), z * k))
    return points, list(radii)


HAIR = dict(
    line=[
        (0, 62, 96), (20, 66, 93), (41, 63, 84), (52, 58, 74), (60, 43, 62), (66, 40, 52), (75, 10, 34),
        (79, -14, 24), (82, -18, 14), (82, 6, 10), (82, 14, -5), (83, 8, -26), (74, -29, -44),
        (61, -50, -65), (32, -56, -86), (0, -63, -96),
    ],
    rings=RINGS, temple=.17,
    shade=[0.62, 0.84, 0.96, 1.06, 1.1, 1.04, 1.0, 1.0],
    tint=[1.0, 1.0, 1.0],
    locks=[
        combed(0, (4, 10, 13, 13, 9)),
        combed(25, (4, 9, 12, 12, 8), drift=-2.0),
        combed(-25, (4, 9, 12, 12, 8), drift=2.0),
        combed(50, (3, 8, 11, 11, 7), drift=-5.0),
        combed(-50, (3, 8, 11, 11, 7), drift=5.0),
        ([(0, 141, -14), (-2, 131, -52), (-2, 107, -84), (-1, 74, -99), (0, 44, -100)], [9, 13, 13, 10, 3]),
        ([(78, 30, 40), (83, 44, 12), (83, 50, -22), (76, 45, -54), (64, 30, -76)], [3, 7, 8, 7, 3]),
        ([(-78, 30, 40), (-83, 44, 12), (-83, 50, -22), (-76, 45, -54), (-64, 30, -76)], [3, 7, 8, 7, 3]),
        ([(44, 96, -60), (46, 62, -84), (42, 24, -93), (35, -8, -93)], [7, 10, 9, 3]),
        ([(-44, 96, -60), (-46, 62, -84), (-42, 24, -93), (-35, -8, -93)], [7, 10, 9, 3]),
    ],
    lowered=0, sides=(6, 5, 5), lock_shade=(1.1, 0.92), lock_tint=[1.0, 1.0, 1.0], breeze=0.4, sweep=swept,
)

DESIGN = dict(
    head="gus.npz", rest="renzo.npz", face=11, coat=17, ring=False,
    maps=dict(head="Ghead", hair="Glocks", skin="flesh", band="cloth", coat="Gfront", legs="Gweave", shoes="elm"),
    hair=HAIR,
    # A warm bounce off the table compensates for the study's hand shadow.
    hand="%02x%02x%02x" % tuple(np.rint(col("bb774b") * TAN * [1.50,1.29,1.03] * 255).astype(int)),
    mouth=tuple(np.load(CAST / "gus.npz")["mouth"]),
    band=dict(colour="d9ccb0", tile=(2.82, 0.57), tones=[0.70, 0.97, 1.04, 0.94, 0.84]),
    seat="c9c9c9", legs="ffffff", seat_tile=(3.0, 0.65), legs_tile=(2.0, 3.8),
    shoes=["16130f", "17130f", "2b1d16", "4f3020", "44291c", "3a231a", "2b1b17", "241612"],
)
CROWN = dict(centre=(2.0, 112.0, -8.0), tilt=rz(10.0) @ rx(-5.0))


def fill(image, keep, sigma):
    """Carry the kept paint smoothly across what is not kept, however far that is."""
    from concurrent.futures import ThreadPoolExecutor

    out = np.ones_like(image) * image[keep].mean(0)
    planes = [keep.astype(float), *np.moveaxis(image * keep[:, :, None], -1, 0)]
    # Each filter is independent. Composite from broad to narrow in the original order.
    with ThreadPoolExecutor(5) as pool:
        scales = [
            [pool.submit(gaussian_filter, plane, reach, mode="constant") for plane in planes]
            for reach in (sigma * 4, sigma * 2, sigma)
        ]
        for coverage, *channels in scales:
            weight = coverage.result()
            near = np.stack([c.result() for c in channels], axis=-1) / np.maximum(weight, 1e-9)[:, :, None]
            trust = np.clip(weight / 0.02, 0, 1)[:, :, None]
            out = out * (1 - trust) + near * trust
    return out


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def portrait(paint):
    """The study's portrait repainted as Gus: no beard, no moustache, no dark hair, his brows."""
    src = maps.read("oil")[:627, :627].astype(float)
    y, x = np.mgrid[:627, :627].astype(float)
    dx = x - 327
    lum = src @ LUMA
    lips = (dx / 78) ** 2 + ((y - 419) / 24) ** 2 < 1
    beard = (y > 348) | ((y > 236) & (np.abs(dx) > 177 - (y - 236) * 0.86))
    hair = (lum < 0.36) & (y < 182)
    hair |= (lum < 0.34) & (y < 345) & (np.abs(dx) > 150)
    brows = (y > 182) & (y < 213) & (np.abs(dx) > 20) & (np.abs(dx) < 168) & (lum < 0.37)
    eyes = (np.abs(y - 232) < 26) & (np.abs(np.abs(dx) - 88) < 52)
    gone = (beard & ~lips) | hair | brows
    skin = ~gone & ~lips & ~eyes & (lum > 0.44) & (y > 96) & (y < 348) & (np.abs(dx) < 150)
    flat = fill(src, skin, 34.0)
    # Brush marks from the clean forehead, laid across the new skin.
    patch = np.clip(lum / gaussian_filter(lum, 4.0), 0.9, 1.1)[116:170, 262:392]
    tile = np.vstack([np.hstack([patch, patch[:, ::-1]]), np.hstack([patch[::-1], patch[::-1, ::-1]])])
    marks = np.tile(tile, (6, 3))[:627, :627]
    # The planes a beard used to hide.
    form = 1 - 0.09 * np.exp(-(((y - 372) / 14) ** 2) - (dx / 62) ** 2)
    form *= 1 - 0.17 * np.exp(-(((y - 456) / 11) ** 2) - (dx / 50) ** 2)
    form *= 1 + 0.07 * np.exp(-(((y - 498) / 26) ** 2) - (dx / 44) ** 2)
    half = 172 * np.sqrt(np.clip(1 - ((y - 300) / 290) ** 2, 0.05, 1))
    form *= 1 - 0.24 * step(0.5, 1.02, np.abs(dx) / half) * step(250, 400, y)
    form *= 1 - 0.10 * step(505, 560, y)
    form *= 1 + 0.05 * np.exp(-(((y - 335) / 60) ** 2) - ((np.abs(dx) - 105) / 45) ** 2)
    crease = np.exp(-(((np.abs(dx) - (52 + (y - 350) * 0.42)) / 7) ** 2)) * step(345, 365, y) * (1 - step(415, 440, y))
    form *= 1 - 0.09 * crease
    new = flat * (1 + 0.9 * (marks - 1))[:, :, None] * form[:, :, None]
    soft = np.clip(gaussian_filter(gone.astype(float), 4.0) * 1.7, 0, 1)
    soft = np.maximum(soft, gaussian_filter((beard & ~lips).astype(float), 2.0))
    out = src * (1 - soft[:, :, None]) + new * soft[:, :, None]
    # Lips a little fuller in colour now the moustache does not sit on them.
    edge = np.clip(gaussian_filter(lips.astype(float), 3.0) * 2 - 1, 0, 1)
    out = out * (1 - 0.12 * (1 - edge) * gaussian_filter(lips.astype(float), 6.0))[:, :, None]
    mark = np.clip(gaussian_filter(brows.astype(float), 2.5) * 1.5, 0, 1)
    tint = BROW / [1.045, 1.176, 1.16]
    out = out * (1 - 0.9 * mark[:, :, None]) + 0.9 * mark[:, :, None] * tint * (0.6 + 0.4 * marks)[:, :, None]
    # Break up the old beard without turning the chin into a field of dark dots.
    # Keep the painted planes, lid and lip edges. The wash follows the brush.
    reduced = art.size(out.astype("f"), 122)
    marks = paint.wash(122, l=0.047)
    return gaussian_filter(reduced, (.58, .58, 0)) * (1 + .52 * (marks - 1))


def chart(n):
    """Rest position, in millimetres, of the study's head under each texel of the head map."""
    d = np.load(CAST / "renzo.npz")
    rest = d["base"] * 1000
    pos = np.full((n, n, 3), np.nan)
    for f, uv in zip(d["faces"], d["uv"]):
        p = uv * n
        lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0] + 1, n)), np.arange(max(lo[1], 0), min(hi[1] + 1, n)))
        e1, e2 = p[1] - p[0], p[2] - p[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9 or not xs.size:
            continue
        q = np.stack([xs + 0.5, ys + 0.5], -1) - p[0]
        a = (q[..., 0] * e2[1] - q[..., 1] * e2[0]) / det
        b = (e1[0] * q[..., 1] - e1[1] * q[..., 0]) / det
        ok = (a >= -0.02) & (b >= -0.02) & (a + b <= 1.02)
        v = rest[f[0]] + a[..., None] * (rest[f[1]] - rest[f[0]]) + b[..., None] * (rest[f[2]] - rest[f[0]])
        pos[ys[ok], xs[ok]] = v[ok]
    return pos


def headmap(rng):
    """The study's head map without its stubble or dark sideburns, and with his brows."""
    n = 500
    base = art.size(maps.read("base"), n).astype(float)
    pos = chart(n)
    on = np.isfinite(pos[:, :, 0])
    # Carry positions a few texels past the edge of the chart, where filtering still reads.
    near = fill(np.nan_to_num(pos), on, 2.0)
    wide = gaussian_filter(on.astype(float), 2.0) > 0.02
    x, y, z = np.where(on[:, :, None], np.nan_to_num(pos), near).transpose(2, 0, 1)
    lum = base @ LUMA
    forehead = on & (z > 40) & (y > 28) & (y < 58) & (np.abs(x) < 45)
    dark = wide & (lum < 0.72 * np.median(lum[forehead]))
    lips = (np.abs(x) < 28) & (y > -85) & (y < -57) & (z > 76)
    jaw = (y < -26) & (z > -60) & ~lips
    temple = (np.abs(x) > 46) & (z < 58) & (y >= -26) & (y < 84)
    brows = (y > 2) & (y < 29) & (np.abs(x) < 64) & (z > 44)
    gone = dark & (jaw | temple | brows)
    flat = fill(base, on & ~dark, 9.0)
    # Soft, broad strokes over the filled regions. Keep the source ear shading.
    mottle = 1 + .18 * gaussian_filter(rng.standard_normal((n, n)), (2.6, 4.1))
    soft = np.clip(gaussian_filter(gone.astype(float), 2.4) * 1.9, 0, 1) * wide
    out = base * (1 - soft[:, :, None]) + flat * mottle[:, :, None] * soft[:, :, None]
    mark = np.clip(gaussian_filter((dark & brows).astype(float), 1.0) * 1.5, 0, 1) * wide
    out = out * (1 - 0.88 * mark[:, :, None]) + 0.88 * mark[:, :, None] * BROW / [1.015, 1.006, 0.98]
    return gaussian_filter(out.astype("f"), (1.35, 1.35, 0))


def locks(paint):
    """The study's hair swatch, the same waves in blond."""
    swatch = art.size(maps.read("oil")[:619, 632:1249], 66).astype(float)
    lum = swatch @ LUMA
    t = np.clip((lum - np.percentile(lum, 2)) / (np.percentile(lum, 98) - np.percentile(lum, 2)), 0, 1)
    # Follow the sweep of the locks instead of stretching the dark pits of the
    # brown swatch over the pale cap. Cool the metal-like orange highlights.
    strokes = gaussian_filter(t, (1.85, .47), mode="wrap")
    blond = mix(col("855a20"), col("e5c86d"), (strokes ** .83)[:, :, None])
    return (blond * (1 + .51 * (paint.wash(66, l=.13) - 1))).astype("f")


def paint(key):
    men.shared()
    painter = men.wear(key, suit.GUS)
    rng = np.random.default_rng(men.SEED[key] + 100)
    men.LIBRARY[key + "paint"] = portrait(painter)
    men.LIBRARY[key + "head"] = headmap(rng)
    men.LIBRARY[key + "locks"] = locks(painter)
    return dict(eye=men.series_eye(key), bind=dict(portrait=key + "paint", cloth=key + "weave", skin="flesh", key=key + "key"))


def cast(key, materials):
    return men.cut(key, materials, DESIGN, CROWN, lean=-1.0)
