"""What the software should check about this film, and what is on purpose."""
from characters import terry

CAST = {"T": terry}
HIDDEN = {
    "open": "We look down at the printout with Gus's own eyes",
    "list": "Gus's own eyes again, only his hands and the page",
    "tag": "Only the loyalty card on the dash",
    "front": "Only the windscreen as the foam arrives",
    "dial": "Only Marv's hand at the radio",
    "hood": "Only the rinsed hood in the daylight",
}
PRINCIPAL = {"wave": "G"}
UNAUDITED = {"T": "He is only ever seen through the car's window, from the chest up"}

MIN_SEPARATION_DB = -3          # the last five seconds are Skyline at full voice; check_stems guards the talk before it


def check_stems(events, stems):
    """The radio stays under the talk, the thumps land on contact, and Skyline waits for the last word."""
    import numpy as np
    from directions import require, when
    level = lambda x: 10 * np.log10(max(1e-12, float(np.mean(np.square(x, dtype=float)))))
    turn = round(when("moment.knob")) * 1600
    around = stems["atmosphere"] + stems["foley"] + stems["music"]
    for e in events:
        a, b = e["startSample"], e["endSample"]
        gap = level(stems["dialogue"][a:b]) - level(around[a:b])
        require(gap > (7 if e["id"] == "shout" else 9), e["id"], f"only {gap:.1f} dB above everything else")
    require(events[-1]["id"] == "shout" and events[-1]["endSample"] < turn, "shout", "finish before the knob turns")
    require(level(stems["music"][:turn]) < -28 and level(stems["music"][turn + 24000:]) > -19, "music",
            "keep the radio low until the knob, then let Skyline out")
    for name in ("thump1", "thump2"):
        at = round(when("moment." + name)) * 1600
        hit = np.abs(stems["foley"][at - 4800:at + 4800]).max(1)
        first = int(np.argmax(hit > hit.max() * .3)) - 4800
        require(0 <= first < 800, name, f"starts {first} samples from the contact")


def seen(play, f, point):
    """Where a point falls in the 720 by 1280 picture."""
    import numpy as np
    import look
    x, y, _, w = look.view(*play.lenses[f], 9 / 16)[0] @ np.r_[point, 1.]
    return (1 + x / w) * 360, (1 - y / w) * 640


def skin(play, k, f, centre, radius):
    """Every corner of somebody's mesh near a point."""
    import numpy as np
    q = np.concatenate([v[:, :3] for v in play.person(k, f)[1].pack().values()])
    return q[np.linalg.norm(q - centre, axis=1) < radius]


def pane_x(y):
    """How far out the side glass stands at a height."""
    return .84 - (y - .99) * .13 / .28


def check(play):
    """What the story stands on: the wave is seen, the fist stops at the glass, the palm lands on his forehead,
    Marv drives and the brushes stay outside."""
    import numpy as np
    import blocking as b
    import washbay
    from directions import require, when
    from ensemble import hands
    from model import Mesh
    at = lambda name: round(when(name))
    if "cast" not in vars(play):
        play.make_cast(reuse_maps=True)
    require(play.events[-1]["id"] == "shout" and play.events[-1]["speaker"] == "G", "shout", "Gus has the last words")
    for f in range(at("moment.hello") + 6, at("moment.bye") - 3, 5):
        p = play.pose("T", f)
        face, glove = seen(play, f, p["H"]), seen(play, f, p["P"]["wrist.R"] + [0, .07, 0])
        edge = min(seen(play, f, b.page(f)[0] + [0, y, 0])[0] for y in (-.1, 0, .1))
        require(15 < glove[0] < face[0] < edge - 40 and 500 < face[1] < 720 and 500 < glove[1] < 720, f,
                f"Terry's face {face} and glove {glove} belong in the window, clear of the page at {edge:.0f}")
    f = at("line.waved.start") + 16
    require(b.duck(f)[1] > .95 and b.page(f)[0][1] < 1., f, "his back is turned once the page is down")
    for f in (*map(at, ("moment.thump1", "moment.thump2")), at("line.shout.start") + 20, at("line.shout.end") - 2):
        q = skin(play, "G", f, play.pose("G", f)["P"]["wrist.R"], .17)
        gap = float((q[:, 0] + pane_x(q[:, 1])).min())
        require(abs(gap) < .004, f, f"the fist misses the glass by {gap * 1000:.1f} mm")
    require(b.page(play.N - 1)[0][1] < .7, "end", "the printout stays in his lap")
    for f in (*range(at("moment.palm"), play.N, 4), play.N - 1):
        p = play.pose("G", f)
        spot, out = b.forehead(p)
        palm = p["P"]["wrist." + b.PALM] + p["R"]["wrist." + b.PALM] @ hands.reach_of(b.PALM, "flat", "palm") - spot
        high = float(palm @ out)
        require(np.linalg.norm(palm - high * out) < .012 and 0 < high < .035, f,
                f"his palm is {high * 1000:.0f} mm off his forehead")
    away = range(at("moment.knob") - 17, at("moment.knob") + 43)
    home = {side: play.pose("M", 0)["P"]["wrist." + side] for side in "LR"}
    for f in range(0, play.N, 6):
        if "M" in play.cut[f]["visible"]:
            p = play.pose("M", f)
            for side in "LR":
                off = np.linalg.norm(p["P"]["wrist." + side] - home[side])
                require(off < .012 or side == "R" and f in away, f, f"Marv's {side} hand is {off * 100:.1f} cm off the wheel")
    q = skin(play, "M", at("moment.knob"), b.KNOB, .10)
    require(np.linalg.norm(q - b.KNOB, axis=1).min() < .012, "knob", "his fingers are on it when it turns")
    for f in range(at("moment.spin"), at("moment.sun") + 30, 30):
        now, m = b.weather(f), Mesh()
        washbay.gantry(m, now["z"], now["turn"], now["lamp"], now["run"], f)
        q = np.concatenate([v[:, :3] for v in m.pack().values()])
        roof = np.interp(q[:, 2], washbay.PROFILE[:, 0], washbay.PROFILE[:, 1], left=0, right=0)
        wide = np.where(q[:, 1] < 1., .97, np.interp(q[:, 1], [1., 1.02, 1.4], [.92, .835, .66]))
        inside = (q[:, 1] > .35) & (q[:, 1] < roof - .015) & (abs(q[:, 0]) < wide)
        require(not inside.any(), f, "a brush or a jet of water is inside the car")


def repair(key, name, raw):
    import yell
    return yell.reading(key, name, raw)
