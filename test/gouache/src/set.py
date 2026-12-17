"""The night kitchen set: room, window, stove, shelf, table and props.

All surfaces carry painted maps and baked-looking vertex tint chosen from
the lamp (front right) and stove/window (background). Static geometry is
built once; steam billboards and falling snow are animated per frame.
"""
from math import pi

import numpy as np

from model import A, O, X, Y, Z, col, cos, ease, mix, norm, rx, ry, rz, sin, sat

WALL_Z = -0.98
TABLE_Y = 0.0


def uvimg(u0, u1, yi_top, yi_bot):
    """UVs for a quad [BL, BR, TR, TL] sampling an image with y=0 at the top."""
    return A([[u0, 1 - yi_bot], [u1, 1 - yi_bot], [u1, 1 - yi_top], [u0, 1 - yi_top]])


def quad_x(m, x0, x1, y0, y1, z, c, tex, uv, tag=0):
    m.quad([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], c, tex, tag=tag, uv=uv)


def quad_y(m, x0, x1, z0, z1, y, c, tex, uv, tag=0):   # z0 > z1 (z0 near camera)
    m.quad([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], c, tex, tag=tag, uv=uv)


def room(m):
    # Back plaster wall mapped once to the painted 512 map:
    # image coords cover x in [-0.55, 0.55], y in [0.05, 1.06].
    x0, x1, y0, y1 = -0.72, 0.72, 0.02, 1.12

    def wx(x):
        return np.clip((x + 0.55) / 1.10, 0.005, 0.995)

    def wy(y):
        return np.clip((1.06 - y) / 1.01, 0.005, 0.995)

    uv = A([[wx(x0), 1 - wy(y0)], [wx(x1), 1 - wy(y0)], [wx(x1), 1 - wy(y1)], [wx(x0), 1 - wy(y1)]])

    def wquad(xa, xb, ya, yb):
        uv = A([[wx(xa), 1 - wy(ya)], [wx(xb), 1 - wy(ya)], [wx(xb), 1 - wy(yb)], [wx(xa), 1 - wy(yb)]])
        quad_x(m, xa, xb, ya, yb, WALL_Z, "ffffff", "wall", uv)

    # wall built around the window opening so the night sky behind shows through
    WX0, WX1, WY0, WY1 = 0.035, 0.455, 0.250, 0.745
    wquad(x0, WX0, y0, y1)
    wquad(WX1, x1, y0, y1)
    wquad(WX0, WX1, y0, WY0)
    wquad(WX0, WX1, WY1, y1)

    # ceiling beam across the top, dark stained timber
    m.box([0.0, 0.972, -0.56], [1.9, 0.095, 0.15], [1.05, 0.92, 0.82], "wood_dark", scale=1.4)
    m.box([0.0, 0.921, -0.56], [1.9, 0.018, 0.11], [0.70, 0.60, 0.52], "wood_dark", scale=1.4)
    # a second joist further back, half in shadow
    m.box([0.0, 1.06, -0.86], [1.9, 0.075, 0.10], [0.62, 0.56, 0.52], "wood_dark", scale=1.5)
    # dark skirting where wall meets table line
    m.box([0.0, 0.045, WALL_Z + 0.03], [1.9, 0.09, 0.05], [0.58, 0.48, 0.42], "wood_dark", scale=1.4)


