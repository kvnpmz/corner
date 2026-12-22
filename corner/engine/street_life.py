"""Painted walkers and cached traffic. Routes, lighting and timing belong to the scene."""

from contextlib import ExitStack
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import art
import numpy as np
from model import A, Mesh, align, norm, rx, ry, rz
from motion import ease

RIBS = "library/tex/corrugated.png"


def inputs():
    return [RIBS]


def upload(scope):
    """Supply any missing shared finishes and paint the three street maps."""
    shared = {"plaster", "grain", "cloth", "metal", "elm", "locks"} - scope.atlas.keys()
    if shared:
        from ensemble import maps

        library = maps.study()
        for name in sorted(shared):
            scope.map(name, library[name])
    p = art.Painter(2044)
    data = art.read(Path(__file__).resolve().parents[1] / RIBS)
    scope.map("ribs", p.mineral(data, 128, 0.125))
    n = 96
    y, x = np.indices((n, n))
    for name in ("skinwash", "thread"):
        w = p.wash(n, l=0.084) * p.wash(n, l=0.054)
        if name == "thread":
            w *= np.where((x % 13 < 2) | (y % 14 < 2), 0.82, 1.06)[:, :, None]
        scope.map(name, np.repeat(w, 3, axis=2))


IRON = "333042"
CREAM = "ffe3b4"


def box(m, x, y, z, w, h, d, c, t="plaster", tag=-18, rot=None, scale=1):
    m.box([x, y, z], [w, h, d], c, t, scale=scale, spec=tag, rot=rot)


def pole(m, a, b, r, c=IRON, t="metal", s=6):
    m.tube([a, b], r, c, t, s, 0.07, -18)


