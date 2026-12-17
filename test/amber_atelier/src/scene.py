"""Villa Rosa loggia set: painted background (facade, window, garden, sky, lights) and foreground
(table, wedding cake, props, cast). Built on Part 12's stage.Batch and helpers in geo.py."""
import os
from pathlib import Path
from math import pi, sin, cos
import numpy as np
from PIL import Image
import stage
from stage import Batch, register, rot, A, unit
from geo import grid as g_grid, card, lathe, tube, box, quad, disc, ball, X, Y, Z
import paintlib as pl
import art_env as ae
import art_props as ap
import art_villa as av
import characters as ch

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
TEX = {}

# key world anchors
WALL_Z = -1.65
WALL_X0, WALL_X1 = -1.35, 0.65
WALL_Y0, WALL_Y1 = 0.25, 2.85
WIN_X, WIN_Y = -0.67, 1.92
SIGN_P = (0.21, 2.25, -1.625)
LANTERN_P = (0.17, 1.84, -1.56)
TABLE_C = (0.0, 0.86, 0.24)
TABLE_R = 0.52
CAKE_P = (0.04, 0.86, -0.11)


def _cached(name, fn):
    p = ASSETS / ('sc_' + name + '.png')
    if p.exists() and not os.environ.get('REPAINT'):
        return Image.open(p)
    im = fn()
    if isinstance(im, np.ndarray):
        im = Image.fromarray(im)
    im.save(p)
    return im


def ensure_textures():
    if TEX:
        return
    ch.ensure_textures()
    defs = {
        'facade': lambda: av.paint_facade(),
        'winarch': lambda: av.paint_window_arch(),
        'shutter': lambda: av.paint_shutter(),
        'foliage': lambda: av.paint_foliage(),
        'gardenwall': lambda: av.paint_gardenwall(),
        'tabletop': lambda: av.paint_tabletop(pool=(0.50, 0.31)),
        'lantern': lambda: av.paint_lantern_glass(),
        'stucco': lambda: ae.paint_stucco(),
        'stone': lambda: ae.paint_stone(),
        'stoneblocks': lambda: ae.paint_stoneblocks(),
        'rooftiles': lambda: ae.paint_rooftiles(),
        'cobble': lambda: ae.paint_cobble(),
        'wood_dark': lambda: ae.paint_wood(base=(78, 50, 32), seed=73, planks=3, axis='v', dark=(34, 20, 14), light=(132, 90, 56)),
        'terracotta': lambda: ae.paint_terracotta(),
        'tablecloth': lambda: ae.paint_tablecloth(),
        'lace': lambda: ae.paint_lace(),
        'sky': lambda: ae.paint_sky(),
        'sign': lambda: ae.paint_sign_villa(),
        'frosting': lambda: ap.paint_frosting(),
        'cake_side': lambda: ap.paint_cake_side(),
        'plate': lambda: ap.paint_plate(),
        'strawberry': lambda: ap.paint_strawberry(),
        'bulb': lambda: ap.paint_bulb(),
        'flame': lambda: ap.paint_flame(),
        'label': lambda: ap.paint_label(),
        'bottle': lambda: ap.paint_bottle(),
        'card': lambda: ap.paint_placecard(),
        'leaves': lambda: ap.paint_leaves(),
        'flowers_red': lambda: ap.paint_flowers(seed=50),
        'flowers_pink': lambda: ap.paint_flowers(seed=51, petal=(238, 104, 158), petal2=(250, 158, 192), center=(250, 214, 122)),
        'wisteria': lambda: ap.paint_wisteria(),
    }
    for k, fn in defs.items():
        im = _cached(k, fn)
        register(k, im)
        TEX[k] = im


# ============================================================================ background
def _cypress(b, x, z, h, r, tint=(0.62, 0.68, 0.86)):
    ts = np.linspace(0.03, 1.0, 12)
    rows = []
    for t in ts:
        y = 0.10 + t * (h - 0.10)
        prof = 0.22 + 0.78 * np.sin(min(1.0, t * 1.02) * np.pi) ** 0.55 * (1 - 0.45 * t ** 2.5)
        rr = r * prof * (1 + 0.10 * np.sin(t * 16.0))
        rows.append((y, rr, rr * 0.9))
    lathe(b, (x, 0, z), rows, tint, 'foliage', 0, sides=11, uv_repeat=(1.5, 2.4))


def _cable(b, p0, p1, sag, nb, r=1.0, c_bulb=(1.0, 0.90, 0.70)):
    p0 = A(p0, float); p1 = A(p1, float)
    t = np.linspace(0, 1, 15)
    pts = p0[None] * (1 - t)[:, None] + p1[None] * t[:, None]
    pts[:, 1] -= sag * np.sin(np.pi * t)
    tube(b, pts, 0.0065, (0.12, 0.08, 0.07), '', 0, sides=6, caps=False)
    for i in range(nb):
        tt = (i + 0.75) / (nb + 0.5)
        p = p0 * (1 - tt) + p1 * tt
        p[1] -= sag * np.sin(np.pi * tt) + 0.030
        tube(b, [p + [0, 0.014, 0], p + [0, -0.010, 0]], 0.015 * r, (0.13, 0.10, 0.09), '', 0, sides=6)
        rows = [(-0.068 * r, 0.005 * r), (-0.060 * r, 0.027 * r), (-0.048 * r, 0.037 * r), (-0.036 * r, 0.031 * r), (-0.029 * r, 0.019 * r)]
        lathe(b, p, rows, c_bulb, 'bulb', 6, sides=8)


