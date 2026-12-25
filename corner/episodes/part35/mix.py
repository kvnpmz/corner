"""Close voices, china behind us and road traffic filtered through the window."""
import numpy as np
import sound
from directions import when

GAIN = 0.0
RATE = 48000


def levels(e):
    return dict(pan=-.055 if e["speaker"] == "M" else .055)


def reflection(s, e, x):
    # First reflection from the window, with the high frequencies softened.
    y = sound.filt(x, [190, 2600])
    s.add("atmosphere", y, line=e["id"], offset=988, db=-44,
          pan=.29 if e["speaker"] == "M" else -.29, fade=.009)


def design(s):
    rng = np.random.default_rng(3506)

    def clock(seconds):
        return np.arange(round(seconds * RATE)) / RATE

    def air(n, low, high):
        return sound.filt(rng.normal(size=n), [low, high])

    s.add("atmosphere", air(s.samples, 93, 540), db=-47, pan=-.18, fade=.09)
    s.add("atmosphere", air(s.samples, 480, 2030), db=-58, pan=.24, fade=.19)

    # Cars pass the corner on wet paving. Leave the last exchange to the men.
    for f, sec, hz, pan, level in [(0, 3.6, 121, -.24, -41),
                                   (when("line.angle.start")-9, 4.1, 85, .26, -43),
                                   (when("line.embassy.start")-29, 3.3, 114, -.18, -40),
                                   (when("line.nice.start")-51, 4.9, 88, .23, -43),
                                   (when("line.thanks.end")-20, 3.4, 135, -.29, -43)]:
        t = clock(sec)
        u = t / sec
        phase = 2*np.pi*hz*t*(1.07-.085*u)
        motor = np.sin(phase) + .38*np.sin(phase*2) + .14*np.sin(phase*3)
        road = air(len(t), 160, 1050) + .19*air(len(t), 650, 2600)
        car = (road + .081*motor) / (1 + (5.8*(u-.42))**2)
        for side, weight in [(pan, 1-u), (-pan, u)]:
            s.add("atmosphere", weight*car, frame=f, db=level-5, pan=side, fade=.46)

    for f, hz, level in [(12, 1178, -48), (19, 1764, -53),
                          (when("line.shot.end")+1, 1243, -49),
                          (when("line.happy.end"), 1561, -51),
                          (when("line.gift.start")-9, 1082, -49)]:
        t = clock(.48)
        clink = air(len(t), 430, 4800)*np.exp(-135*t)
        for k, amp, decay in [(1, .32, 22), (2.37, .2, 29), (3.65, .1, 47)]:
            clink += amp*np.sin(2*np.pi*hz*k*t)*np.exp(-decay*t)
        s.add("foley", clink, frame=f, db=level, fade=.0017, pan=.37)

    for name in ["share", "read", "show", "raised", "back", "lower"]:
        t = clock(.48)
        cuff = (air(len(t), 310, 1500)+.13*air(len(t), 1800, 3700))*np.sin(np.pi*t/.48)**1.7
        s.add("foley", cuff, frame=when("cue."+name+".peak")-15, db=-48, pan=.12, fade=.014)

    for name in ["flick", "more", "last", "rewind"]:
        t = clock(.2)
        u = t/.2
        stroke = air(len(t), 490, 3050)*np.sin(np.pi*u)**1.2
        stroke += 1.3*air(len(t), 160, 700)*np.exp(-40*t)
        s.add("foley", stroke, frame=when("moment."+name)-3, db=-42, pan=.06, fade=.004)