def cloth(i):
    return COATS[(i + (i // 9) * 2) % 9]


def cut(fn):
    @lru_cache(None)
    def build(*args):
        m = Mesh()
        fn(m, *args)
        packed = m.pack()
        for v in packed.values():
            v.flags.writeable = False
        return packed

    return build


def place(m, pack, at, R=None):
    p = m.pos + m.rot @ at
    r = m.rot if R is None else m.rot @ R
    # The leg segments stretch along Y, so transform normals by the inverse transpose.
    inverse = np.linalg.inv(r)
    for t, v in pack.items():
        out = v.copy()
        out[:, :3] = v[:, :3] @ r.T + p
        out[:, 3:6] = norm(v[:, 3:6] @ inverse)
        m.batches[t].append(out)


COATS = ["af452d", "17616d", "e3b04b", "813246", "415a7f", "ac8668", "64814f", "f7e9ce", "43395c"]
HAIR = ["432226", "26161d", "653a22", "b68148", "211823", "9e6541", "666060"]
SKIN = ["c8754d", "a76243", "e09967", "ea966d", "824531", "b67358", "f2ad76"]


@cut
def head(m, i):
    skin = SKIN[i % 7]
    hair = "ab7838" if i == 9 else HAIR[i % 7]
    m.lathe(
        [0, 0, 0],
        [
            (-0.121, 0.023, 0.038, 0, 0.046),
            (-0.104, 0.059, 0.074, 0, 0.021),
            (-0.065, 0.082, 0.088, 0, 0.015),
            (-0.015, 0.09, 0.102),
            (0.048, 0.087, 0.097),
            (0.092, 0.069, 0.076),
            (0.106, 0, 0),
        ],
        skin,
        "skinwash",
        sides=10,
        soft=0.08,
        spec=-18,
    )
    for s in (-1, 1):
        # Stepped brow, edge of socket, sclera, iris, cheek and ear.
        for x, y, z, w, h, c, tilt in [
            (0.035, 0.017, 0.097, 0.053, 0.012, hair, 9),
            (0.056, 0.018, 0.089, 0.023, 0.008, hair, -14),
            (0.034, 0.002, 0.098, 0.043, 0.015, "643324", 5),
            (0.033, 0.001, 0.100, 0.032, 0.009, "f7d8bc", 4),
            (0.03, 0.001, 0.102, 0.011, 0.012, "261520", 0),
            (0.041, -0.009, 0.096, 0.029, 0.004, "8a4837", -3),
            (0.048, -0.024, 0.091, 0.032, 0.008, skin, 19),
            (0.089, -0.024, 0, 0.024, 0.056, skin, 7),
        ]:
            box(m, s * x, y, z, w, h, 0.009, c, "skinwash", rot=ry(s * 17) @ rz(s * tilt))
    pole(m, [0, 0.012, 0.094], [0, -0.04, 0.123], [0.009, 0.017], skin, "skinwash", 5)
    box(m, 0, -0.048, 0.112, 0.03, 0.006, 0.012, "652f24", "skinwash")
    box(m, 0, -0.071, 0.105, 0.058, 0.009, 0.006, "512226", "skinwash")
    box(m, 0.003, -0.079, 0.103, 0.039, 0.006, 0.007, "bc6544", "skinwash")
    m.ball([0, 0.066, -0.012], [0.103, 0.064, 0.117], hair, "locks", 8, 0.02, -18)
    for j in range(12):
        a = 2 * pi * j / 12
        y = 0.04 - 0.05 * (1 - cos(a)) - (0.17 if i % 3 == 0 and i % 2 == 0 and cos(a) < 0.5 else 0)
        pole(
            m,
            [0.056 * sin(a), 0.103 + 0.013 * sin(j * 15), 0.057 * cos(a)],
            [0.097 * sin(a + 0.17), y + 0.011 * sin(1.7 * j), 0.11 * cos(a)],
            [0.051, 0.016],
            hair,
            "locks",
            5,
        )
    for s in (-1, 1):
        box(
            m, 0.047 * s, -0.024, 0.091, 0.041, 0.009, 0.01, "bd714f", "skinwash", rot=ry(21 * s) @ rz(17 * s)
        )
        box(m, 0.031 * s, 0.007, 0.104, 0.042, 0.004, 0.006, "552729", "skinwash", rot=ry(12 * s) @ rz(5 * s))
        box(m, 0.033 * s, 0.001, 0.106, 0.014, 0.011, 0.005, "3c1b1c", "skinwash")
        box(m, 0.032 * s, 0.003, 0.109, 0.004, 0.004, 0.002, "f4d2a9", "skinwash")
        for j in range(3):
            pole(
                m,
                [0.029 * s, 0.094 - 0.009 * j, 0.051 + 0.007 * j],
                [s * (0.072 + j * 0.008), 0.05 - 0.013 * j, 0.077 - 0.011 * j],
                [0.025, 0.007],
                hair,
                "locks",
                5,
            )
    if i == 7:
        m.lathe(
            [0, 0, 0],
            [(0.036, 0.106), (0.096, 0.108), (0.104, 0.132), (0.169, 0.127), (0.178, 0.01)],
            "ede3c8",
            "cloth",
            sides=9,
            spec=-18,
        )


@cut
def torso(m, i):
    c = cloth(i)
    m.lathe(
        [0, 0, 0],
        [
            (-0.072, 0.164, 0.123),
            (0.13, 0.142, 0.106),
            (0.38, 0.189, 0.127),
            (0.478, 0.21, 0.108),
            (0.528, 0.075, 0.071),
        ],
        c,
        "thread",
        sides=8,
        spec=-18,
        soft=0.09,
        tile=(2, 1.8),
    )
    pole(m, [0, 0.472, 0], [0, 0.61, 0.01], 0.067, SKIN[i % 7], "skinwash")
    for s in [-1, 1]:
        box(
            m,
            0.056 * s,
            0.457,
            0.106,
            0.093,
            0.154,
            0.022,
            CREAM if i % 2 else IRON,
            "thread",
            rot=rz(-s * 32),
        )
    box(m, 0, 0.032, 0, 0.332, 0.044, 0.248, IRON, "elm")
    if i == 7:
        box(m, 0, 0.113, 0.123, 0.268, 0.58, 0.023, "ece6cd", "thread")
        box(m, 0, 0.035, 0.145, 0.317, 0.052, 0.02, "a33829", "thread")


@cut
def arm(m, i, s):
    c = cloth(i)
    pole(m, [0, 0, 0], [0.043 * s, -0.284, -0.015], [0.074, 0.056], c, "thread")
    pole(m, [0.043 * s, -0.284, -0.015], [0.061 * s, -0.512, 0.081], [0.057, 0.043], c, "thread")
    m.ball([0.061 * s, -0.554, 0.088], [0.038, 0.067, 0.051], SKIN[i % 7], "skinwash", 6, 0.07, -18)
    if i == 0:
        for j in (-1, 1):
            pole(m, [0.061 * s, -0.555, 0.088], [0.072 * s, -0.692, 0.09 + j * 0.086], 0.008, IRON)
        box(m, 0.072 * s, -0.822, 0.09, 0.168, 0.307, 0.27, "dea95e" if s > 0 else "337677", "thread")
        box(m, 0.072 * s, -0.72, 0.09, 0.171, 0.023, 0.271, "faf0cf", "thread")


@cut
def shoe(m, i):
    box(m, 0, -0.038, 0.053, 0.124, 0.10, 0.257, "332129" if i % 3 else "e6c596", "elm")
    box(m, 0, -0.077, 0.053, 0.13, 0.027, 0.262, "291e29", "elm")


@cut
def pants(m, i, upper):
    c = ["393449", "6a5240", "354860"][i % 3]
    pole(m, [0, 0, 0], [0, -1, 0], [0.098, 0.073] if upper else [0.074, 0.06], c, "thread", 7)


def leg(m, i, hip, foot):
    dz = foot - hip
    k = (hip + foot) * 0.5 + norm(A([0, dz[2], -dz[1]])) * np.sqrt(max(0, 0.436**2 - dz @ dz / 4))
    for a, t, up in [(hip, k, True), (k, foot, False)]:
        d = t - a
        place(m, pants(i, up), a, align(-d) @ np.diag([1, np.linalg.norm(d), 1]))
    place(m, shoe(i), foot)


def walker(m, i, f, at, angle=0.0, *, still=False, period=32.0, sideways=None):
    """Walk from at along local +Z for f frames, or stand still.

    i (0..254) selects a look and a unique visibility tag. period is frames
    per stride. sideways(frame) is an optional local X offset in metres,
    sampled at successive planted feet as well as the current frame.
    """
    if not isinstance(i, (int, np.integer)) or not 0 <= i < 255 or period <= 0:
        raise ValueError("expected a walker ID in 0..254 and a positive period")
    size = 0.935 + 0.034 * (i % 5)
    stride = 1.14 + 0.097 * (i % 4)
    phase = f / period + 0.381 * i
    shift = sideways(f) if sideways else 0.0
    travel = 0.0 if still else size * stride * f / period
    starts = {k: len(v) for k, v in m.batches.items()}
    R = ry(angle)
    with m.at(A(at) + R @ [shift, 0.0, travel], R * size):
        hip = 0.908 if still else 0.909 + 0.021 * cos(4 * pi * phase)
        place(m, torso(i), [0, hip, 0])
        place(
            m,
            head(i),
            [0, hip + 0.662, 0.022],
            ry(11 * sin(0.063 * f + i) if not still else 12 * sin(0.03 * f)) @ rx(6 if still else 0),
        )
        for s in [-1, 1]:
            dx, h, dz = 0.0, 0.0, 0.074 * s
            if not still:
                u = (phase + (0.5 if s < 0 else 0)) % 1
                swing = ease(u, 0.5, 1)
                dz = stride * (0.25 - u + swing)
                h = 0.128 * max(0, -sin(u * 2 * pi))
                if sideways:
                    mid = f + period * (0.25 - u)
                    dx = ((1 - swing) * sideways(mid) + swing * sideways(mid + period) - shift) / size
            leg(m, i, A([0.091 * s, hip, 0]), A([0.091 * s + dx, 0.0905 + h, dz]))
            place(m, arm(i, s), [0.183 * s, hip + 0.426, 0], rx(51 * dz))
        # Reserve -81 through -335 for visible people. Exclude their shadows.
        for k, v in m.batches.items():
            for block in v[starts.get(k, 0) :]:
                block[:, 11] = -81 - int(i)
        m.lathe(
            [0.131, 0.004, -0.113], [(0, 0.21, 0.343), (0.001, 0, 0)], "766454", "plaster", sides=9, spec=-18
        )


@cut
def wheel(m, r):
    pole(m, [-0.082, 0, 0], [0.082, 0, 0], r, "1c1c29", "elm", 12)
    pole(m, [-0.088, 0, 0], [0.088, 0, 0], r * 0.62, "8b8683", "metal", 10)
    pole(m, [-0.092, 0, 0], [0.092, 0, 0], r * 0.33, IRON, "metal", 8)


@cut
def vehicle(m, kind, i):
    long = kind in ["tram", "truck"]
    van = kind == "van"
    w, h, d = {
        "tram": (2.48, 3.32, 12),
        "truck": (2.44, 3.52, 9.3),
        "van": (1.99, 2.38, 4.85),
        "car": (1.77, 1.42, 3.87),
    }[kind]
    body = ["9e3c2f", "2f6975", "edb83f", "465274", "e3d1ac", "45625c"][i % 6] if not van else "929297"
    top = d * 0.5
    cab = 2.06 if long else d * 0.62
    r = 0.443 if long else 0.32
    box(m, 0, 0.4, 0, w * 0.99, 0.29, d - 0.052, IRON, "metal")
    box(m, 0, h * 0.354, 0, w, h * 0.328, d, body, "plaster")
    box(m, 0, 0.497, top + 0.026, w * 0.99, 0.123, 0.089, "433640", "metal")
    box(m, 0, h - 0.071, 0, w * 0.974, 0.148, d - 0.11, body, "plaster")
    if kind == "truck":
        box(m, 0, h * 0.59, -1.03, w + 0.016, h * 0.818, d - cab + 0.014, "ccc2a7", "ribs")
        for s in (-1, 1):
            box(m, s * w * 0.505, h * 0.623, -1.04, 0.021, 0.47, d - cab, body)
    if van:
        box(m, 0, 1.59, -0.91, w + 0.012, 1.46, d - 1.808, body, "metal")
        for s in (-1, 1):
            box(m, s * 0.477, 1.6, -top - 0.023, 0.823, 0.65, 0.031, "27293c", "metal")
            box(m, s * 0.9, 0.79, -top - 0.064, 0.134, 0.52, 0.075, "dd271b", "grain")
        box(m, 0, 1.35, -top - 0.041, 0.029, 1.94, 0.03, IRON)
    glass = h * 0.72
    box(m, 0, glass, top - cab, w * 0.92, 0.38 * h, 0.12, "262133", "metal")
    for s in (-1, 1):
        x = s * (w * 0.48)
        for z in (top - 0.16, top - cab + 0.12):
            box(m, x, glass, z, 0.084, h * 0.46, 0.118, body)
        box(m, s * w * 0.34, h * 0.39, top + 0.025, 0.336, 0.142, 0.045, "ffe4a6", "grain", -32)
        box(m, s * w * 0.335, h * 0.39, -top - 0.025, 0.287, 0.128, 0.056, "c62e18")
        for z in (-top + 1, top - 0.92):
            place(m, wheel(r), [x, r, z])
        if long:
            place(m, wheel(r), [x, r, -top + 2.13])
        if kind == "tram":
            # The passengers stand inside the window posts, against a recessed interior.
            box(m, x * 0.73, glass, -0.91, 0.09, h * 0.42, d - 2.13, "243343", "metal")
            for j in range(8):
                box(m, x * 1.02, glass, top - 2.31 - j * 1.21, 0.12, 1.36, 0.092, body)
                place(
                    m,
                    head(3 + j % 4),
                    [x * 0.907, glass - 0.17 + j % 3 * 0.08, top - 2.93 - j * 1.21],
                    ry(90 * s),
                )
                box(
                    m,
                    x * 0.904,
                    glass - 0.485 + j % 3 * 0.08,
                    top - 2.93 - j * 1.21,
                    0.182,
                    0.421,
                    0.36,
                    COATS[j % 7],
                    "thread",
                )
        if kind == "car":
            box(m, x * 0.92, h * 0.68, -1.21, 0.12, 0.51, 1.39, "253046", "metal")
        box(m, x * 0.96, h * 0.443, -0.1, 0.039, 0.068, d - 0.25, CREAM)
    box(m, 0, 0.741, top + 0.057, 0.58, 0.163, 0.048, IRON, "metal")
    for j in range(4):
        box(m, 0, h * 0.375 + j * 0.048, top + 0.036, 0.671, 0.024, 0.033, IRON, "metal")
    place(m, head(i % 6), [0.38, glass + 0.026, top - 0.68], ry(-34 if van else -5))
    box(m, 0.38, glass - 0.31, top - 0.68, 0.419, 0.427, 0.268, COATS[i % 9], "thread")
    box(m, 0, 0.033, 0, w + 0.207, 0.011, d + 0.32, "36313b", "plaster")


def crowd(ctx, lens, meshes, *, size=(360, 640), min_pixels=15):
    """Count walker IDs visible through all supplied packed meshes, including occluders."""
    import moderngl as gl
    from look import view

    if min_pixels < 1:
        raise ValueError("min_pixels must be positive")
    vp = view(*lens, size[0] / size[1])[0]
    with ExitStack() as stack:
        fb = ctx.simple_framebuffer(size, components=1)
        stack.callback(fb.release)
        shader = ctx.program(
            vertex_shader="""#version 330
            uniform mat4 vp;
            in vec3 p;
            in float label;
            flat out float id;
            void main(){ id=label/255.; gl_Position=vp*vec4(p,1); }""",
            fragment_shader="""#version 330
            flat in float id;
            out float color;
            void main(){ color=id; }""",
        )
        stack.callback(shader.release)
        shader["vp"].write(vp.T.astype("f").tobytes())
        scope = ctx.scope(framebuffer=fb, enable_only=gl.DEPTH_TEST)
        stack.callback(scope.release)
        with scope:
            fb.clear()
            for mesh in meshes:
                if not mesh:
                    continue
                vertices = np.vstack(list(mesh.values()))
                if not len(vertices):
                    continue
                label = -80 - vertices[:, 11]
                label = np.where((label > 0) & (label <= 255), label, 0)
                data = np.column_stack((vertices[:, :3], label)).astype("f")
                with ExitStack() as draw:
                    buf = ctx.buffer(data)
                    draw.callback(buf.release)
                    vao = ctx.vertex_array(shader, [(buf, "3f 1f", "p", "label")])
                    draw.callback(vao.release)
                    vao.render()
            pixels = np.frombuffer(fb.read(components=1), np.uint8)
            return int(np.count_nonzero(np.bincount(pixels)[1:] >= min_pixels))