def _arch_tube(b, cx, cy, cz, rad, r, c, t, m=0, a0=0.0, a1=pi, n=17):
    ts = np.linspace(a0, a1, n)
    pts = np.stack([cx + rad * np.cos(ts), cy + rad * np.sin(ts), np.full_like(ts, cz)], 1)
    tube(b, pts, r, c, t, m, sides=7, caps=False)


def build_bg():
    ensure_textures()
    b = Batch()
    # ---------------- sky, hills
    quad(b, [(-1.3, 0.5, -6.6), (2.3, 0.5, -6.6), (2.3, 5.3, -6.6), (-1.3, 5.3, -6.6)], (1, 1, 1), 'sky', 6, n=[0, 0, 1])
    xs = np.linspace(-1.6, 3.6, 26)
    top = 1.55 + 0.72 * np.exp(-((xs - 1.55) / 0.85) ** 2) + 0.55 * np.exp(-((xs - 3.25) / 0.8) ** 2) + 0.10 * np.sin(xs * 2.3)
    ridge = [np.stack([xs, np.full_like(xs, 0.4) - 0.5, np.full_like(xs, -6.0)], 1),
             np.stack([xs, top, np.full_like(xs, -6.0)], 1)]
    q = np.stack(ridge)
    col = np.stack([np.broadcast_to(np.array([0.09, 0.10, 0.25], np.float32), (2, len(xs), 3)),
                    np.broadcast_to(np.array([0.17, 0.18, 0.40], np.float32), (2, len(xs), 3))], 0).mean(0)
    cgrad = np.zeros((2, len(xs), 3), np.float32)
    cgrad[0] = [0.08, 0.09, 0.23]; cgrad[1] = [0.17, 0.19, 0.42]
    g_grid(b, q, cgrad, '', 6, n=np.broadcast_to([0, 0, 1.0], q.shape))

    # ---------------- far house + roof + lit window
    box(b, (1.74, 1.66, -5.05), (1.2, 0.90, 0.72), (0.60, 0.54, 0.76), 'stucco', 0, scale=0.6)
    rq = np.array([[1.08, 1.96, -4.62], [2.40, 1.96, -4.62], [2.40, 2.34, -5.05], [1.08, 2.34, -5.05]])
    quad(b, rq, (0.86, 0.66, 0.70), 'rooftiles', 0, uv=((0, 1.2), (2.2, 1.2), (2.2, 0), (0, 0)))
    lathe(b, (1.30, 1.98, -4.90), [(0, 0.05), (0.12, 0.05), (0.12, 0.001)], (0.55, 0.45, 0.60), 'stucco', 0, sides=8)
    card(b, (1.62, 1.80, -4.68), 0.15, 0.21, (1, 0.94, 0.80), 'lantern', 6)
    # ---------------- garden wall with glowing arch
    quad(b, [(0.50, 0.0, -3.42), (3.15, 0.0, -3.42), (3.15, 1.44, -3.42), (0.50, 1.44, -3.42)], (1, 1, 1), 'gardenwall', 6, n=[0, 0, 1])
    quad(b, [(0.50, 1.44, -3.38), (3.15, 1.44, -3.38), (3.15, 1.56, -3.56), (0.50, 1.56, -3.56)], (0.92, 0.70, 0.68),
         'rooftiles', 0, uv=((0, 1), (3.0, 1), (3.0, 0), (0, 0)), n=[0, 0.8, 0.6])
    # ---------------- cypresses
    _cypress(b, 1.02, -4.35, 3.55, 0.34)
    _cypress(b, 2.10, -4.85, 3.05, 0.30)
    _cypress(b, 0.78, -4.9, 2.55, 0.26)
    # ---------------- wall corner + eave roof
    box(b, (0.665, 1.55, -1.71), (0.06, 2.6, 0.16), (0.55, 0.46, 0.55), 'stucco', 0, scale=0.8)
    quad(b, [(0.42, 2.42, -1.02), (1.62, 2.42, -1.02), (1.62, 2.90, -1.66), (0.42, 2.90, -1.66)], (0.98, 0.80, 0.72),
         'rooftiles', 0, uv=((0, 1), (2.4, 1), (2.4, 0), (0, 0)), n=[0.28, 0.72, 0.62])
    box(b, (1.02, 2.405, -1.00), (1.22, 0.055, 0.07), (0.42, 0.25, 0.17), 'wood_dark', 0, scale=0.7)
    # ---------------- facade wall
    quad(b, [(WALL_X0, WALL_Y0, WALL_Z), (WALL_X1, WALL_Y0, WALL_Z), (WALL_X1, WALL_Y1, WALL_Z), (WALL_X0, WALL_Y1, WALL_Z)],
         (1, 1, 1), 'facade', 0, n=[0, 0, 1])
    # cobble floor
    xs = np.linspace(-2.6, 2.6, 9); zs = np.linspace(-1.66, 3.6, 11)
    qx, qz = np.meshgrid(xs, zs)
    q = np.stack([qx, np.zeros_like(qx), qz], -1)
    uv = np.stack([(qx + 2.6) / 5.2 * 5.0, (qz + 1.66) / 5.26 * 5.0], -1)
    d2 = np.hypot((qx + 0.1) / 1.5, (qz - 0.5) / 1.7)
    pool = 0.50 + 0.62 * np.exp(-d2 * d2 * 1.4)
    cc = np.stack([pool * 1.12, pool * 0.94, pool * 0.80], -1)
    b.grid(q, cc, 'cobble', 0, n=np.broadcast_to([0, 1.0, 0], q.shape), uv=uv)

    # ---------------- arched window (emissive card + wood frame + shutters + flower box)
    card(b, (WIN_X, WIN_Y, WALL_Z + 0.012), 0.58, 1.02, (1, 1, 1), 'winarch', 6)
    wc = (0.46, 0.33, 0.25)
    for sx in (-1, 1):
        box(b, (WIN_X + sx * 0.305, 1.86, WALL_Z + 0.045), (0.055, 0.94, 0.07), wc, 'wood_dark', 0, scale=0.7)
    box(b, (WIN_X, 1.425, WALL_Z + 0.045), (0.66, 0.06, 0.09), wc, 'wood_dark', 0, scale=0.7)
    _arch_tube(b, WIN_X, 2.29, WALL_Z + 0.045, 0.305, 0.034, wc, 'wood_dark', 0)
    box(b, (WIN_X, 1.855, WALL_Z + 0.030), (0.036, 0.86, 0.05), wc, 'wood_dark', 0, scale=0.7)
    for yy in (1.70, 1.99):
        box(b, (WIN_X, yy, WALL_Z + 0.030), (0.58, 0.034, 0.045), wc, 'wood_dark', 0, scale=0.7)
    box(b, (WIN_X, 2.42, WALL_Z + 0.030), (0.030, 0.27, 0.045), wc, 'wood_dark', 0, scale=0.7)
    # stone sill
    box(b, (WIN_X, 1.385, WALL_Z + 0.09), (0.76, 0.065, 0.17), (0.96, 0.86, 0.76), 'stone', 0, scale=0.9)
    # shutters (flat panels with once-mapped texture, on dark backing)
    for (x0, x1) in ((WIN_X - 0.60, WIN_X - 0.34), (WIN_X + 0.34, WIN_X + 0.60)):
        box(b, ((x0 + x1) / 2, 1.86, WALL_Z + 0.030), (x1 - x0, 0.86, 0.035), (0.10, 0.16, 0.15), 'shutter', 0, scale=0.1)
        quad(b, [(x0, 1.43, WALL_Z + 0.052), (x1, 1.43, WALL_Z + 0.052), (x1, 2.29, WALL_Z + 0.052), (x0, 2.29, WALL_Z + 0.052)],
             (0.94, 0.96, 0.98), 'shutter', 0, n=[0, 0, 1])
    # flower box + geraniums
    box(b, (WIN_X, 1.275, WALL_Z + 0.14), (0.64, 0.15, 0.18), (0.92, 0.82, 0.78), 'terracotta', 0, scale=1.8)
    box(b, (WIN_X, 1.35, WALL_Z + 0.14), (0.58, 0.02, 0.13), (0.16, 0.12, 0.10), '', 0)
    for sx in (-0.22, 0.22):
        box(b, (WIN_X + sx, 1.24, WALL_Z + 0.06), (0.05, 0.09, 0.10), (0.30, 0.22, 0.18), 'wood_dark', 0, scale=0.7)
    for (px, py, pz, w_, t) in [(-0.93, 1.47, -1.46, 0.36, 'leaves'), (-0.67, 1.50, -1.43, 0.40, 'leaves'),
                                (-0.41, 1.47, -1.46, 0.36, 'leaves'), (-0.88, 1.52, -1.42, 0.32, 'flowers_red'),
                                (-0.67, 1.55, -1.40, 0.34, 'flowers_red'), (-0.46, 1.52, -1.42, 0.32, 'flowers_red'),
                                (-0.58, 1.45, -1.39, 0.24, 'flowers_pink'), (-0.80, 1.44, -1.40, 0.22, 'flowers_pink')]:
        card(b, (px, py, pz), w_, w_, (1, 1, 1), t, 0)
    # ---------------- sign
    box(b, (SIGN_P[0], SIGN_P[1], WALL_Z + 0.02), (0.56, 0.29, 0.03), (0.26, 0.18, 0.15), '', 0)
    card(b, (SIGN_P[0], SIGN_P[1], WALL_Z + 0.042), 0.54, 0.27, (1.10, 1.06, 0.96), 'sign', 0)
    # ---------------- wall lantern
    lx, ly, lz = LANTERN_P
    tube(b, [(lx, 2.02, WALL_Z + 0.01), (lx, 2.05, lz + 0.03), (lx, 2.02, lz), (lx, 1.985, lz), (lx, 1.975, lz)],
         0.013, (0.14, 0.13, 0.16), '', 0, sides=7)
    tube(b, [(lx, 2.02, WALL_Z + 0.02), (lx, 1.93, WALL_Z + 0.05), (lx, 1.91, WALL_Z + 0.09)], 0.008, (0.14, 0.13, 0.16), '', 0, sides=6)
    lathe(b, (lx, ly + 0.045, lz), [(0, 0.095), (0.022, 0.082), (0.055, 0.036), (0.085, 0.014), (0.10, 0.004)],
          (0.17, 0.15, 0.17), '', 0, sides=10)
    lathe(b, (lx, ly - 0.135, lz), [(0, 0.030), (0.012, 0.070), (0.028, 0.078)], (0.17, 0.15, 0.17), '', 0, sides=10)
    lathe(b, (lx, ly - 0.075, lz), [(0, 0.050), (0.03, 0.078), (0.09, 0.086), (0.145, 0.072), (0.165, 0.045)],
          (1.0, 0.96, 0.86), 'lantern', 6, sides=10, uv_repeat=(1.0, 1.0))
    for k in range(4):
        aa = k * pi / 2 + pi / 4
        px_, pz_ = lx + 0.086 * cos(aa), lz + 0.086 * sin(aa)
        tube(b, [(px_, ly - 0.082, pz_), (px_, ly - 0.02, pz_), (px_, ly + 0.098, pz_)], 0.008, (0.15, 0.13, 0.15), '', 0, sides=5)
    # ---------------- string lights
    _cable(b, (-1.25, 2.74, 0.20), (0.85, 2.62, -1.45), 0.22, 8, 1.0)
    _cable(b, (0.40, 2.80, -1.30), (2.10, 2.40, -3.30), 0.20, 7, 1.2)
    # ---------------- pergola beam + wisteria + leaves (near camera -> softened as foreground framing)
    box(b, (0.0, 2.66, 0.42), (3.6, 0.13, 0.16), (0.80, 0.76, 0.80), 'wood_dark', 0, scale=0.8)
    box(b, (0.0, 2.60, 0.44), (3.6, 0.03, 0.20), (0.36, 0.26, 0.24), 'wood_dark', 0, scale=0.8)
    for (px, py, w_, h_, t) in [(-0.56, 2.36, 0.20, 0.50, 'wisteria'), (-0.36, 2.42, 0.18, 0.42, 'wisteria'),
                                (0.52, 2.39, 0.20, 0.48, 'wisteria'), (0.36, 2.47, 0.16, 0.32, 'wisteria'),
                                (-0.10, 2.56, 0.36, 0.30, 'leaves'), (0.14, 2.57, 0.30, 0.26, 'leaves')]:
        card(b, (px, py, 0.40), w_, h_, (1, 1, 1), t, 0)
    # ivy on wall upper-left
    for (px, py, w_, h_) in [(-1.02, 2.46, 0.46, 0.52), (-0.86, 0.0, 0.0, 0.0)]:
        if w_ > 0:
            card(b, (px, py, WALL_Z + 0.08), w_, h_, (0.92, 0.94, 0.92), 'leaves', 0)
    card(b, (-1.10, 2.10, WALL_Z + 0.08), 0.42, 0.44, (0.90, 0.92, 0.90), 'leaves', 0)
    card(b, (-0.92, 2.70, WALL_Z + 0.09), 0.40, 0.34, (0.95, 0.95, 0.92), 'leaves', 0)
    return b


