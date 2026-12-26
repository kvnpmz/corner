"""Eight minutes in a small room. Metres in the coupe's own space: it stands at the origin facing +Z.

Marv drives at +X, Gus rides at -X, and Terry works on Gus's side. Everything the wash does is a
function of the frame and of named moments in cues.json.
"""
import numpy as np
from directions import when
from ensemble import hands
from model import A, mix, norm, rx, ry
from motion import ease
from pink_coupe import fittings
from pink_coupe.cabin import HIP
import paper

GLASS = A([-.7115, 1.125, -.085])           # where Gus's fist meets his window
KNOB = A([.088, .744, .410])
VENT = A([-.067, .921, .462])
TERRY = A([-1.42, -.22, .08])              # the gutter he stands in is lower than the pad
FACES = 100.                               # he stands towards Marv
BROW, PALM = A([0, .055, .107]), "R"       # the skin of his forehead from the middle of his head, and the hand that meets it
SPOT = (.16, 1.135)                        # z, y on the glass where Marv's side of the car saw him wave


def inputs():
    import street_life
    return ["library/vehicles/pink_coupe/v1/" + n for n in ("actors.glsl", "coupe.glsl", "rig.json", "maps.npz")] + \
        [paper.BOLD] + street_life.inputs()


def base(actor, frame, events, speech):
    if actor in "MG":
        s = 1 if actor == "M" else -1
        x = HIP[0] * s
        return dict(x=x, y=HIP[1], z=HIP[2], bx=-13., lx=x + .2, rx=x - .2, ly=.74, ry=.74, lz=.13, rz=.13, seat=1.)
    down = duck(frame)[0]
    aside = -.13 if frame >= when("shot.wave2.start") else 0.                      # clear of the pillar, seen from the dashboard
    return dict(y=TERRY[1] - .33 * down, z=aside, bx=30. * down, pitch=-16. * down)   # knees bent, face in the window


def e(f, a, b):
    return ease(f, a, b)


def keys(f, *rows):
    """Smooth passage through (frame, value) rows."""
    for (a, u), (b, v) in zip(rows, rows[1:]):
        if f < b:
            return u + (v - u) * e(f, a, b)
    return rows[-1][1]


# ---------------------------------------------------------------- what the wash does
def weather(f):
    """Where the gantry is, how much foam lies on each pane and what light is left inside."""
    m = {k: when("moment." + k) for k in ("spin", "front", "side", "shut", "deep", "clear", "sun")}
    z = keys(f, (m["spin"] + 8, 4.55), (m["front"], 3.0), (m["side"], 1.55), (m["shut"], .42), (m["deep"], .10),
             (m["deep"] + 70, -.22), (m["deep"] + 150, -1.7), (m["clear"] - 10, -3.4))
    screen = e(f, m["front"], m["front"] + 38)
    right = keys(f, (m["side"], 0.), (m["shut"] - 16, .92), (m["shut"], 1.))
    left = keys(f, (m["front"] + 20, 0.), (m["shut"] + 6, 1.))
    rear = e(f, m["shut"], m["deep"] + 20)
    gone = e(f, m["clear"], m["clear"] + 24)
    hidden = 1. if f >= when("shot.wave2.start") else 0.
    gloom = keys(f, (m["front"] + 4, 0.), (m["front"] + 34, .55), (m["shut"], .80), (m["deep"], 1.))
    near = float(np.exp(-((z - .5) / 1.15) ** 2))
    run = e(f, m["spin"], m["spin"] + 26) * (1 - e(f, m["clear"] - 24, m["clear"] - 4))
    turn = 9.3 * (f - m["spin"]) * (1 if f > m["spin"] else 0)
    back = keys(f, (m["sun"], 1.35), (m["sun"] + 20, -1.5)) if f >= m["sun"] else 9.
    hole = keys(f, (m["side"] + 10, .30), (m["shut"] - 4, 0.))
    return dict(z=z, turn=turn, run=run, lamp=1. if f >= m["spin"] - 6 else 0., gloom=gloom * (1. - hidden),
                sweepZ=back, churn=.85 * near * run, phase=.115 * (f - m["spin"]), flow=(f - m["spin"]) / 30.,
                dusk=float(np.clip(.15 * run + .75 * near * run + .35 * gloom, 0, 1)) * (1 - gone) * (1 - hidden),
                cover=(screen, left, max(right, hidden), rear),
                rinse=(gone, max(gone, hidden), max(e(f, m["clear"] + 6, m["clear"] + 30), hidden), hidden),
                gapAt=(SPOT[0], SPOT[1], hole, 1. if m["side"] <= f < m["shut"] else 0.),
                knock=fists(f),
                bonnet=(keys(f, (m["spin"] + 14, 2.6), (m["front"] + 14, .75)), max(gone, hidden),
                        max(gone, hidden), float(np.exp(-((z - 1.8) / 1.0) ** 2)) * run))


def thumps():
    return when("moment.thump1"), when("moment.thump2")


def fists(f):
    a = 0.
    for t in thumps():
        if f >= t:
            a = max(a, np.exp(-(f - t) / 4.5))
    return (float(GLASS[2]), float(GLASS[1]), float(a) if a > .01 else 0., 0.)