def window(m):
    x0, x1, y0, y1 = 0.035, 0.455, 0.250, 0.745
    # night scene behind the glass (emissive, animated snow in shader)
    uv = uvimg(0.0, 1.0, 0.0, 1.0)
    quad_x(m, x0, x1, y0, y1, WALL_Z - 0.02, "ffffff", "sky", uv, tag=6)
    # wooden frame in front of the wall
    zf = WALL_Z + 0.035
    frame_c = [1.15, 1.04, 0.92]
    m.box([(x0 + x1) / 2, y1 + 0.028, zf], [x1 - x0 + 0.11, 0.060, 0.085], frame_c, "wood_dark", scale=1.3)
    m.box([(x0 + x1) / 2, y0 - 0.028, zf], [x1 - x0 + 0.11, 0.060, 0.085], frame_c, "wood_dark", scale=1.3)
    m.box([x0 - 0.026, (y0 + y1) / 2, zf], [0.055, y1 - y0 + 0.02, 0.085], frame_c, "wood_dark", scale=1.3)
    m.box([x1 + 0.026, (y0 + y1) / 2, zf], [0.055, y1 - y0 + 0.02, 0.085], frame_c, "wood_dark", scale=1.3)
    # inner sill ledge
    m.box([(x0 + x1) / 2, y0 - 0.068, zf + 0.045], [x1 - x0 + 0.17, 0.032, 0.17], [1.24, 1.12, 0.98],
          "wood_dark", scale=1.5)
    # mullions
    m.box([(x0 + x1) / 2, (y0 + y1) / 2, zf], [0.024, y1 - y0, 0.05], [1.10, 1.0, 0.9], "wood_dark", scale=1.2)
    m.box([(x0 + x1) / 2, 0.505, zf], [x1 - x0, 0.024, 0.05], [1.10, 1.0, 0.9], "wood_dark", scale=1.2)

    # small ceramic jug on the sill (right side)
    m.lathe([0.375, y0 - 0.052, WALL_Z + 0.10],
            [(0.0, 0.030, 0.030), (0.012, 0.040, 0.040), (0.060, 0.043, 0.043), (0.082, 0.030, 0.030),
             (0.095, 0.034, 0.034), (0.105, 0.028, 0.028)],
            [0.86, 1.0, 1.04, 0.98, 1.06, 1.0], "ceramic", 12, 0.5, 0, tile=(1.0, 0.55))
    # a sprig in a little pot on the left of the sill
    m.lathe([0.085, y0 - 0.052, WALL_Z + 0.10],
            [(0.0, 0.024, 0.024), (0.014, 0.032, 0.032), (0.056, 0.040, 0.040), (0.060, 0.036, 0.036)],
            [0.9, 1.02, 1.04, 0.7], "ceramic", 10, 0.5, 0, tile=(0.6, 0.35))
    for j, (px, py, pz, ang) in enumerate([(0.07, 0.16, 0.06, 0.5), (0.095, 0.175, 0.03, 0.05), (0.115, 0.15, 0.07, -0.45)]):
        with m.at([px, y0 - 0.052 + py, WALL_Z + 0.10 + pz * 0.3], rz(ang * 70)):
            m.quad([[-0.018, 0.0, 0], [0.018, 0.012, 0], [0.010, 0.085, 0], [-0.012, 0.075, 0]],
                   [0.82, 0.96, 0.78], "leaf", tag=0)

    # curtains: two softly folded cloth panels on a rod
    def curtain_panel(xa, xb, mirror=1):
        rows, cols = 12, 9
        pts, cc, uvv = [], [], []
        for iy in range(rows):
            v = iy / (rows - 1)  # 0 top, 1 bottom
            yy = 0.725 - v * 0.545 + 0.012 * sin(v * 3.0 + 0.4) * (1 - v * 0.3)
            row, colr, uvr = [], [], []
            for ix in range(cols):
                u = ix / (cols - 1)
                xx = xa + (xb - xa) * u
                fold = 0.030 * sin(u * 2 * pi * 2.6 + 0.5 + 0.35 * v)
                widen = 1 + 0.10 * sin(v * pi) + 0.05 * v
                xx = xa + (xb - xa) * (0.5 + (u - 0.5) * widen)
                zz = -0.905 + fold
                row.append([xx, yy, zz])
                # fold shading + warm lamp side
                lit = 0.70 + 0.30 * (0.5 + 0.5 * cos(u * 2 * pi * 2.6 + 1.0 + 0.35 * v)) * (0.75 + 0.25 * u)
                colr.append([lit * 1.03, lit * 0.96, lit * 0.90])
                uvr.append([u, 1 - v])
            pts.append(row)
            cc.append(colr)
            uvv.append(uvr)
        P = A(pts)
        rows_n, cols_n = rows, cols
        idx = np.arange(rows_n * cols_n).reshape(rows_n, cols_n)
        i = idx[:-1, :-1].ravel()
        k = idx[:-1, 1:].ravel()
        faces = np.stack([i, k, k + cols_n, i + cols_n], 1)
        m.mesh(P.reshape(-1, 3), faces, A(uvv).reshape(-1, 2) * [1.0, 1.0], A(cc).reshape(-1, 3), "curtain", 0.45, 0)

    curtain_panel(-0.010, 0.075)
    curtain_panel(0.415, 0.500)
    # curtain rod
    m.tube([[x0 - 0.10, 0.775, -0.875], [x1 + 0.10, 0.775, -0.875]], 0.011, [0.92, 0.82, 0.62], "copper", 8, 0.4, 0,
           tile=(0.6, 0.2), ref=Y)
    for xe in [x0 - 0.115, x1 + 0.115]:
        m.ball([xe, 0.775, -0.875], 0.022, [1.15, 0.98, 0.68], "copper", 10, 0.5, 0, tile=(0.2, 0.2))