# ============================================================================ foreground props
def _surf_grid(a, rows):
    """rows=[(y,rx,rz,zoff)] -> q grid (len(rows), len(a), 3)."""
    return np.stack([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows])


def table(b):
    cx, cz = TABLE_C[0], TABLE_C[2]
    ty, r = TABLE_C[1], TABLE_R
    disc(b, (cx, ty + 0.002, cz), r, (1, 1, 1), 'tabletop', 0, axis=Y, sides=44, ring=5)
    a = np.linspace(0, 2 * pi, 49)
    ys = np.linspace(0, 1, 8)
    rows = []
    for v in ys:
        y = ty - v * 0.50
        rr = r * (1 + 0.012 * v + 0.018 * v * np.sin(v * 2.8))
        wave = 0.024 * v * np.sin(a * 9 + 0.8) + 0.011 * v * np.sin(a * 17 + 2.0)
        rows.append(np.stack([cx + (rr + wave) * np.sin(a), y + 0 * a + 0.012 * v * np.cos(a * 9 + 0.8),
                              cz + (rr + wave) * np.cos(a)], 1))
    q = np.stack(rows)
    uv = np.stack([np.broadcast_to((a / (2 * pi)) * 2.0, (len(ys), len(a))),
                   np.broadcast_to(ys[:, None] * 0.95 + 0.03, (len(ys), len(a)))], -1)
    sh = 0.70 + 0.26 * (1 - ys[:, None]) + 0.07 * np.sin(a[None, :] * 9 + 0.8) * ys[:, None]
    col = np.stack([sh * 1.04, sh * 0.98, sh * 0.90], -1)
    nn = np.stack([np.sin(a)[None, :] + 0 * ys[:, None], 0.20 + 0 * ys[:, None] * a[None, :], np.cos(a)[None, :] + 0 * ys[:, None] * a[None, :]], -1)
    nn = nn / np.linalg.norm(nn, axis=-1, keepdims=True)
    b.grid(q, col, 'tablecloth', 0, n=nn, uv=uv)
    # lace trim along the hem
    yv = ty - 0.50
    rows = []
    for v in (0.0, 0.45, 1.0):
        y = yv - v * 0.15
        rr = r * 1.035 + 0.022 + 0.02 * v
        wave = 0.022 * np.sin(a * 9 + 0.8) + 0.010 * np.sin(a * 17 + 2.0)
        rows.append(np.stack([cx + (rr + wave) * np.sin(a), y + 0 * a, cz + (rr + wave) * np.cos(a)], 1))
    q = np.stack(rows)
    uv = np.stack([np.broadcast_to((a / (2 * pi)) * 8.0, (3, len(a))), np.broadcast_to(np.array([0.0, 0.45, 1.0])[:, None], (3, len(a)))], -1)
    n2 = np.stack([np.sin(a), np.full_like(a, 0.05), np.cos(a)], 1)
    b.grid(q, (1.0, 0.95, 0.86), 'lace', 0, n=np.broadcast_to(n2, q.shape), uv=uv)