# ---------------------------------------------------------------- the printout and Gus's hands
def frame(toward, up=(0, 1, 0)):
    z = norm(A(toward, dtype=float))
    y = A(up, dtype=float)
    y = norm(y - (y @ z) * z)
    return np.column_stack((np.cross(y, z), y, z))


PAGE = {
    "read": (A([-.365, .955, .130]), frame((.05, .62, -.78))),
    "high": (A([-.372, 1.080, .015]), frame((.10, .10, -.99))),
    "lap": (A([-.372, .652, .110]), frame((.03, .985, -.17), (0, 0, 1))),
}


def slerp(R, Q, w):
    if w <= 0:
        return R
    if w >= 1:
        return Q
    from scipy.spatial.transform import Rotation, Slerp
    return Slerp([0, 1], Rotation.from_matrix([R, Q]))([w]).as_matrix()[0]


def page(f):
    """The sheet's middle, its axes, how much of its tail hangs, and how firmly each hand has it (left, right)."""
    m = {k: when("moment." + k) for k in ("lift", "lower", "drop")}
    steps = [("read", 0, 1), ("high", m["lift"], m["lift"] + 16), ("read", m["lower"], m["lower"] + 12),
             ("lap", m["drop"], m["drop"] + 18)]
    at, R = PAGE["read"]
    for name, a, b in steps:
        w = e(f, a, b)
        if w > 0:
            c, Q = PAGE[name]
            arc = A([0, .03, .02]) * np.sin(np.pi * w)
            at, R = mix(at, c, w) + arc, slerp(R, Q, w)
    # A breath of life in the paper.
    live = 1 - e(f, m["drop"], m["drop"] + 18)
    at = at + A([0, .0016 * np.sin(f * .071), .0012 * np.sin(f * .053 + 1)]) * live
    held = 1 - e(f, m["drop"] + 13, m["drop"] + 26)
    return at, R, 1 - e(f, m["drop"] + 2, m["drop"] + 16), held, held


def hold(side, at, R, y=-.05, inset=.012):
    """A hand pinching the sheet at one side edge, thumb to the reader."""
    s = -1 if side == "L" else 1                 # the reader's left edge is -x of the page
    inward = -s
    target = at + R @ A([s * (paper.W / 2 - inset), y, -.009])       # the sheet lies between thumb and finger
    fwd = R @ norm(A([inward * .62, .50, -.60]))
    palm = R @ norm(A([inward * .55, -.10, .80]))
    out = 1 if side == "L" else -1
    return hands.touching(side, target, [out * .55, -1., -.35], fwd, palm, "pinch", "pinch")


def pointing(f):
    """The right forefinger: it taps the red ring, and later runs down the DELUXE column. Weight and spot on the page."""
    t = when("moment.tap")
    w = e(f, t - 11, t - 2) * (1 - e(f, t + 34, t + 46))
    if w > 0:
        knock = max(0., np.sin((f - t) / 9. * np.pi)) * .014 * (t <= f < t + 18)
        return w, A([.088, -.092, .003 + knock])
    a, b = when("moment.trace"), when("moment.traced")
    return e(f, a - 12, a - 2) * (1 - e(f, b + 2, b + 16)), A([.066, keys(f, (a, .072), (b, -.050)), .003])


def rest(p, side):
    s = 1 if side == "L" else -1
    return hands.spec(p["P"]["wrist." + side], [s * .4, -1, -.4], *hands.hand_axes(p, side), "lap")


def gus(p, f):
    at, R, _, left, right = page(f)
    base = {side: rest(p, side) for side in "LR"}
    w, spot = pointing(f)
    point = hands.touching("R", at + R @ spot, [-.6, -1, -.2], R @ norm(A([-.42, .56, -.71])),
                           R @ norm(A([-.42, -.68, -.60])), "point", "index")
    moves = {"L": [(left, hold("L", at, R))], "R": [(right * (1 - w), hold("R", at, R)), (right * w, point)]}
    pound, palm = pounding(p, f), facepalm(p, f)
    if pound:
        moves["R"] = [(right * (1 - pound[0]), hold("R", at, R)), pound]
    if palm:
        moves[PALM] = [palm]
    arms = {side: hands.blend(base[side], *moves[side]) for side in "LR"}
    if max(left, right) > 0 or pound or palm:
        hands.repose(p, arms)
    p["page"] = at, R
    return p


def forehead(p):
    """The middle of his forehead and the way out of it."""
    head = p["R"]["head"]
    return p["H"] + head @ BROW, head @ norm(A([0, .2, .98]))


def facepalm(p, f):
    """His open hand on his forehead: it speeds up into the slap, and from then on it goes wherever his head goes."""
    t = when("moment.palm")
    if f < t - 9:
        return None
    s = 1 if PALM == "L" else -1
    spot, out = forehead(p)
    fwd = p["R"]["head"] @ norm(A([-s * .42, .90, -.18]))
    thick = hands.flesh(PALM, "flat", fwd, -out, -out, True)
    slap = hands.touching(PALM, spot + out * (thick - .002), [s * .45, -1, .35], fwd, -out, "flat", "palm")
    return min(1., (f - t + 9) / 9.) ** 1.7, slap, A([s * .02, -.02, .10])