def stove(m):
    cx, cz = -0.275, -0.795
    # body
    m.box([cx, 0.285, cz], [0.30, 0.37, 0.23], [1.02, 0.94, 0.86], "iron", scale=1.7)
    # top plate
    m.box([cx, 0.482, cz + 0.008], [0.33, 0.028, 0.27], [1.30, 1.16, 0.98], "iron", scale=1.7)
    m.box([cx, 0.464, cz + 0.008], [0.34, 0.014, 0.28], [0.82, 0.72, 0.64], "iron", scale=1.5)
    # legs
    for sx in [-0.13, 0.13]:
        m.box([cx + sx, 0.048, cz + 0.08], [0.042, 0.10, 0.042], [0.62, 0.56, 0.52], "iron", scale=1.2)
    # fire door frame and glowing mouth
    m.box([cx, 0.245, cz + 0.118], [0.215, 0.165, 0.022], [0.86, 0.78, 0.72], "iron", scale=1.1)
    uv = uvimg(0.0, 1.0, 0.12, 0.88)
    quad_x(m, cx - 0.085, cx + 0.085, 0.198, 0.315, cz + 0.132, [1.0, 1.0, 1.0], "fire", uv, tag=2)
    # door latch
    m.box([cx + 0.125, 0.247, cz + 0.137], [0.022, 0.06, 0.014], [1.1, 0.95, 0.64], "copper", scale=2.0)
    # stove pipe going up behind the shelf
    m.tube([[cx - 0.085, 0.49, cz - 0.06], [cx - 0.115, 0.70, cz - 0.06], [cx - 0.115, 1.0, cz - 0.06]],
           0.046, [0.74, 0.67, 0.62], "iron", 10, 0.45, 0, tile=(1.2, 1.4))

    # kettle on the right of the top plate, spout toward camera-right
    kx, ky, kz = cx + 0.055, 0.497, cz + 0.015
    m.lathe([kx, ky, kz],
            [(0.0, 0.058, 0.058), (0.012, 0.074, 0.074), (0.055, 0.084, 0.084), (0.098, 0.078, 0.078),
             (0.122, 0.056, 0.056), (0.130, 0.050, 0.050), (0.134, 0.030, 0.030), (0.150, 0.022, 0.022),
             (0.162, 0.010, 0.010)],
            [0.86, 0.98, 1.12, 1.16, 1.06, 0.95, 1.0, 1.05, 0.92], "iron", 14, 0.5, 0, tile=(1.1, 0.8))
    # spout: up and toward the camera, ending beneath the curtains of steam
    m.tube([[kx - 0.020, ky + 0.070, kz + 0.062], [kx - 0.030, ky + 0.092, kz + 0.105],
            [kx - 0.034, ky + 0.112, kz + 0.130], [kx - 0.036, ky + 0.128, kz + 0.138]],
           [0.025, 0.021, 0.016, 0.012], [1.10, 1.08, 1.0, 0.9], "iron", 8, 0.5, 0, tile=(0.5, 0.5))
    # handle
    m.tube([mix([kx, ky + 0.09, kz], [kx, ky + 0.225, kz], u) + [0, 0.045 * sin(u * pi), 0]
            for u in np.linspace(0, 1, 9)], 0.010, [0.70, 0.64, 0.58], "iron", 6, 0.45, 0, tile=(0.4, 0.7), ref=X)

    # copper pot on the left
    px, py, pz = cx - 0.085, 0.497, cz + 0.03
    m.lathe([px, py, pz],
            [(0.0, 0.052, 0.052), (0.008, 0.062, 0.062), (0.070, 0.068, 0.068), (0.078, 0.064, 0.064)],
            [0.82, 0.95, 1.10, 1.05], "copper", 12, 0.5, 0, tile=(1.0, 0.6))
    m.tube([[px - 0.062, py + 0.062, pz], [px - 0.115, py + 0.075, pz + 0.005]], 0.010,
           [0.86, 0.72, 0.58], "copper", 6, 0.45, 0, tile=(0.4, 0.2))


