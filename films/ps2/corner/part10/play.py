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
        focus[1] = r[w][1]
        focus += dir * 0.047 + [-pan * cos(ang), y, pan * sin(ang)]
        return focus + dir * (d - push * u) + [0, up, 0], focus, fov

    if k=='lift':
        c=A(carry["camera"][1:])
        return c[:3]+[.019*u,.01*u,-.019*u],c[3:6]+[.003*u,.01*u,0],32
    if k=='traffic':
        return A([-.38+.12*u,1.695,3.57+.18*u]),A([2.15,1.51,9.52]),37
    if k=='left':
        return shot('G',-6,1.39,46,-.211,.04,5,.06)
    if k in ('stride','uniform'):
        mid=(r['M'][:3]+r['G'][:3])/2
        return mid+[.14-.21*u,.01,2.38-.12*u],mid+[0,-.283 if k=='uniform' else -.19,0],52
    if k=="heel":
        return A([-.073,.292,9.99]),A([-1.0,.151,9.34]),38
    if k in ('row','stand'):
        return A([3.97-.23*u,2.38-.12*u,16.04]),A([2.557,1.084,14.925]),76
    if k=='almost':
        return A([2.27+.11*u,1.346,16.132-.05*u]),A([2.393,1.087,14.69]),61
    if k=='bride':return shot("B",-9,1.94,47,-.34,.04,10,.16)
    if k=='offer':
        return A([.755+.103*u,1.658,16.59-.061*u]),A([.823,1.15,15.1]),95
    if k=='procession':
        return A([.49-.08*u,1.725,16.04+.11*u]),A([-.03,1.057,13.01+.84*u]),61
    if k=='sister':
        return A([-.04+.2*u,1.655,16.72]),A([-.11,1.382,15.08]),58
    if k=='chair':
        return A([1.267+.042*u,1.275,15.697-.07*u]),A([.851,.749,14.77]),57
    if k=='return':
        return A([.78-.12*u,1.66,15.941-.13*u]),A([.72,1.05,14.667]),86
    # azimuth, distance, field, vertical offset, eye height, arc, push, pan
    shotspec={
     "answer":("G",-8,1.16,39,-.068,.022,12,.14,-.024),
     "study":("M",9,1.31,39,-.105,.043,18,.268,.014),
     "and":("G",-27,.89,33,-.011,.03,-6,.059,-.029),
     "notes":("M",36,1.22,43,-.174,.017,7,.13,.021),
     "ache":("D",24,1.67,55,-.326,.115,7,.147,.093),
     "read":("M",-12,1.,34,-.03,.026,17,.14,-.012),
     "advice":("G",-11,1.14,36,-.057,.042,-16,.177,-.022),
     "school":("T",141,1.39,44,-.218,.026,-8,.14,.012),
     "saturday":("G",-4,1.04,34,-.029,.031,7,.113,-.028),
     "denim":("T",118,2.58,47,-.739,.19,7,.06,.021),
     "rules":("T",158,1.26,39,-.093,-.012,-10,.221,-.018),
     "reply":("X",-54,.94,36,-.036,.016,-8,.124,-.023),
     "rise":("P",164,1.43,54,-.164,.02,6,.081,-.047),
     "rehearse":("M",-24,.993,35,-.056,.019,7,.058,-.023),
     "notice":("M",-39,.892,33,-.047,.031,-8,.043,-.021),
     "sit":("M",-30,1.08,39,-.117,.021,-12,.165,-.036),
     "what":("D",45,1.054,36,-.065,.047,8,.108,.028),
     "was":("M",-40,1.046,34,-.036,.014,7,.169,-.026),
     "eyes":("D",53,.951,34,-.021,.055,-9,.171,.025),
     "save":("D",43,1.052,36,-.062,.03,8,.119,.034),
     "taken":("T",34,1.26,43,-.159,.006,7,.114,.018),
     "yeah":("M",-54,.995,38,-.05,.076,-6,.058,-.021),
     "question":("G",-34,1.04,35,-.037,.041,-9,.137,-.025),
     "hope":("M",2,1.02,34,-.037,.049,-21,.249,-.004)}
    return shot(*shotspec[k])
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
        if w=="T" and f<start["school"]:continue
        if w in cut[f]["visible"] or incamera(pos, aim, fov, r[:3]):
            # Keep camera-side extras outside the near plane and reserve the clear aisle.
            if w not in cut[f]["visible"] and np.linalg.norm(r[:3]-pos)<.49:continue
            active.append(w)
    return active


def heart_pose(f):
    if f>=25:return
    t=(f+1)/18
    return A(carry["heart"])+[.017*sin(t*4),.065*t,.009*t,-.0147*ease(f,15,25),11*t,34*t,-12*t]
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
    stage.ctx.enable(stage.gl.DEPTH_TEST)
    if depth > 1.28:
        terrace.cast([world, (auto, [0, 0, -3.1]), b, bg])
    else:
        pr["gardenVP"].write(mat([4.0, 0, 0], np.zeros((3, 3))).astype("f").tobytes())
        terrace.depth.use(2)
    # At a mid-film entry, match the depth state normally left by the previous screen pass.
    if f>=0:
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
        "part10/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part10/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
            heart=dict(columns="x y z radius pitch yaw roll".split(), start=start["lift"],
                       poses=[heart_pose(f).round(7).tolist() for f in range(25)]),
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
    im.save("out/part10/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
