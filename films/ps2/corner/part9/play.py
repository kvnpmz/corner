from business import *
from pathlib import Path
from sound import dump
import stage, sys


def setup(w, aa):
    global screen, cast, world, auto, focus
    assert w % 18 == 0
    screen = Screen(w, w * 16 // 9, aa)
    focus = Focus(screen)
    world = build()
    auto = coupe()
    cast = loadcast()
    bind(cast)


def data():
    global curves, lenses
    curves = {w: np.stack([motion(w, f) for f in range(N)]) for w in cast}
    lenses = [lens(f, s) for f, s in enumerate(cut)]


def rows_at(f):
    return {w: c[f] for w, c in curves.items()}


def person(b, w, f):
    return figure(b, w, f, rows_at(f), cast[w])


def lens(f, s):
    k = s["id"]
    u = (f - s["start"]) / s["duration"]
    a = ease(u, 0, 1)
    r = rows_at(f)

    def shot(w, az, d, fov, y=-0.009, up=0.03, slide=0, push=0.07, pan=0):
        ang = radians(az + slide * (u - 0.5))
        dir = A([sin(ang), 0, cos(ang)])
        focus = r[w][:3].copy()
        focus[1] = heights[w] + (focus[1] - heights[w]) * 0.35
        focus += dir * 0.047 + [-pan * cos(ang), y, pan * sin(ang)]
        return focus + dir * (d - push * u) + [0, up, 0], focus, fov

    if k == "arrival":
        return (
            mix([-2.57, 2.27, -7.65], [-1.42, 2.94, -6.61], u),
            A([-0.16, 1.08 + 0.52 * u, -1.25 + 1.59 * u]),
            47,
        )
    if k == "stride":
        z = r["M"][2]
        return A([0.34 - 0.45 * u, 0.905 + 0.52 * u, z + 3.62 - 0.5 * u]), A([0, 0.963 + 0.092 * u, z]), 43
    if k == "guest":
        return A([1.03 + 0.35 * u, 1.45 + 0.16 * u, 1.847]), A([1.613, 1.542 + 0.044 * u, 3.63]), 47
    if k == "survey":
        z = r["M"][2]
        return A([0.42 - 0.55 * u, 1.475, z + 2.278 - 0.16 * u]), A([-0.056 + 0.052 * u, 1.377, z]), 51
    if k == "count":
        return shot("G", -7, 1.04, 35, -0.043, -0.012, 7, 0.099)
    if k == "book":
        return shot("P", 143, 1.462, 39, -0.199 + 0.14 * a, 0.144 - 0.057 * a, -14, 0.242)
    if k == "priest":
        return shot("G", -17, 1.084, 35, -0.066, 0.006, -7, 0.078, -0.016)
    if k in ("sisters", "straighten"):
        return (
            (
                A([-1.82 + 0.586 * u, 1.37 + 0.171 * u, 3.39 + 0.41 * u]),
                A([-1.43, 1.325 + 0.075 * u, 5.52]),
                49,
            )
            if k == "sisters"
            else (A([-1.642 + 0.17 * u, 1.633, 4.162 + 0.113 * u]), A([-1.396, 1.559, 5.52]), 47)
        )
    if k == "look":
        return shot("M", -18, 1.14, 34, -0.026, 0.015, -13, 0.208, -0.025)
    if k == "talk":
        return shot("G", -30, 1.246, 37, -0.096, 0.067, 9, 0.191, -0.04)
    if k == "hear":
        return shot("M", -8, 0.974, 32, 0.009, 0.021, -8, 0.085, -0.021)
    if k == "hurt":
        return shot("G", -35, 0.886, 31, 0.002, 0.013, -5, 0.081, -0.024)
    if k == "consider":
        return shot("M", 21, 1.077, 34, -0.037, 0.015, 17, 0.241, 0.031)
    if k == "listen":
        return shot("G", -34, 0.903, 31, 0.005, 0.051, 3, 0.047, -0.025)
    if k == "heart":
        return shot("M", -25, 0.872, 32, 0.012, 0.016, -9, 0.198, -0.014)
    if k == "notice":
        return shot("D", 166, 1.203, 37, -0.047, 0.034, -18, 0.16)
    if k == "eat":
        return A([0.177 - 0.185 * u, 1.687, 6.502]), A([-0.752, 1.409 - 0.058 * a, 5.244]), 61
    if k == "mint":
        return shot("D", 108, 0.925, 35, -0.023, 0.101, -3, 0.037, 0.019)
    if k == "give":
        target = positions(f, r)[0]
        return target + [-0.158 + 0.204 * u, 0.092, -0.657 + 0.077 * u], target + [0, -0.015, 0], 43
    if k == "remember":
        return shot("D", 104, 0.882, 33, -0.058 + 0.056 * a, 0.116, -7, 0.084, 0.012)
    if k == "answer":
        return shot("M", -28, 0.883, 35, 0.008, 0.004, 8, 0.041, -0.014)
    if k == "seat":
        return shot("D", 104, 1.035, 37, -0.06, 0.121, -12, 0.13, 0.041)
    if k == "ours":
        return shot("G", -33, 1.09, 36, -0.058, 0.045, 8, 0.118, -0.056)
    if k == "here":
        return shot("D", 101, 0.99, 34, -0.012, 0.057, -13, 0.079, 0.039)
    if k == "weight":
        return shot("G", 3, 0.853, 38, -0.415 + 0.103 * a, 0.287, -12, 0.026, -0.024)
    if k == "how":
        return shot("G", -22, 0.962, 34, -0.112 + 0.097 * a, 0.066, -9, 0.105, -0.021)
    if k == "always":
        return shot("M", 35, 0.918, 34, 0.006, 0.013, 9, 0.132, 0.015)
    if k == "axis":
        return A([-0.387 + 0.092 * u, 1.723, 3.61 + 0.206 * u]), A([2.264, 1.477, 9.39]), 38
    if k == "find":
        return (
            A([1.116 + 0.175 * u, 1.584, 7.031 + 0.39 * u]),
            A([2.318 - 0.141 * u, 1.312 + 0.113 * u, 9.41]),
            46,
        )
    if k == "held":
        return shot("G", -1, 0.941, 32, 0.003, 0.013, 5, 0.241, 0.023)
    if k == "meet":
        return shot("X", 216, 1.02, 31, 0.009, 0.018, -11, 0.279, -0.016)
    if k == "lift":
        return shot("G", 1.5, 0.728, 32, 0.003, 0.013, 0.85, 0.022, 0.024)
    raise ValueError(k)


def incamera(pos, aim, fov, H):
    z = unit(aim - pos)
    x = unit(np.cross(z, [0, 1, 0]))
    d = H - pos
    depth = d @ z
    return depth > 0.075 and abs(d @ x) < 0.377 + (depth + 0.21) * tan(radians(0.5 * fov)) * 0.5625


def drawlist(f, cam):
    pos, aim, fov = cam
    active = []
    for w, r in rows_at(f).items():
        if w in cut[f]["visible"] or incamera(pos, aim, fov, r[:3]):
            active.append(w)
    return active


def heart_pose(f):
    if cut[f]["id"] != "lift":
        return None
    # Metres, in front of the plum lapel. Rising fast at first, still moving at the cut.
    t = (f - start["lift"]) / (N - start["lift"] - 1)
    rise = t * (1.52 - 0.52 * t)
    centre = curves["G"][f, :3] + [-0.078 - 0.004 * rise + 0.004 * sin(pi * t), -0.108 + 0.113 * rise, 0.152 + 0.009 * t]
    size = 0.0147 * ease(t, -0.20, 0.41)
    return np.r_[centre, size, -7 + 8 * t, -20 + 32 * t, 5 - 15 * rise]


def heart_mesh(batch, pose):
    """A little faceted garnet. A central cut, a light bevel and a darker girdle."""
    centre, radius = pose[:3], pose[3]
    rotation = rot(*pose[4:])
    half = [(0, .46), (.23, .73), (.48, .8), (.73, .74), (.93, .55),
            (1, .27), (.94, .02), (.76, -.24), (0, -1)]
    rim = A(half + [(-x, y) for x, y in half[-2:0:-1]])
    def ring(width, depth):
        return np.c_[rim * width, np.full(len(rim), depth)]
    for outer, inner, tint in [
        (ring(0, -.34), ring(1, -.08), [.56, .033, .129]),
        (ring(1, -.08), ring(1, .09), [.63, .051, .165]),
        (ring(1, .09), ring(.78, .32), [1.22, .142, .257]),
        (ring(.78, .32), ring(0, .41), [1.12, .082, .198]),
    ]:
        across = np.roll(inner, -1, axis=0)
        parts = [np.stack([outer, inner, across], axis=1),
                 np.stack([outer, across, np.roll(outer, -1, axis=0)], axis=1)]
        tri = np.concatenate(parts) @ rotation.T
        normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        valid = np.linalg.norm(normals, axis=1) > 1e-6
        vertices = centre + radius * tri[valid].reshape(-1, 3)
        normals = unit(normals[valid])
        glint = np.maximum(normals @ unit(A([.22, .52, 1.])), 0) ** 38
        colour = A(tint) + glint[:, None] * [0.38, .72, .57]
        batch.add(vertices, np.repeat(normals, 3, axis=0), np.zeros((len(vertices), 2)),
                  np.arange(len(vertices)), np.repeat(colour, 3, axis=0), m=7)


def render(f, custom=None, hide=""):
    b = Batch()
    bg = Batch()
    rows = rows_at(f)
    cam = lenses[f] if custom is None else custom
    pos, aim, fov = cam
    stage.direction = (0.87, 0.648, 0.76)
    stage.ambient = (0.506, 0.489, 0.5)
    stage.keycolor = (0.544, 0.484, 0.401)
    stage.warmth = 0.11
    active = [w for w in drawlist(f, cam) if w not in hide]
    feet = []
    front = cut[f]["visible"]
    depth = np.linalg.norm(aim - pos)
    pr["breeze"].value = f * 0.052
    for w in active:
        person(b if w in front or np.linalg.norm(rows[w][:3] - pos) < depth + 0.35 else bg, w, f)
        for pt in footprints(w, f, rows[w]):
            feet.append([*pt, 0.268])
    props(b, f, rows, active)
    if "G" in active and heart_pose(f) is not None:
        heart_mesh(b, heart_pose(f))
    pr["feet"].value = (feet + [[0, 0, 0, 0]] * 40)[:40]
    if depth > 1.28:
        terrace.cast([world, (auto, [0, 0, -3.1]), b, bg])
    else:
        pr["gardenVP"].write(mat([4.0, 0, 0], np.zeros((3, 3))).astype("f").tobytes())
        terrace.depth.use(2)
    # At a mid-film entry, match the depth state normally left by the previous screen pass.
    if f:
        stage.ctx.enable(stage.gl.DEPTH_TEST)
    shadow.cast([b, bg], aim)
    screen.start()
    camera(pos, aim, fov)
    world.draw()
    auto.draw([0, 0, -3.1])
    bg.draw()
    if depth < 2.8:
        focus.soften(0.0022 + 0.0052 * ease(2.8 - depth, 0.0, 2.2))
    b.draw()
    pic = screen.read()
    b.release()
    bg.release()
    return pic


def log():
    dump(
        "part9/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part9/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
            heart=dict(columns="x y z radius pitch yaw roll".split(), start=start["lift"],
                       poses=[heart_pose(f).round(7).tolist() for f in range(start["lift"], N)]),
            food=[np.round(positions(f, rows_at(f)), 6).tolist() for f in range(N)],
            show=[drawlist(f, lenses[f]) for f in range(N)],
        ),
    )


if __name__ == "__main__":
    w = int(os.getenv("W", "234"))
    cols = int(os.getenv("C", "6"))
    h = w * 16 // 9
    setup(w, 4)
    data()
    fs = list(map(int, sys.argv[1:])) or [(s["start"] + s["end"]) // 2 for s in shots]
    im = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * h))
    for i, f in enumerate(fs):
        print(f, cut[f]["id"], "".join(drawlist(f, lenses[f])), flush=True)
        im.paste(render(f), (w * (i % cols), h * (i // cols)))
    im.save("out/part9/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