KETTLE_SPOUT = A([-0.275 + 0.055 - 0.036, 0.497 + 0.132, -0.795 + 0.015 + 0.142])


def shelf(m):
    # plank shelf on the wall, left of the window
    sy, sz = 0.725, WALL_Z + 0.085
    m.box([-0.315, sy, sz], [0.36, 0.030, 0.155], [1.14, 1.02, 0.88], "wood_dark", scale=1.4)
    for bx in [-0.455, -0.18]:
        m.box([bx, sy - 0.047, sz - 0.02], [0.024, 0.075, 0.10], [0.82, 0.72, 0.62], "wood_dark", scale=1.2)

    def jug(x, base_y, z, scale, tone, tint, ofs=0.0):
        prof = [(0.0, 0.030, 0.030), (0.010, 0.042, 0.042), (0.062, 0.046, 0.046), (0.088, 0.032, 0.032),
                (0.102, 0.036, 0.036), (0.114, 0.030, 0.030)]
        prof = [(y * scale, a * scale, b * scale) for y, a, b in prof]
        m.lathe([x, base_y, z], prof, [tone * t for t in tint], "ceramic", 12, 0.5, 0,
                tile=(0.9, 0.5 * scale), ofs=(ofs, ofs * 0.7))

    # stoneware crocks and jars along the shelf
    jug(-0.465, sy + 0.015, sz + 0.005, 1.05, 0.94, [1.06, 0.92, 0.78], 0.0)
    jug(-0.385, sy + 0.015, sz + 0.018, 0.78, 0.86, [0.88, 0.88, 1.02], 0.35)
    jug(-0.255, sy + 0.015, sz + 0.01, 0.90, 0.98, [1.08, 0.94, 0.80], 0.6)
    jug(-0.20, sy + 0.015, sz + 0.02, 0.62, 0.82, [0.86, 0.96, 0.90], 0.2)
    # stack of bowls
    for k in range(2):
        m.lathe([-0.318, sy + 0.045 + k * 0.028, sz + 0.03],
                [(0.0, 0.028, 0.028), (0.012, 0.050, 0.050), (0.034, 0.058, 0.058), (0.038, 0.054, 0.054)],
                [0.86, 0.98, 1.08, 0.94], "ceramic", 12, 0.5, 0, tile=(0.7, 0.25), ofs=(0.1 * k, 0.5))

    # hanging copper pan and ladle on the wall above the shelf
    pz = WALL_Z + 0.07
    px, py = -0.325, 0.845
    m.tube([[px, py - 0.080, pz], [px, py + 0.080, pz]], 0.070, [1.24, 1.02, 0.72], "copper", 18, 0.4, 0,
           tile=(1.3, 1.3), ref=Z)
    m.tube([[px, py + 0.080, pz], [px + 0.005, py + 0.155, pz]], 0.012, [1.02, 0.84, 0.62], "copper", 7, 0.4, 0,
           tile=(0.25, 0.8))
    m.ball([px, py + 0.16, pz], 0.012, [0.7, 0.54, 0.4], "iron", 8, 0.5, 0)
    # ladle
    m.tube([[-0.46, 0.925, pz], [-0.46, 0.81, pz]], 0.008, [0.86, 0.80, 0.74], "iron", 6, 0.4, 0)
    m.lathe([-0.46, 0.79, pz + 0.012], [(0.0, 0.010, 0.010), (0.02, 0.030, 0.030), (0.048, 0.034, 0.034),
                                          (0.052, 0.030, 0.030)], [0.94, 1.02, 1.05, 0.85], "copper", 10, 0.5, 0,
            tile=(0.5, 0.35))


