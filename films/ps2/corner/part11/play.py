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

    if k=='attack':return face_camera(f)
    if k=='reveal':
        return A([2.31+.09*u,1.32,16.393]),A([2.38,1.05+.048*a,14.809]),67-5*a
    if k=='lapel':return shot('G',16,1.193,46,-.19+.08*a,.122,-8,.094,.008)
    if k in ('offer','weight'):
        return A([2.21+.171*a,1.27,16.27-.057*u]),A([2.387,1.10,14.76]),64
    if k=='lunch':return shot('X',-57,1.104,38,-.068,.042,-8,.114,.035)
    if k=='order':return shot('G',60,1.096,37,-.072,.022,-6,.104,-.041)
    if k=='double':
        P=parcel(f)
        return P+[.132-.061*a,.272,.52-.026*u],P,43
    if k=='duck':return A([2.205+.054*u,1.088,15.5]),A([2.55,1.145,14.909]),53
    if k=='lean':return A([2.74+.17*u,1.251,16.25]),A([2.97,1.121,14.78]),63
    if k=='sharing':return shot('S',-67,1.078,37,-.07,.049,-4,.099,.034)
    if k=='freeze':return shot('G',47,1.214,40,-.091,.055,7,.166,-.026)
    if k in ('sizing','beat'):
        slide=1 if k=='sizing' else -1
        return A([2.688+slide*.22*(a-.5),1.46,16.525]),A([2.689,1.109,14.877]),87
    if k=='terms':return shot('G',56,1.083,36,-.055,.028,5,.134,-.036)
    if k=='couple':return A([3.051+.095*u,1.358,16.133]),A([3.04,1.13,14.795]),66
    if k in ('counsel','verdict'):
        shift=.18*(a-.5)*(1 if k=='verdict' else -1)
        return A([1.798+shift,1.328,15.812]),A([1.785+shift*.16,1.124,14.776]),79
    if k=='christmas':return shot('M',51,1.092,39,-.065,.044,4,.087,-.044)
    if k=='why':return shot('G',-55,.97,37,-.039,.061,2,.056,.046)
    if k=='sidepieces':return shot('M',50.1,1.022,35,-.034,.018,.2,.091,-.042)
    if k=='burger':return shot('S',-66,1.069,38,-.093,.037,5,.096,.043)
    if k=='withdraw':
        return A([2.368-.060*a,1.161,15.87-.035*u]),A([2.23-.05*a,1.064,15.08]),54
    if k=='his':return shot('G',55,1.101,37,-.071,.034,6,.12,-.033)
    if k=='release':return shot('X',-48,1.106,40,-.136,.089,37,.060,.002)
    if k=='rest':
        return A([2.17-.212*a,1.305,15.969-.110*a]),A([2.087,1.019+.048*a,14.789]),84-22*a
    raise KeyError(k)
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
            if w not in cut[f]["visible"] and np.linalg.norm(r[:3]-pos)<.49:continue
            active.append(w)
    return active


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
    if cut[f]['id'] in ('attack','lunch','sharing','burger','why','release'):
        stage.ambient=(.661,.627,.619)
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
    pr["feet"].value = (feet + [[0, 0, 0, 0]] * 40)[:40]
    stage.ctx.enable(stage.gl.DEPTH_TEST)
    if depth > 1.28:
        terrace.cast([world, (auto, [0, 0, -3.1]), b, bg])
    else:
        pr["gardenVP"].write(mat([4.0, 0, 0], np.zeros((3, 3))).astype("f").tobytes())
        terrace.depth.use(2)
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
        "part11/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part11/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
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
    im.save("out/part11/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
