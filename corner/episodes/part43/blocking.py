"""The coupe faces +Z. All timing comes from the dialogue and the cut."""
import numpy as np
from directions import when
from ensemble import hands
from model import A, norm, rx, ry, rz
from motion import ease

KNOB = A([.088, .744, .410])
LOCK = A([.952, .914, -.31])


def inputs():
    return ["library/vehicles/pink_coupe/v1/" + n for n in
            ("actors.glsl", "coupe.glsl", "rig.json", "maps.npz", "cabin.npz", "exterior.npz")] + [
        "engine/fonts/Inter-Bold.ttf", "audio/music/neon_drive.wav"]


def base(actor, frame, events, speech):
    if frame < when("moment.radio"):
        if actor == "M":
            return dict(bx=25*(1-ease(frame, 15, 35)))
        return
    if actor == "G":
        return dict(pitch=6*(1-ease(frame,"moment.pivot-26","moment.pivot-9")),bx=21*(1-ease(frame, "moment.pivot-26", "moment.pivot-9")))
    chin = (ease(frame,"moment.on+10","moment.on+29") - ease(frame,"moment.buzz","moment.buzz+10")
            + ease(frame,"moment.buzz+52","moment.buzz+63") - ease(frame,"moment.pivot","moment.pivot+20")
            + ease(frame,"moment.lift+3","moment.lift+16"))
    return dict(pitch=-10*chin,bx=-12 + 8*(1-ease(frame,"moment.on+6","moment.on+27")))


def pane(f):
    return 1-ease(f, "moment.radio", "moment.radio+18") + ease(f,"moment.close","moment.close+29")


def minute(f):
    if f < when("moment.on"):
        return 0
    if f < when("line.latest.start"):
        return 4
    if f < when("moment.six"):
        return 5
    return 6 if f < when("moment.seven") else 7


def phone(f):
    age = f-when("moment.buzz")
    lift = ease(age, 0, 16) - ease(f,"moment.six+3","moment.six+22")
    buzz = .0021*np.sin(age*2.1)*(1-ease(age,5,12))
    return (A([.605+.024*lift, .738+.326*lift, .045+.104*lift+buzz]),
            ry(42-8*lift) @ rx(44-31*lift) @ rz(4))


def camera(frame, shot):
    center, spin = phone(frame)
    return center + spin @ [.012,.009,-.209], center + spin @ [0,.002,-.005], 40


def key(f):
    twist = ease(f, 4, 11)-ease(f, 14, 22)
    out = ease(f, 17, 28)
    return LOCK + [.066+.118*out,.017*out,0], rx(64*twist)


def unlock(p,f):
    if f > 46:
        return p
    at, rot = key(f)
    grip = hands.touching("R", at, [.2,-1,-.6], rot @ [-1.,-.25,.12], rot @ [.22,-1,0], "pinch","pinch")
    return hands.repose(p, {"R": hands.blend(grip, (ease(f,27,46),hands.hang(p,-1)))})


def radio(p, f):
    wheel = {side: hands.spec(p["P"]["wrist." + side], [(1 if side == "L" else -1) * .39, -1, -.39],
                              *hands.hand_axes(p, side), "wheel") for side in "LR"}
    arms = {}
    t = when("moment.on")
    w = ease(f, t - 16, t - 3) * (1 - ease(f, t + 9, t + 25))
    if w > 0:
        spin = np.radians(128 - 52 * ease(f, t, t + 11))       # palm down and over: clockwise, power switch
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



def driver(p,f):
    if f < when("moment.on+28"):
        return radio(p,f)
    buzz = when("moment.buzz")
    if buzz-14 <= f <= when("moment.six+31"):
        center, rotation = phone(f)
        arm = hands.spec(center + rotation @ [.066,-.117,.036], [.34,-1,.98],
                         rotation @ [-.412,.91,.1], rotation @ [0,0,-1], "slab")
        hold = ease(f,buzz-14,buzz)-ease(f,"moment.six+20","moment.six+31")
        wheel = hands.spec(p["P"]["wrist.L"], [.39,-1,-.39], *hands.hand_axes(p,"L"), "wheel")
        hands.repose(p, {"L":hands.blend(wheel,(hold,arm,[.05,.015,-.04]))})
        turn = rotation @ rz(49) @ rx(-1) @ rotation.T
        for j in range(1,4):
            name = f"finger1-{j}.L"
            p["R"][name] = turn @ p["R"][name]
        p["R"], p["P"] = hands.rig.solve(world=p["R"],origin=p["P"]["root"])
    if f >= when("moment.seven"):

        switch = ease(f,"moment.close-18","moment.close-1")
        # Left fingers cup the flat front, thumb behind. The right hand
        # drops toward the centre console to work the window switch.
        at, rot = trophy(f)
        a = np.deg2rad(49)
        hand = hands.spec(at + rot @ [.074,-.073,-.028],[.65,-1,-.35],
                          rot @ [-np.cos(a),.14,np.sin(a)],rot @ [-np.sin(a),.05,-np.cos(a)],"cup")
        hand["thumb"] = A([2,36,21])
        press = hands.spec([.17-.06*switch,.77-.07*switch,.12+.04*switch], [-.46,-1,-.4],
                           [-.33,-.15,.91], [-.37,-1,0], "point")
        hands.repose(p, {"L":hand,"R":press})
        for j in range(1,4):
            name = f"finger1-{j}.L"
            p["R"][name] = rot @ ry(-28 if j==1 else -13 if j==2 else 8) @ rot.T @ p["R"][name]
        p["R"],p["P"] = hands.rig.solve(world=p["R"],origin=p["P"]["root"])
    return p


def trophy(f):
    up = ease(f,"moment.lift","moment.lift+17")
    return A([.537,.684+.401*up,.077-.043*up]),ry(71)