def flower_pot(b, base, scale=1.0, kind='red', seed=0):
    """Terracotta pot on a saucer with leafy geraniums / pink blossoms (RGBA cards)."""
    bx, by, bz = base
    s = scale
    lathe(b, (bx, by, bz), [(0.0, 0.105 * s), (0.015 * s, 0.105 * s), (0.03 * s, 0.075 * s), (0.09 * s, 0.082 * s),
                            (0.175 * s, 0.118 * s), (0.215 * s, 0.135 * s), (0.235 * s, 0.146 * s), (0.245 * s, 0.132 * s)],
          (0.98, 0.88, 0.84), 'terracotta', 0, sides=16, uv_repeat=(2.0, 1.0), cap_top=False)
    # soil
    disc(b, (bx, by + 0.232 * s, bz), 0.128 * s, (0.16, 0.11, 0.09), '', 0, axis=Y, sides=16, ring=2)
    rng = np.random.default_rng(seed + 3)
    for i in range(5):
        ang = -0.9 + i * 0.45
        dx, dz = np.sin(ang) * 0.05 * s, np.cos(ang) * 0.05 * s
        card(b, (bx + dx, by + (0.44 + rng.uniform(-0.02, 0.03)) * s, bz + dz), 0.42 * s, 0.36 * s,
             (0.96, 0.96, 0.94), 'leaves', 0, right=np.array([np.cos(ang), 0, -np.sin(ang)]))
    fl = 'flowers_red' if kind == 'red' else 'flowers_pink'
    for i in range(4):
        ang = -0.75 + i * 0.5
        dx, dz = np.sin(ang) * 0.07 * s, np.cos(ang) * 0.07 * s
        card(b, (bx + dx, by + (0.50 + rng.uniform(-0.01, 0.04)) * s, bz + dz + 0.02), 0.34 * s, 0.32 * s,
             (1, 1, 1), fl, 0, right=np.array([np.cos(ang), 0, -np.sin(ang)]))