def hanging(m):
    """Herbs, garlic and chilies hanging from the beam."""
    # garlic braid left of the head
    gx, gz = -0.205, -0.560
    m.tube([[gx, 0.955, gz], [gx + 0.006, 0.82, gz + 0.004], [gx - 0.004, 0.66, gz]],
           0.007, [0.78, 0.68, 0.52], "wood_dark", 5, 0.45, 0, tile=(0.2, 0.5))
    for k, (dx, dy, dz, r) in enumerate([(-0.02, 0.76, 0.005, 0.023), (0.022, 0.73, 0.0, 0.022),
                                         (-0.018, 0.70, -0.004, 0.021), (0.02, 0.672, 0.003, 0.020),
                                         (0.0, 0.645, 0.0, 0.018)]):
        m.ball([gx + dx, dy, gz + dz], [r, r * 0.94, r * 0.9], [1.08, 1.0, 0.86], "ceramic", 9, 0.7, 0,
               tile=(0.3, 0.3))
    # chili string at the window's left corner
    cx, cz = 0.035, -0.555
    m.tube([[cx, 0.96, cz], [cx + 0.01, 0.80, cz + 0.005], [cx - 0.004, 0.63, cz]],
           0.005, [0.62, 0.50, 0.38], "wood_dark", 5, 0.45, 0, tile=(0.2, 0.5))
    rng = np.random.default_rng(9)
    for k in range(18):
        u = 0.22 + 0.74 * k / 17
        yy = 0.955 - 0.30 * u
        ang = rng.uniform(0, 2 * pi)
        dx = 0.020 * cos(ang) * (0.4 + 0.8 * u)
        dz = 0.014 * sin(ang)
        length = rng.uniform(0.030, 0.046)
        with m.at([cx + dx + 0.01, yy, cz + dz + 0.012]) as mm:
            mm.tube([[0, 0, 0], [0.004, -length * 0.5, 0.003], [0.006, -length, 0.001]],
                    [0.0075, 0.0085, 0.002], [rng.uniform(0.92, 1.18) * 1.0, 0.9, 0.82], "chili", 6, 0.55, 0,
                    tile=(0.2, 0.3))


def table(m):
    x0, x1, z0, z1 = -0.78, 0.78, -0.30, 0.78
    # painted tabletop map: x in [-0.60, 0.60] -> u, z in [-0.31, 0.55] -> image y
    def ux(x):
        return np.clip((x + 0.60) / 1.20, 0.0, 1.0)

    def vz(z):
        return np.clip((z + 31.0 / 100.0) / 0.86, 0.0, 1.0)

    uv = uvimg(ux(x0), ux(x1), vz(z1), vz(z0))
    quad_y(m, x0, x1, z0, z1, TABLE_Y, "ffffff", "wood", uv)
    # front apron / edge
    m.box([0.0, -0.03, 0.80], [1.56, 0.055, 0.04], [0.72, 0.60, 0.52], "wood_dark", scale=1.4)

    # cloth runner from under the mug toward the camera
    rx0, rx1, rz0, rz1 = -0.225, 0.165, -0.245, 0.56
    uv = uvimg(0.0, 1.0, 0.0, 1.0)
    runner_c = [[0.94, 0.88, 0.86], [0.98, 0.92, 0.88], [1.16, 1.06, 0.94], [1.18, 1.08, 0.96]]
    quad_y(m, rx0, rx1, rz0, rz1, TABLE_Y + 0.004, runner_c, "runner", uv)

    plate_bread(m)
    fruit_bowl(m)
    lamp(m)
    jam_jar(m)
    spoon(m)


