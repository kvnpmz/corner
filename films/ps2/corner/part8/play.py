from business import *
from pathlib import Path
from sound import dump
import stage, sys

B = json.load(open("part8/shots.json"))
shots = B["shots"]
N = B["frames"]
events = json.load(open("part8/performance.json"))
art = json.load(open("part8/articulation.json"))
T = anchored(events)
cut = [s for s in shots for _ in range(s["duration"])]
start = {s["id"]: s["start"] for s in shots}


def setup(w, aa):
    global screen, cast, world, car, driver, passenger, wheel, auto, lining, shop, van, glass
    assert w % 18 == 0
    screen = Screen(w, w * 16 // 9, aa)
    cast = {w: Actor(w) for w in "MG"}
    world = street()
    car, passenger, driver, wheel = cabin()
    auto = coupe()
    lining = liner()
    paper_art()
    shop, van, glass = location(), wagon(), hatch()


def service(f):
    t = f - T("back")
    return min(-77, t + 33) if t < -77 else t


def travel(f):
    z = 4.85 * ease(f, T("receipt", -66), T("receipt", 2)) + 4.8 * ease(f, T("back", -320), T("back", -273))
    v = min(1, max(0, (z - 0.15) / 4.78))
    return A([-1.36 + 1.36 * ease(v, 0, 1), 0, z]), np.arctan(1.36 * 6 * v * (1 - v) / 4.78)


def lead(f):
    return Z + 40 * ease(f, T("back", -335), T("back", -139))


def steer(f):
    return 18 * (pulse(f, T("receipt", -49), 9) - pulse(f, T("receipt", -20), 9))


def opening(f):
    return ease(f, T("back", -271), T("back", -259)) - ease(f, N - 12, N - 1)


def fantasy(f):
    return ease(f, T("grandkids", 16), T("grandkids", 53)) - ease(f, T("kiss", -4), T("kiss", 19))


def posekeys(w):
    # Look, pitch, tilt, smile, brow, lean. Pupils lead the head.
    if w == "M":
        return [
            (0, 13, 2, 0, 0, 0.33, 0),
            (6, 37, -7, -6, 0, 1.4, 1),
            (11, 40, -3, -4, 0.04, 1.24, 0.97),
            (T("what", 11), 47, 0, 0, 0, 0.55, 0.34),
            (T("destiny", 18), 45, 5, 4, 0.26, 0.81, 0.37),
            (T("eight", 13), 42, -3, 2, 0.06, 0.74, 0.22),
            (T("eight", 57), 30, 4, -4, 0.15, 0.65, 0.12),
            (T("three", 28), 8, -1, 1, 0.43, 0.19, 0),
            (T("double", 30), 3, 1, 1, 0.2, 0.01, 0),
            (T("buns", -29), 10, 1, 0, 0.12, 0.08, 0),
            (T("buns", 4), 51, 3, 5, 0.03, 0.95, 0.12),
            (T("seeds", 20), 47, 1, 6, 0, 0.11, 0.07),
            (T("he", -10), 39, 2, -2, 0, 0.16, 0.02),
            (T("he", 5), 54, -5, -5, 0, 1.2, 0.26),
            (T("same", 6), 52, 3, -3, 0.05, 0.97, 0.29),
            (T("guy", 38), 42, 2, 0, 0.19, 0.02, 0.05),
            (T("receipt", -26), 0, 0, 1, 0.37, 0.13, 0),
            (T("receipt", 8), 7, -3, 3, 0.52, 0.32, 0),
            (T("why", 3), 32, 1, 3, 0.23, 0.19, 0.05),
            (T("frame", 9), 44, -3, -4, 0.7, 0.86, 0.04),
            (T("there", 20), 6, -5, 3, 0.54, 0.71, 0),
            (T("grandkids", 15), 0, -6, 0, 0.74, 0.84, 0.04),
            (T("grandkids", 50), -4, 15, 0, 0.67, 0.37, 0.11),
            (T("grandma", 16), 11, 18, 3, 0.85, 0.48, 0.18),
            (T("grandma", 45), 21, -3, -4, 0.93, 0.78, 0.12),
            (T("kiss", 16), 42, 0, -2, 0.46, 0.31, 0.08),
            (T("years", 14), 48, -4, -6, 0.14, 1, 0.26),
            (T("years", 40), 40, 4, 3, 0.33, 0.72, 0.16),
            (T("years", 60), 42, 1, 3, 0.24, 0.37, 0),
            (T("back", -305), 1, 1, 0, 0.24, 0.3, 0),
            (T("back", -210), 45, 5, -4, 0.28, 0.31, 0.22),
            (T("back", -168), 17, 19, -4, 0.61, 0.61, 0.31),
            (T("back", -146), 0, 27, 1, 0.77, 0.14, 0.34),
            (T("back", -117), 6, 19, 3, 0.38, 0.39, 0.18),
            (T("back", -86), 2, 15, 3, 0.99, 0.81, 0.17),
            (T("back", -53), -15, 24, 6, 0.74, 0.4, 0.09),
            (T("back", -25), 26, 4, 1, 0.39, 0.24, 0.06),
            (T("back", -3), 48, 12, -3, 0, 0.18, 0.13),
            (T("back", 12), 52, -1, 2, 0.11, 0.77, 0.17),
            (T("burger", 9), 42, 9, 5, 0.09, 0.38, 0.14),
            (T("burger", 33), 54, 0, 3, 0.1, 0.82, 0.19),
            (T("car", 29), 43, 3, 0, 0.14, 0.18, 0.11),
            (T("suit", 12), 48, 10, 0, 0.17, 0.4, 0.18),
            (T("girlfriend", -14), 39, -2, -4, 0.56, 0.44, 0.04),
            (T("girlfriend", -7), 38, 5, -3, 0.49, 0.4, 0.07),
            (T("girlfriend", 2), 10, 3, 0, 0, 1, 0.16),
            (T("girlfriend", 17), -2, 17, 3, 0, 0.29, 0.26),
            (T("girlfriend", 39), 48, 1, -2, 0.02, 0.99, 0.22),
            (T("cab", 17), 51, -2, -5, 0.05, 0.43, 0.18),
            (N, 45, 2, 1, 0.32, 0.26, 0.07),
        ]
    return [
        (0, 52, 6, 0, 0, 0.02, 0.16),
        (5, 49, 5, 1, 0, 0.03, 0.17),
        (11, 7, -7, -9, 0, 1.29, -0.39),
        (19, -48, -3, -5, 0, 1.31, -0.15),
        (29, -54, 2, 2, 0, 0.93, 0.07),
        (T("destiny", 14), -53, 1, -2, -0.13, 0.41, 0),
        (T("eight", 8), -45, 4, 4, 0, -0.21, 0),
        (T("three", -30), -41, 0, 3, 0.11, 0.41, 0),
        (T("three", -13), -24, 4, 0, 0.31, 0.46, 0.08),
        (T("three", 7), 55, 4, -2, 0.17, 0.23, 0.22),
        (T("double", -5), 52, 2, -1, 0.04, 0.04, 0.21),
        (T("double", 42), 59, -1, -3, 0.1, 0.55, 0.32),
        (T("double", 95), 54, 5, 0, 0.09, 0.43, 0.22),
        (T("buns", 20), 7, 0, 0, 0, 0.11, 0),
        (T("seeds", 8), -5, 2, 2, 0.04, 0.01, 0),
        (T("he", 10), -35, 2, -3, 0, 0.19, 0),
        (T("ex", 18), -45, 3, -1, 0, 0.29, 0.02),
        (T("same", 16), -41, -2, 4, 0, 0.01, 0),
        (T("guy", 18), -47, 2, 3, 0.04, -0.29, 0.07),
        (T("guy", 48), -4, 1, 0, 0, 0.13, 0),
        (T("receipt", -34), 16, -1, 0, 0.06, 0.23, 0.09),
        (T("receipt", 12), 0, 2, 0, 0, 0.16, 0),
        (T("why", 7), -33, -2, -3, 0.07, 0.79, 0),
        (T("frame", 13), -36, 0, 1, 0.05, 0.55, 0),
        (T("there", -6), -24, 6, 3, 0.11, -0.12, -0.05),
        (T("there", 14), -3, 0, 1, 0.32, 0.02, 0),
        (T("grandkids", 40), -16, 5, -3, 0.06, 0.08, 0),
        (T("kiss", -16), -5, -2, 2, 0.01, 0.06, 0),
        (T("kiss", 18), -36, 1, 4, -0.11, 0.3, 0.12),
        (T("years", 40), -41, 3, -1, 0, 0.41, 0),
        (T("back", -341), -38, 1, -1, 0, 0.11, 0),
        (T("back", -320), 0, 0, 1, 0.06, 0.04, 0),
        (T("back", -286), 13, 2, 2, 0.01, 0.09, 0.03),
        (T("back", -258), 52, 13, -6, 0.04, 0.36, 0.45),
        (T("back", -215), 60, 7, -5, 0.21, 0.3, 0.37),
        (T("back", -184), -8, 18, 4, 0, 0.01, 0.19),
        (T("back", -168), -48, 12, 4, 0, 0.02, 0.28),
        (T("back", -116), -36, 4, 2, 0.24, 0.22, 0.04),
        (T("back", -28), 56, 8, -3, 0.03, 0.21, 0.42),
        (T("back", 3), 23, 18, 2, 0, 0.08, 0.11),
        (T("yeah", -3), -38, 0, 1, 0.03, 0.19, 0.04),
        (T("yeah", 9), -44, 4, 1, 0.11, 0.48, 0.08),
        (T("burger", 12), -33, 2, 0, 0.07, 0.02, 0.03),
        (T("car", -14), 2, 23, 4, 0.18, 0.08, 0.21),
        (T("car", 10), 1, 12, 2, 0.16, 0.24, 0.23),
        (T("car", 36), -32, 1, -2, 0.21, 0.4, 0.07),
        (T("suit", -11), -14, 17, 3, 0.11, 0.11, 0.12),
        (T("suit", 13), -12, 5, 0, 0.27, 0.32, 0),
        (T("suit", 37), -33, -3, 2, 0.38, 0.48, -0.02),
        (T("girlfriend", 21), -34, 1, 1, 0.22, 0.04, 0),
        (T("cab", -19), -36, 0, 2, 0.07, 0.14, 0),
        (T("cab", -3), 0, 0, 0, 0.05, 0.1, 0),
        (T("cab", 24), 2, 1, 0, 0.08, 0.12, 0),
        (N, 2, 0, 0, 0.04, 0.03, 0),
    ]


tracks = {w: posekeys(w) for w in "MG"}


def motion(w, f):
    m = w == "M"
    y, p, r, s, b, lean = keys(f, tracks[w])
    hits = [(e["start"], e["end"]) for e in events if e["speaker"] == w]
    nod = sum(pulse(f, a + 5, 4) + 0.59 * pulse(f, z - 6, 4) for a, z in hits)
    blink = max(
        pulse(f, T(k, o), d)
        for k, o, d in (
            [
                ("what", 6, 2.3),
                ("eight", 27, 2.2),
                ("three", 7, 2.5),
                ("buns", -19, 2),
                ("ex", 18, 2),
                ("guy", 17, 3),
                ("receipt", -31, 2),
                ("frame", -6, 2),
                ("grandkids", 36, 2.7),
                ("kiss", 11, 2.1),
                ("years", 37, 2.2),
                ("back", -264, 2.8),
                ("back", -179, 2),
                ("back", -113, 2.3),
                ("back", -40, 3),
                ("yeah", 16, 2),
                ("car", 25, 2.4),
                ("girlfriend", -8, 2.4),
                ("girlfriend", 23, 2),
            ]
            if m
            else [
                ("wait", 9, 2.2),
                ("eight", 3, 2.4),
                ("three", -11, 2.7),
                ("double", -8, 2.4),
                ("double", 64, 2),
                ("he", 4, 2.2),
                ("guy", -6, 3),
                ("receipt", -47, 2),
                ("why", -9, 2),
                ("there", -9, 5),
                ("grandma", 12, 2.2),
                ("kiss", -9, 2.6),
                ("back", -336, 2.4),
                ("back", -258, 2),
                ("back", -184, 2),
                ("back", -54, 2),
                ("back", 5, 2.3),
                ("burger", 27, 2.2),
                ("suit", -20, 2.1),
                ("cab", -12, 2.6),
            ]
        )
    )
    ahead = keys(f + 6, tracks[w])
    g = np.clip(0.29 * y + (ahead[0] - y) * 0.88, -20, 20) + sin(0.138 * f)
    v = np.clip(-0.47 * p + (p - ahead[1]) * 0.62, -15, 9)
    jolt = sum(
        0.023 * pulse(f, T(k, o), 4) - 0.008 * pulse(f, T(k, o + 8), 5)
        for k, o in [("receipt", 2), ("back", -274)]
    )
    tilt = -6 + lean * 13 + 100 * jolt
    twist = 0.19 * y
    dx = (
        0.105 * pulse(f, 7, 10)
        if m
        else 0.076
        * (
            ease(f, T("back", -281), T("back", -252))
            - ease(f, T("back", -205), T("back", -188))
            + 0.92 * pulse(f, T("back", -26), 19)
        )
    )
    H = A([(-0.42 if m else 0.42) + dx, 0.505 + 0.0024 * sin(0.088 * f + int(m)), -0.122]) + rot(tilt) @ [
        0,
        0.549,
        0,
    ]
    return [
        *H,
        tilt,
        twist,
        -dx * 65,
        p + nod * 1.84 + 0.55 * sin(f * 0.123),
        y + 0.66 * sin(0.072 * f),
        r,
        *art[w][f],
        s,
        blink,
        b,
        g,
        v,
    ]


def person(b, w, f):
    row = curves[w][f]
    H = A(row[:3])
    R = rot(*row[3:6])
    jaw, hiss, rnd, wide, sm, bl, br, g, v = row[9:]
    cast[w].head(
        b,
        H + [0, 0.027, 0],
        rot(*row[6:9]),
        jaw * (1.6 if w == "M" and f < 16 else 1),
        sm,
        bl,
        br,
        (g, v),
        hiss,
        0,
        rnd,
        wide,
    )
    suit(b, w, H, R, 0.006 * sin(f * 0.069))
    arms = []
    for s in [-1, 1]:
        trouser(b, w, -0.42 if w == "M" else 0.42, s)
        arms.append(armature(b, w, s, service(f), H, R, steer(f), fantasy(f)))
    return A(arms)


def lens(f, s):
    pos, aim, l = A(s["position"]), A(s["target"]), s["vfov"]
    u = ease(f, s["start"], s["end"])
    t = service(f)
    k = s["setup"]
    if k == "dash":
        pos += A([0.031, 0.003, -0.015]) * u
        aim += A([0.085, 0, 0]) * u
    if k == "rim":
        aim[1] -= 0.049 * u
    if s["id"] == "interrupt":
        pos = A([-0.104, 1.068, 0.333])
        aim = A([-0.342, 1.064, -0.10])
        l = 69
    if k == "menu":
        pos = A([0.758, 1.194, -0.271 + 0.084 * u])
        aim = A([1.53, 1.38 - 0.212 * u, 0.441 - 0.225 * u])
        l = 87 - 6 * u
    if k == "window":
        pos[1] = 1.065
        aim[1] += 0.017
        l = 44
    if k == "pay":
        pos = A([0.579, 1.099, -0.132])
        aim = A([1.082, 1.05 - 0.088 * u, 0.108 + 0.104 * u])
        l = 66 - 14 * u
    if k == "lane":
        if t > -310:
            pos = A([-3.98, 1.79, 3.402])
            aim = A([0.55, 1.06, 0.02])
            l = 65
        pos[2] -= u * 0.83
    if k == "window":
        pos[2] += 0.12 * u
    if k == "dream":
        if s["id"] == "keepsake":
            pos = A([-0.129, 1.139, 0.361])
            aim = A([-0.405, 1.004, -0.128])
            l = 52
        else:
            pos = A([-0.135, 1.103, 0.371])
            aim[1] -= 0.054 * u
            l = 70
    if s["id"] == "forward":
        pos = A([0.313, 1.115, 0.342])
        aim = A([0.416, 1.107, -0.158])
        l = 42
    if s["id"] == "brake":
        pos[2] += 0.084 * u
        pos[1] -= 0.054 * u
    if s["id"] == "go":
        pos[1] -= 0.055
        pos[2] = 0.217
        aim[1] = 1.084
        l = 42
    if s["id"] == "catch":
        l = 40
    if s["id"] == "resign":
        l = 42
        pos[0] += 0.067
    if s["id"] == "admit":
        pos[0] += 0.085
        l = 45
    if k in ["marv", "heart", "front", "gus", "dream", "plum"]:
        w = "M" if k in ["marv", "heart", "dream"] else "G"
        aim += 0.57 * (A(curves[w][f][:3]) - [(-0.42 if w == "M" else 0.42), 1.05, -0.18])
        pos = mix(pos, aim, 0.051 * u)
    if k == "serve":
        aim = bagpos(t)
        pos = A([0.625, 1.104, -0.309])
        l = 65
    if k == "pass":
        aim = bagpos(t)
        pos = aim + [0.012, 0.131, 0.319]
        l = 76
    if k == "slip":
        row = curves["M"][f]
        aim = ticket(t, A(row[:3]), rot(*row[3:6]))
        pos = A([-0.405, 1.11 - 0.045 * u, -0.034])
        l = 71 - 16 * u
    if k == "pocket":
        pos = A([-0.684, 1.016, 0.273])
        aim = A([-0.475, 0.856 - 0.045 * u, 0.028])
        l = 54
    if k == "four":
        aim = meal(t)
        pos = A([0.636, 1.138, -0.24])
        l = 49
    if k == "food":
        aim = meal(t)
        pos = aim + [-0.273, 0.14, 0.272]
        l = 47
    if k == "plum":
        aim[1] += 0.14 * ease(u, 0.28, 0.95) - 0.045
    return pos, aim, l


def data():
    global curves, lenses
    curves = {w: [motion(w, f) for f in range(N)] for w in "MG"}
    lenses = [lens(f, s) for f, s in enumerate(cut)]


def render(f, custom=None, hide=False):
    b = Batch()
    t = service(f)
    shift, bend = travel(f)
    k = cut[f]["setup"]
    ext = k == "lane" and custom is None
    pr["interior"].value = 0 if ext else 1
    pr["phase"].value = shift[2] * 0.88 + 0.07
    shade = ease(shift[2], 5.81, 8.95)
    stage.direction = (0.92 - 0.42 * shade, 0.55, 0.83)
    stage.ambient = (0.525, 0.506, 0.511)
    stage.keycolor = tuple(mix([0.52, 0.467, 0.416], [0.354, 0.332, 0.316], shade))
    stage.warmth = 0.22
    for w in "MG":
        person(b, w, f)
    row = curves["M"][f]
    props(b, t, A(row[:3]), rot(*row[3:6]))
    pos, aim, l = lenses[f] if custom is None else custom
    distance = lead(f) - shift[2]
    if distance < 10 and t < -302:
        for s in [-1, 1]:
            box(b, [0.69 * s, 0.633, distance - 1.862], [0.117, 0.084, 0.01], [1, 0.112, 0.057], m=6)
    shadow.cast(b, aim)
    screen.start()
    camera(pos, aim, l)
    pr["bend"].value = bend
    world.draw([0.12 - shift[0], 0, 105 - shift[2]])
    shop.draw(-shift)
    glass.draw(A([0, 0, opening(f) * 1.19]) - shift)
    van.draw(A([0, 0, lead(f)]) - shift)
    pr["bend"].value = 0.0
    if not hide:
        if ext:
            auto.draw()
        if not ext and k != "menu":
            car.draw()
        if not ext and k != "menu":
            lining.draw()
    for obj in [driver, passenger, wheel, b]:
        obj.draw()
    pic = screen.read()
    b.release()
    return pic


def log():
    dump(
        "part8/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[cut[f]["id"], *np.r_[p, t, l].round(6)] for f, (p, t, l) in enumerate(lenses)],
        ),
    )
    dump(
        "part8/animation.json",
        dict(
            columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY".split(),
            actors={w: np.round(c, 6).tolist() for w, c in curves.items()},
            inventory=[owners(service(f)) for f in range(N)],
            lane=[np.round(np.r_[*travel(f), lead(f), steer(f), opening(f)], 6).tolist() for f in range(N)],
            food=[
                np.round(
                    np.r_[
                        bagpos(service(f)), meal(service(f)), ticket(service(f), A(row[:3]), rot(*row[3:6]))
                    ],
                    6,
                ).tolist()
                for f, row in enumerate(curves["M"])
            ],
        ),
    )


if __name__ == "__main__":
    w = int(os.getenv("W", "270"))
    h = w * 16 // 9
    setup(w, 4)
    data()
    fs = list(map(int, sys.argv[1:])) or [(s["start"] + s["end"]) // 2 for s in shots]
    cols = int(os.getenv("C", "6"))
    im = Image.new("RGB", (cols * w, h * ((len(fs) + cols - 1) // cols)))
    for i, f in enumerate(fs):
        pic = render(f)
        ImageDraw.Draw(pic).text((4, 5), str(f), font=font(14), stroke_width=2, stroke_fill="black")
        im.paste(pic, (i % cols * w, i // cols * h))
    from storage import output
    im.save(output("out/part8/" + os.getenv("L", "test") + ".jpg"), quality=96)