def _berry(b, P, s=1.0, R=None):
    """Little lathe strawberry (point down)."""
    rows = [(-0.026 * s, 0.002 * s), (-0.020 * s, 0.014 * s), (-0.010 * s, 0.021 * s), (0.004 * s, 0.022 * s),
            (0.014 * s, 0.017 * s), (0.021 * s, 0.010 * s)]
    lathe(b, P, rows, (1.05, 1.0, 1.0), 'strawberry', 0, sides=9, R=R, cap_top=True)
    # green calyx
    lathe(b, P + np.array([0, 0.022 * s, 0]), [(0.0, 0.023 * s), (0.010 * s, 0.012 * s), (0.016 * s, 0.002 * s)],
          (0.36, 0.56, 0.26), '', 0, sides=7)


def cake(b, p=CAKE_P, stand=True, s=0.86):
    cx, ty, cz = p
    if stand:
        lathe(b, (cx, ty, cz), [(0.0, 0.095 * s), (0.012, 0.095 * s), (0.022, 0.040 * s), (0.045, 0.032 * s),
                                (0.062, 0.060 * s), (0.078, 0.215 * s), (0.088, 0.250 * s), (0.096, 0.252 * s)],
              (1.0, 0.95, 0.86), '', 0, sides=22)
        la = np.linspace(0, 2 * pi, 33)
        tube(b, np.stack([cx + 0.252 * s * np.sin(la), np.full_like(la, ty + 0.094), cz + 0.252 * s * np.cos(la)], 1),
             0.007, [1.0, 0.76, 0.30], '', 7, sides=6, caps=False)
    y0 = ty + 0.096
    tiers = [(0.200 * s, 0.115), (0.152 * s, 0.095), (0.104 * s, 0.082)]
    y = y0
    for k, (r, h) in enumerate(tiers):
        lathe(b, (cx, y, cz), [(0.0, r), (h * 0.3, r), (h * 0.7, r * 0.995), (h, r * 0.99)], (1, 1, 1), 'frosting', 0,
              sides=22, uv_repeat=(2.0, 1.0))
        disc(b, (cx, y + h + 0.002, cz), r * 0.99, (1, 1, 1), 'frosting', 0, axis=Y, sides=22, ring=3,
             uv_rect=(0.0, 0.25, 0.5, 0.75))
        # piped border pearls at the tier base
        la = np.linspace(0, 2 * pi, 25)
        tube(b, np.stack([cx + (r + 0.006) * np.sin(la), np.full_like(la, y + 0.012), cz + (r + 0.006) * np.cos(la)], 1),
             0.010, (0.99, 0.94, 0.85), '', 0, sides=6, caps=False)
        # strawberries around the top edge
        ns = [10, 7, 5][k]
        rng = np.random.default_rng(31 + k)
        for i in range(ns):
            aa = (i + 0.5) * 2 * pi / ns + rng.uniform(-0.1, 0.1)
            rr = r * (0.80 if k < 2 else 0.76)
            _berry(b, (cx + rr * np.sin(aa), y + h + 0.024 + rng.uniform(0, 0.006), cz + rr * np.cos(aa)),
                   1.05, R=rot(rng.uniform(-25, 25), 0, rng.uniform(-25, 25)))
        y += h
    # gold interlocked rings topper
    yt = y + 0.026
    for dx, tilt in ((-0.016, 22), (0.016, -22)):
        la = np.linspace(0, 2 * pi, 25)
        Rt = rot(0, 0, tilt)
        pts = np.stack([0.034 * np.cos(la), 0.034 * np.sin(la), 0 * la], 1) @ Rt.T + np.array([cx + dx, yt + 0.034, cz])
        tube(b, pts, 0.006, [1.0, 0.76, 0.30], '', 7, sides=6, caps=False)
    ball(b, (cx, yt + 0.078, cz), 0.011, [1.0, 0.9, 0.72], '', 7, res=8)