def plate_bread(m):
    cx, cz = -0.015, 0.185
    # plate
    m.lathe([cx, TABLE_Y + 0.002, cz],
            [(0.0, 0.055, 0.055), (0.006, 0.078, 0.078), (0.017, 0.104, 0.104), (0.022, 0.108, 0.108),
             (0.020, 0.100, 0.100), (0.010, 0.086, 0.086)],
            [0.92, 1.0, 1.08, 1.12, 1.02, 0.8], "ceramic", 22, 0.55, 0, tile=(1.2, 0.35), ofs=(0.1, 0.3))
    # crusty loaf: a squashed, scored ellipsoid
    with m.at([cx - 0.012, TABLE_Y + 0.040, cz + 0.004], ry(24) @ rz(4)):
        prof = [(-0.060, 0.066, 0.034), (-0.040, 0.088, 0.046), (-0.008, 0.098, 0.052),
                (0.026, 0.094, 0.049), (0.052, 0.076, 0.038), (0.066, 0.050, 0.024), (0.070, 0.018, 0.010)]
        m.lathe(O, [(y, r * 0.96, r * 0.56) for y, r, _ in prof],
                [0.88, 1.0, 1.12, 1.08, 1.02, 0.92, 0.76], "bread", 16, 0.7, 0, tile=(1.5, 0.7))
    # two cut slices leaning at the front
    for k, (dx, dz, ang) in enumerate([(0.062, 0.045, 0.5), (0.088, 0.010, 0.8)]):
        with m.at([cx + dx, TABLE_Y + 0.040, cz + dz], ry(ang) @ rx(62)):
            m.lathe(O, [(-0.008, 0.050, 0.036), (0.0, 0.054, 0.040), (0.008, 0.050, 0.036)],
                    [0.86, 1.02, 0.9], "bread", 12, 0.7, 0, tile=(0.8, 0.5), ofs=(0.2 * k, 0.1))
    # knife resting on the plate rim: pale steel blade + dark wooden handle
    m.tube([[cx + 0.112, TABLE_Y + 0.032, cz - 0.040], [cx + 0.055, TABLE_Y + 0.042, cz - 0.008],
            [cx + 0.010, TABLE_Y + 0.050, cz + 0.022]], [0.004, 0.010, 0.014],
           [0.92, 1.0, 0.96], "flat", 4, 0.3, 0, tile=(0.2, 0.5))
    m.tube([[cx + 0.115, TABLE_Y + 0.031, cz - 0.043], [cx + 0.168, TABLE_Y + 0.022, cz - 0.076],
            [cx + 0.212, TABLE_Y + 0.014, cz - 0.104]], [0.010, 0.011, 0.009],
           [0.72, 0.66, 0.60], "wood_dark", 6, 0.5, 0, tile=(0.3, 0.3))


def fruit_bowl(m):
    cx, cz = 0.140, -0.052
    s = 0.94
    # painted bowl
    m.lathe([cx, TABLE_Y + 0.002, cz],
            [(y * s, r * s, r * s) for y, r, r2 in
             [(0.0, 0.036, 0.036), (0.006, 0.052, 0.052), (0.030, 0.076, 0.076), (0.056, 0.092, 0.092),
              (0.066, 0.094, 0.094), (0.062, 0.084, 0.084)]],
            [0.82, 0.96, 1.06, 1.12, 1.12, 0.72], "ceramic", 20, 0.55, 0, tile=(1.3, 0.45), ofs=(0.3, 0.1))
    # oranges
    for (dx, dy, dz, r, t) in [(-0.030, 0.072, 0.010, 0.030, 1.06), (0.025, 0.074, -0.006, 0.029, 1.0),
                               (0.010, 0.080, 0.032, 0.028, 1.10), (-0.006, 0.103, 0.010, 0.028, 1.12)]:
        m.ball([cx + dx, TABLE_Y + dy, cz + dz], r, [t * 1.02, t * 0.92, t * 0.74], "orange", 12, 0.7, 0)
    # one orange and a leaf on the cloth by the bowl
    m.ball([cx + 0.088, TABLE_Y + 0.028, cz + 0.070], 0.028, [1.06, 0.94, 0.76], "orange", 12, 0.7, 2)
    with m.at([cx + 0.066, TABLE_Y + 0.052, cz + 0.058], ry(35) @ rx(28)):
        m.quad([[-0.02, 0, 0], [0.02, 0.004, 0], [0.012, 0.05, 0], [-0.012, 0.045, 0]],
               [0.52, 0.74, 0.42], "leaf", tag=0)