def yelling(p, f):
    """A shout takes the whole face: the jaw drops about three times as far as it does in talk."""
    a, b = when("line.shout.start"), when("line.shout.end")
    if a <= f < b:
        p["talk"] = 2.9 * (1 - np.exp(-1.35 * p["talk"]))
        p["R"]["jaw"] = p["R"]["head"] @ rx(12. * p["talk"])
    return p


def pounding(p, f):
    """The right fist: up beside the glass, two blunt blows, then it stays there."""
    a, b = thumps()
    up, off = a - 19, when("moment.off")
    w = e(f, up, a - 4) * (1 - e(f, off, off + 14))
    if w <= 0:
        return None
    back = A([.135, .012, -.030])
    if f < a - 4:
        k = 1.
    elif f < a:
        k = 1 - ((f - a + 4) / 4.) ** 2
    elif f < b - 5:
        k = .92 * e(f, a + 1, b - 5)
    elif f < b:
        k = .92 * (1 - ((f - b + 5) / 5.) ** 2)
    else:
        k = .10 * np.exp(-(f - b) / 5.) * np.sin((f - b) * .9) ** 2
    at = GLASS + back * k
    blow = hands.touching("R", at, [-.35, -1, -.15], norm(A([-.10, 1., .16])), norm(A([-1., -.06, -.10])), "fist", "palm")
    return w, blow, A([0, .02, .03])


# ---------------------------------------------------------------- Marv's hands
def marv(p, f):
    wheel = {side: hands.spec(p["P"]["wrist." + side], [(1 if side == "L" else -1) * .39, -1, -.39],
                              *hands.hand_axes(p, side), "wheel") for side in "LR"}
    arms = {}
    t = when("moment.knob")
    w = e(f, t - 16, t - 3) * (1 - e(f, t + 24, t + 42))
    if w > 0:
        spin = np.radians(128 - 52 * e(f, t, t + 11))       # palm down and over: clockwise, so louder
        axis, up = A([-.12, -.28, .95]), A([0, 1., 0])
        fwd = norm(axis)
        side_ = norm(np.cross(up, fwd))
        over = np.cross(fwd, side_)
        palm = np.cos(spin) * side_ * .9 - np.sin(spin) * over
        arms["R"] = hands.blend(wheel["R"], (w, hands.touching("R", KNOB, [-.5, -1, -.25], fwd, palm, "pinch", "pinch"),
                                             A([-.02, .05, -.03])))
    if arms:
        hands.repose(p, arms)
    return p


# ---------------------------------------------------------------- Terry
def duck(f):
    """How far Terry has bent down to the window, 0..1, and how far he has turned his back."""
    a, b = when("moment.hello"), when("moment.bye")
    c = when("moment.again")
    down = e(f, a - 12, a) * (1 - e(f, b, b + 11)) + e(f, c - 12, c)
    away = e(f, b + 2, b + 18) * (1 - (1 if f >= when("shot.wave2.start") else 0))
    return down, away


def waving(p, f, down):
    """His right hand, open, beside his face, and plainly meant for somebody."""
    if down < .02:
        return
    R, head = ry(FACES), p["H"]                 # R turns his own axes, +X his left and +Z ahead, into the car's
    a = when("moment.hello") if f < when("shot.wave2.start") else when("moment.again")
    swing = np.sin((f - a) * 2 * np.pi / 15.) * e(f, a - 5, a + 3)
    elbow = head + R @ A([-.262, -.345, .12])
    fwd = R @ norm(A([-.08 + .40 * swing, 1., .06]))
    wrist = elbow + .235 * (R @ norm(A([-.02 + .22 * swing, 1., .10])))
    hi = hands.spec(wrist, R @ A([-.9, -1., -.2]), fwd, R @ A([.05, -.08, 1.]), "flat")
    base = hands.spec(p["P"]["wrist.R"], R @ A([-.4, -1., -.3]), *hands.hand_axes(p, "R"), "loose")
    hands.repose(p, {"R": hands.blend(base, (e(down, .25, .95), hi, R @ A([-.05, 0, .06])))})


def swivel(p, degrees):
    """Turn a finished figure as one piece about its own feet."""
    R, o = ry(degrees), A([p["P"]["root"][0], 0, p["P"]["root"][2]])
    move = lambda q: R @ (q - o) + o
    for k in ("S", "H", "origin"):
        if k in p:
            p[k] = move(p[k])
    for k in ("C", "seat"):
        if k in p:
            p[k] = R @ p[k]
    p["P"] = {k: move(v) for k, v in p["P"].items()}
    p["R"] = {k: R @ v for k, v in p["R"].items()}
    return p


def terry(p, f):
    down, away = duck(f)
    waving(p, f, down)
    return swivel(p, 138. * away) if away else p


# ---------------------------------------------------------------- the lens
def camera(f, shot):
    raise KeyError(shot["id"])