def plate_slice(b, center, ang=0.0, with_slice=True, show_berry=True):
    """Dessert plate with a wedge of cake (layers, frosting top, cream dollop, strawberry)."""
    px, py, pz = center
    lathe(b, (px, py, pz), [(0.0, 0.070), (0.006, 0.092), (0.014, 0.118), (0.019, 0.124), (0.024, 0.118)],
          (1.0, 0.96, 0.90), 'plate', 0, sides=20, uv_repeat=(1.0, 0.3))
    disc(b, (px, py + 0.013, pz), 0.112, (1, 1, 1), 'plate', 0, axis=Y, sides=20, ring=3)
    la = np.linspace(0, 2 * pi, 25)
    tube(b, np.stack([px + 0.124 * np.sin(la), np.full_like(la, py + 0.021), pz + 0.124 * np.cos(la)], 1),
         0.0045, [1.0, 0.76, 0.30], '', 7, sides=5, caps=False)
    if not with_slice:
        return
    Rz = rot(0, np.degrees(ang), 0)
    base = np.array([px, py + 0.018, pz])
    a0, a1 = np.radians(112), np.radians(172)
    aa = np.linspace(a0, a1, 7)
    rad = 0.097
    h = 0.064
    rr = np.linspace(0.004, 1.0, 4)[:, None] * rad
    AA = aa[None, :]
    X = rr * np.sin(AA); Z = rr * np.cos(AA)
    qtop = np.stack([X, np.full_like(X, h), Z], -1) @ Rz.T + base
    uvtop = np.stack([np.broadcast_to(np.linspace(0.05, 0.95, len(aa))[None, :], X.shape),
                      np.broadcast_to(np.linspace(0.9, 0.15, 4)[:, None], X.shape)], -1)
    b.grid(qtop, (1, 1, 1), 'frosting', 0, n=np.broadcast_to(Rz @ np.array([0, 1.0, 0]), qtop.shape), uv=uvtop)
    # outer arc wall
    qa = np.stack([np.stack([rad * np.sin(aa), np.zeros_like(aa), rad * np.cos(aa)], 1),
                   np.stack([rad * np.sin(aa), np.full_like(aa, h), rad * np.cos(aa)], 1)], 0) @ Rz.T + base
    n_arc = np.stack([np.sin(aa), np.zeros_like(aa), np.cos(aa)], 1)
    b.grid(qa, (1, 1, 1), 'cake_side', 0, n=np.broadcast_to(Rz @ n_arc, qa.shape),
           uv=np.stack([np.broadcast_to(np.linspace(0.05, 0.95, len(aa))[None, :], (2, len(aa))),
                        np.broadcast_to(np.array([1.0, 0.0])[:, None], (2, len(aa)))], -1))
    # radial cut faces
    lr = np.linspace(0.002, 1.0, 5) * rad
    for a_edge, sgn in ((a0, -1.0), (a1, 1.0)):
        qr = np.stack([np.stack([lr * np.sin(a_edge), np.zeros_like(lr), lr * np.cos(a_edge)], 1),
                       np.stack([lr * np.sin(a_edge), np.full_like(lr, h), lr * np.cos(a_edge)], 1)], 0) @ Rz.T + base
        ne = sgn * Rz @ np.array([np.cos(a_edge), 0.0, -np.sin(a_edge)])
        b.grid(qr, (1, 1, 1), 'cake_side', 0, n=np.broadcast_to(ne, qr.shape),
               uv=np.stack([np.broadcast_to(np.linspace(0.0, 0.45, 5)[None, :], (2, 5)),
                            np.broadcast_to(np.array([1.0, 0.0])[:, None], (2, 5))], -1))
    # cream dollop + berry on top
    dc = np.array([0.045, 0.0, 0.040]) @ Rz.T + base
    lathe(b, dc + np.array([0, h, 0]), [(0.0, 0.020), (0.012, 0.021), (0.024, 0.014), (0.032, 0.006)],
          (1.0, 0.96, 0.86), 'frosting', 0, sides=8, uv_repeat=(0.3, 0.3))
    if show_berry:
        _berry(b, slice_berry_pos(center, ang), 1.05)