def lamp(m):
    """Brass oil lamp with a glowing glass chimney: warm key light, right side."""
    x, z = 0.235, -0.115
    s = 0.72
    # brass base & stem
    base_prof = [(0.0, 0.060, 0.060), (0.010, 0.062, 0.062), (0.022, 0.046, 0.046), (0.034, 0.030, 0.030),
                 (0.050, 0.021, 0.021), (0.110, 0.019, 0.019), (0.128, 0.044, 0.044), (0.150, 0.052, 0.052),
                 (0.176, 0.048, 0.048), (0.184, 0.040, 0.040)]
    m.lathe([x, TABLE_Y + 0.002, z],
            [(y * s, r * s, r * s) for y, r, _ in base_prof],
            [1.22, 1.30, 1.16, 1.04, 0.98, 1.02, 1.18, 1.28, 1.20, 0.92], "copper", 14, 0.5, 0,
            tile=(0.9, 0.8))
    # burner
    m.lathe([x, TABLE_Y + 0.185 * s, z],
            [(0.0, 0.040 * s, 0.040 * s), (0.018 * s, 0.036 * s, 0.036 * s), (0.026 * s, 0.030 * s, 0.030 * s)],
            [0.88, 1.0, 0.82], "copper", 12, 0.5, 0, tile=(0.4, 0.3))
    # glass chimney (emissive warm)
    prof = [(0.014, 0.030, 0.030), (0.030, 0.044, 0.044), (0.070, 0.047, 0.047), (0.115, 0.038, 0.038),
            (0.155, 0.029, 0.029), (0.185, 0.024, 0.024)]
    m.lathe([x, TABLE_Y + 0.208 * s, z], [(y * s, r * s, r * s) for y, r, _ in prof],
            [1.08, 1.02, 0.96, 0.86, 0.66, 0.40], "lampglass", 16, 0.5, 2, tile=(1.0, 1.0))
    # flame
    fl = [(0.0, 0.007, 0.007), (0.010, 0.011, 0.011), (0.026, 0.010, 0.010), (0.044, 0.006, 0.006),
          (0.058, 0.001, 0.001)]
    m.lathe([x, TABLE_Y + 0.196 * s, z], [(y * s, r * s, r * s) for y, r, _ in fl],
            [1.0, 1.05, 1.05, 0.96, 0.82], "flame", 10, 0.6, 2, tile=(1, 1))


def jam_jar(m):
    x, z = 0.118, 0.290
    m.lathe([x, TABLE_Y + 0.002, z],
            [(0.0, 0.034, 0.034), (0.008, 0.038, 0.038), (0.052, 0.038, 0.038), (0.064, 0.031, 0.031),
             (0.078, 0.033, 0.033), (0.083, 0.029, 0.029)],
            [0.92, 1.04, 1.06, 0.94, 1.02, 0.84], "jam", 14, 0.55, 0, tile=(1.0, 0.8))
    # cloth cover on top
    m.lathe([x, TABLE_Y + 0.085, z],
            [(0.0, 0.034, 0.034), (0.008, 0.040, 0.040), (0.018, 0.036, 0.036), (0.021, 0.022, 0.022)],
            [1.04, 1.08, 0.98, 0.8], "curtain", 12, 0.55, 0, tile=(0.55, 0.22))


