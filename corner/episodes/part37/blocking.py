"""The car sits on the origin, nose along +Z. Keep the phones in world space."""
from model import A, ry, rx, rz
from motion import ease
from directions import when
from math import sin


def inputs():
    return ["library/vehicles/pink_coupe/v1/" + n + ".glsl" for n in ("actors", "coupe")]


def prop(name, f):
    if name == "thread":
        # The handset comes up when he quotes the mail. It comes up again in
        # response to the vibration, never in anticipation of it.
        low = 1-ease(f,15,34)
        lift = (ease(f, "line.ask.end-3", "line.late.start+4")
                - ease(f, "line.third.end", "line.rush.end")
                + ease(f, "moment.buzz+3", "moment.buzz+16"))
        read = (ease(f, "line.noted.start-16", "line.noted.start")
                - ease(f, "line.second.start+2", "line.second.start+15"))
        scroll = ease(f, "line.pro.end-4", "line.pro.end+4") - ease(f, "line.pro.end+4", "line.pro.end+12")
        age = f-when("moment.buzz")
        haptic = .0035*sin(age*2.26)*(1-ease(age,4,10)) if age>0 else 0.
        settle = ease(f, "word.sender.defense", "line.sender.end+8")
        return (A([1.095-.041*lift-.082*low, 1.187+.214*lift-.038*low+.013*read+.019*scroll, .012+.048*lift-.116*low+haptic]),
                ry(-106+5*lift) @ rx(34-13*lift-6*scroll+4*low) @ rz(-7+3*ease(age,3,19)+settle))
    lift = (ease(f, "line.order.end-5", "line.said.start+5")
            - ease(f, "moment.send+5", "moment.send+22"))
    tap = ease(f, "moment.send-3", "moment.send") - ease(f, "moment.send", "moment.send+5")
    return (A([.61+.021*lift, .737+.335*lift-.007*tap, .054+.106*lift+.007*tap]),
            ry(42-10*lift) @ rx(45-34*lift+5*tap) @ rz(6))


def pane(f):
    return 1-ease(f, 21, 49)+ease(f, "moment.close", "moment.close+30")


def camera(frame, shot):
    # Look along Gus's sightline, a little off-axis so the handset has depth.
    center, spin = prop("thread", frame)
    push = ease(frame, "shot.inbox.start+4", "line.sender.end+16")
    eye = center + spin @ A([.022, .018, -.245])
    aim = center + spin @ A([0, -.0015*push, -.005])
    return eye, aim, 42 - 8.6*push


def base(actor, frame, events, speech):
    if actor == "G":
        return {"bx": 25*(1-ease(frame, 17, 45))}