def slice_berry_pos(center, ang=-0.35, h=0.064):
    Rz = rot(0, np.degrees(ang), 0)
    base = np.array([center[0], center[1] + 0.018, center[2]])
    dc = np.array([0.045, 0.0, 0.040]) @ Rz.T + base
    return dc + np.array([0, h + 0.030 + 0.018, 0])


def flute(b, base, h=0.145):
    bx, by, bz = base
    lathe(b, (bx, by, bz), [(0.0, 0.030), (0.006, 0.030), (0.012, 0.012), (0.020, 0.006), (0.028, 0.010),
                            (0.050, 0.024), (0.080, 0.032), (0.105, 0.034), (0.125, 0.030), (h, 0.027)],
          (0.88, 0.94, 0.96), 'goldtrim', 0, sides=12, uv_repeat=(1.0, 1.0))
    # champagne inside
    lathe(b, (bx, by + 0.030, bz), [(0.0, 0.010), (0.022, 0.022), (0.050, 0.029), (0.060, 0.031)],
          (1.0, 0.82, 0.42), 'plate', 0, sides=10, uv_repeat=(1.0, 0.3))
    la = np.linspace(0, 2 * pi, 13)
    tube(b, np.stack([bx + 0.027 * np.sin(la), np.full_like(la, by + h), bz + 0.027 * np.cos(la)], 1),
         0.0035, [1.0, 0.78, 0.34], '', 7, sides=5, caps=False)


def bottle(b, base):
    bx, by, bz = base
    lathe(b, (bx, by, bz), [(0.0, 0.044), (0.012, 0.046), (0.020, 0.045), (0.16, 0.045), (0.205, 0.036),
                            (0.255, 0.016), (0.275, 0.014), (0.278, 0.017)],
          (1.0, 1.0, 1.0), 'bottle', 0, sides=16, uv_repeat=(1.0, 1.0))
    lathe(b, (bx, by + 0.276, bz), [(0.0, 0.019), (0.020, 0.021), (0.045, 0.017), (0.062, 0.013)],
          [1.0, 0.75, 0.28], '', 7, sides=10)
    # label wrapped on the front
    aa = np.linspace(-0.80, 0.80, 11)
    rows = []
    for y in (0.070, 0.190):
        rows.append(np.stack([bx + 0.0465 * np.sin(aa), y + 0 * aa, bz + 0.0465 * np.cos(aa)], 1))
    q = np.stack(rows)
    uv = np.stack([np.broadcast_to((aa + 0.80) / 1.60, (2, len(aa))), np.broadcast_to(np.array([1.0, 0.0])[:, None], (2, len(aa)))], -1)
    nn = np.stack([np.sin(aa), np.zeros_like(aa), np.cos(aa)], 1)
    b.grid(q, (1.12, 1.08, 1.0), 'label', 0, n=np.broadcast_to(nn, q.shape), uv=uv)