def spoon(m):
    pts = [[-0.170, TABLE_Y + 0.010, 0.030], [-0.130, TABLE_Y + 0.012, 0.052], [-0.090, TABLE_Y + 0.014, 0.072],
           [-0.052, TABLE_Y + 0.016, 0.092]]
    m.tube(pts, [0.004, 0.0045, 0.0045, 0.004], [1.0, 0.96, 0.90], "flat", 6, 0.5, 0, tile=(0.2, 0.5))
    m.lathe([-0.186, TABLE_Y + 0.008, 0.024],
            [(0.0, 0.008, 0.014), (0.004, 0.016, 0.024), (0.010, 0.018, 0.026), (0.014, 0.012, 0.02)],
            [1.04, 1.0, 0.92, 0.8], "flat", 10, 0.55, 0, tile=(0.25, 0.3))


def chair(m):
    # dark wooden chair back behind Bram, kept below his head so it reads as furniture
    for x in [-0.290, 0.130]:
        m.tube([[x, 0.0, -0.452], [x + 0.004, 0.28, -0.46], [x, 0.535, -0.465]], [0.024, 0.024, 0.022],
               [0.72, 0.82, 0.92], "wood_dark", 8, 0.45, 0, tile=(0.5, 1.4))
    m.tube([[-0.31, 0.515, -0.465], [-0.08, 0.548, -0.47], [0.15, 0.515, -0.465]], 0.027,
           [0.80, 0.86, 0.94], "wood_dark", 8, 0.45, 0, tile=(0.8, 0.5))
    for x in [-0.19, -0.06, 0.04]:
        m.tube([[x, 0.14, -0.455], [x, 0.465, -0.462]], 0.013, [0.70, 0.75, 0.82], "wood_dark", 6, 0.45, 0,
               tile=(0.3, 1.0))


def make(m):
    room(m)
    window(m)
    stove(m)
    shelf(m)
    hanging(m)
    table(m)
    chair(m)


def steam_plume(m, t, eye, origin, height, width, strength, phase=0.0, speed=1.0):
    """Three billboarded painted puffs rising and fading."""
    o = A(origin)
    to_eye = A([eye[0] - o[0], 0.0, eye[2] - o[2]])
    right = norm(np.cross(Y, to_eye))
    for k in range(3):
        ph = phase + k * 1.7
        drift = 0.5 + 0.5 * sin(t * 0.85 * speed + ph)
        base = o + Y * (height * (0.15 + 0.33 * k))
        sway = right * ((0.028 + 0.02 * k) * sin(t * 0.62 * speed + ph * 1.3) + 0.03 * (k - 1))
        ww = width * (0.75 + 0.36 * k)
        hh = height * 0.72
        ctr = base + sway
        p = np.array([
            ctr - right * ww * 0.5 - Y * hh * 0.5,
            ctr + right * ww * 0.5 - Y * hh * 0.5,
            ctr + right * ww * 0.5 + Y * hh * 0.5,
            ctr - right * ww * 0.5 + Y * hh * 0.5,
        ])
        uv = uvimg(0.0, 1.0, 0.0, 1.0)
        a = strength * (0.55 + 0.20 * k * 0.4) * (0.72 + 0.28 * drift) * (1.0 if k == 0 else 0.68)
        a *= 1.0 - 0.22 * k
        m.quad(p, [a, a, a], "steam", tag=4, uv=uv)


def animate(m, t, eye):
    # steam from the mug and the kettle
    steam_plume(m, t, eye, [-0.128, 0.095, -0.066], 0.20, 0.085, 0.80, 0.0, 1.0)
    steam_plume(m, t, eye, KETTLE_SPOUT + [0.0, 0.005, 0.0], 0.36, 0.16, 1.10, 1.4, 0.85)


def camera(t):
    u = t / 5.5
    s = ease(np.clip(u, 0, 1)) * 0.72 + u * 0.28
    eye = mix(A([0.045, 0.405, 1.840]), A([0.018, 0.382, 1.400]), s)
    aim = mix(A([0.030, 0.345, -0.30]), A([0.020, 0.330, -0.30]), s)
    return eye, aim, 37.0