def candle(b, base, h=0.16, lit=1.0):
    bx, by, bz = base
    # brass candlestick
    lathe(b, (bx, by, bz), [(0.0, 0.050), (0.010, 0.050), (0.018, 0.026), (0.032, 0.014), (0.075, 0.016),
                            (0.090, 0.034), (0.098, 0.036), (0.104, 0.022)], [1.0, 0.74, 0.30], '', 7, sides=14)
    # wax candle
    lathe(b, (bx, by + 0.100, bz), [(0.0, 0.022), (h, 0.021), (h + 0.004, 0.017)], (1.0, 0.92, 0.78), '', 0, sides=12)
    # drips
    for k, (aa, dl) in enumerate([(0.4, 0.05), (2.4, 0.035), (4.4, 0.06)]):
        px, pz = bx + 0.022 * np.sin(aa), bz + 0.022 * np.cos(aa)
        tube(b, [(px, by + 0.100 + h + 0.002, pz), (px * 1.0, by + 0.100 + h - dl * 0.5, pz), (px, by + 0.100 + h - dl, pz)],
             0.006, (1.0, 0.90, 0.76), '', 0, sides=5)
    # wick + flame (emissive teardrop)
    ty = by + 0.100 + h
    tube(b, [(bx, ty, bz), (bx, ty + 0.012, bz)], 0.0022, (0.10, 0.08, 0.07), '', 0, sides=4)
    if lit > 0.02:
        fl = 0.028 * (0.75 + 0.25 * lit)
        lathe(b, (bx, ty + 0.008, bz), [(0.0, 0.003), (fl * 0.35, 0.010), (fl * 0.75, 0.011), (fl * 1.25, 0.006), (fl * 1.7, 0.001)],
              (1.0, 0.86, 0.50), 'flame', 6 if lit > 0.55 else 10, sides=8)
        ball(b, (bx, ty + 0.008 + fl * 0.55, bz), 0.013, (1.0, 0.94, 0.70), 'flame', 6, res=7)
    # small brass dish under the stick
    disc(b, (bx, by + 0.008, bz), 0.062, [1.0, 0.74, 0.30], '', 7, axis=Y, sides=16, ring=2)


def placecard(b, P, yaw=0.0):
    px, py, pz = P
    R = rot(-16, yaw, 0)
    w_, h_ = 0.115, 0.074
    right = R @ np.array([1.0, 0, 0]); up = R @ np.array([0, 1.0, 0])
    c = np.array([px, py + h_ * 0.5 + 0.002, pz]) + up * (h_ * 0.5) + np.array([0, 0.022, 0])
    card(b, c, w_, h_, (1.06, 1.03, 0.96), 'card', 0, right=right, up=up)
    # little fold-back stand
    card(b, c - right * 0.004 + np.array([0, 0, -0.035]), w_, h_, (0.82, 0.78, 0.70), 'card', 0, right=right, up=up)


def petal(b, P, s=1.0, yaw=0.0):
    R = rot(-82, yaw, 0)
    c = np.array(P) + np.array([0, 0.002, 0])
    a_ = R @ np.array([1.0, 0, 0]); b_ = R @ np.array([0, 0, 1.0])
    q = np.array([[c - a_ * 0.016 * s - b_ * 0.010 * s, c, c + b_ * 0.012 * s],
                  [c + a_ * 0.016 * s - b_ * 0.010 * s, c, c + b_ * 0.012 * s]])
    b.grid(q, (0.96, 0.52, 0.50), '', 0, n=np.broadcast_to([0, 1.0, 0], q.shape))


def steam_wisp(b, P, t, alpha=0.0):
    pass


def build_fg(state):
    """state keys: marv(H, R, arms, head), destiny(H, R, arms, head), plate (xyz), slice_ang, slice_berry (bool),
    berry (world xyz or None), flame (0..1)."""
    b = Batch()
    table(b)
    m = state['marv']; d = state['destiny']
    am = ch.get_actor('M'); ad = ch.get_actor('D')
    # characters (behind props)
    ch.draw_marv_body(b, am, m['H'], m['R'], pose=m['arms'])
    ch.draw_destiny_body(b, ad, d['H'], d['R'], pose=d['arms'])
    # props on table
    cake(b, CAKE_P)
    bottle(b, (-0.40, 0.862, 0.00))
    flute(b, (-0.42, 0.862, 0.19))
    flute(b, (-0.30, 0.862, 0.09))
    candle(b, (0.02, 0.862, 0.44), h=0.15, lit=state.get('flame', 1.0))
    placecard(b, (0.34, 0.862, 0.44), yaw=-24)
    # strawberry bowl
    bowl_p = (-0.38, 0.862, 0.36)
    lathe(b, bowl_p, [(0.0, 0.042), (0.008, 0.048), (0.045, 0.080), (0.078, 0.090), (0.085, 0.084)],
          (1.0, 0.93, 0.82), 'plate', 0, sides=18, uv_repeat=(1.0, 0.5))
    rng = np.random.default_rng(11)
    for i in range(7):
        aa = i * 0.9
        rr = 0.016 if i == 6 else 0.044
        _berry(b, (bowl_p[0] + rr * np.cos(aa), bowl_p[1] + (0.098 if i == 6 else 0.082), bowl_p[2] + rr * np.sin(aa)),
               1.15, R=rot(90, rng.uniform(0, 360), 0))
    for i in range(9):
        petal(b, (rng.uniform(-0.34, 0.44), 0.864, rng.uniform(0.30, 0.47)), 1.0, rng.uniform(0, 360))
    # plate with slice (slides toward Destiny)
    pd = state.get('plate', (-0.15, 0.864, 0.17))
    plate_slice(b, pd, ang=state.get('slice_ang', -0.35), with_slice=True, show_berry=state.get('slice_berry', True))
    if state.get('berry') is not None:
        _berry(b, state['berry'], 1.05, R=rot(20, 0, 15))
    ch.draw_head(b, am, m['H'], m['R'], **m['head'])
    ch.draw_head(b, ad, d['H'], d['R'], **d['head'])
    return b
