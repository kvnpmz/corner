"""Stage business: hands that reach, hold and let go, and the props they move.

A prop leads and the hands follow. While a hand holds a prop it keeps one fixed grip on it, so
nothing slides, and the elbow and shoulder solve themselves. A prop can also ride in a hand, sit
on another prop or follow a part of a body, such as an ear.

Directions in GRIPS and POSES are (toward the body's middle, up, away from the shoulder), so one
row serves both hands at any heading. On a body "up" is straight out of the skin.

GRIPS, how a hand meets a thing: shape and point name the hand in ensemble.hands and the part of
it that touches. fwd is where the fingers point and palm where the palm faces. where picks the
spot on a prop's solid: top, rim, side, axis, under or its own origin. sink is how far in metres
the skin may press in, and elbow which way the elbow points. pivot, 0 to 1, lets a hinged thing
such as a lid or a door turn in the fingers instead of turning the hand with it. A grip with a
wrist is fixed to the prop itself: wrist, fwd and palm of a left hand in the prop's own axes, and
flip turns them into a right hand's. Those also work the other way round, for a prop that starts
in a hand: {"at": "M.R", "grip": "pistol"}.

POSES, a hand in the air: wrist is metres from the shoulder, in the chest's own axes.

RESTS, where an idle hand goes: table, lap, hang or as the row says.
"""

from contextlib import contextmanager
from functools import lru_cache
import sys

import numpy as np

from acting import chain, place, ramp
import footwork
from gestures import fields, number, require

GRIPS = {
    "touch": dict(shape="flat", point="fingers", fwd=(0.25, -0.5, 1), palm=(0, -1, -0.45), where="top", sink=0.003),
    "tap": dict(shape="two", point="index", fwd=(0.38, -0.72, 1), palm=(0, -1, 0), where="top", sink=0.003),
    "flat": dict(shape="flat", point="palm", fwd=(0.25, 0, 1), palm=(0, -1, 0), where="top", sink=0.004),
    "rim": dict(shape="cup", point="middle", fwd=(0.5, -0.25, 0.8), palm=(0, -1, -0.3), where="rim", sink=0.004),
    "pinch": dict(shape="hold", point="pinch", fwd=(0.4, 0.12, 1), palm=(0.95, -0.28, -0.18), where="rim", sink=0.004),
    "wrap": dict(shape="hold", point="palm", fwd=(0.42, 0.06, 1), palm=(1, 0, -0.3), where="axis", sink=0.004),
    "over": dict(shape="hold", point="palm", fwd=(0.04, -0.08, 1), palm=(0, -1, -0.06), where="axis", sink=0.004),
    "under": dict(shape="cup", point="pinch", fwd=(0.1, -0.46, 0.89), palm=(0, 0.89, 0.46), where="under", sink=0.004),
    "tray": dict(shape="cup", point="palm", fwd=(0.2, 0.1, 1), palm=(0, 1, -0.05), where="under", sink=0.004),
    "utensil": dict(shape="hold", point="pinch", fwd=(0.53, 0.41, 0.8), palm=(0.85, -0.46, -0.25), where="origin", sink=0.006),
    "handset": dict(shape="slab", wrist=(-0.035, -0.076, 0.042), fwd=(0.64, 0.74, 0), palm=(0, 0, -1), flip=(-1, 1, 1),
                    elbow=(0.35, -1, 0.85), sink=0.0045),
    "card": dict(shape="hold", wrist=(0.054, -0.076, -0.085), fwd=(-0.15, 0.96, 0.19), palm=(-0.22, -0.25, 0.95), flip=(-1, 1, 1),
                 sink=0.004),
    "pistol": dict(shape="trigger", wrist=(-0.163, 0.055, -0.03), fwd=(1, 0, 0), palm=(0, 0, 1), flip=(1, 1, -1), sink=0.008),
    "brace": dict(shape="cup", wrist=(-0.168, -0.042, -0.078), fwd=(0.86, -0.04, 0.51), palm=(-0.41, 0.53, 0.74), flip=(1, 1, -1),
                  elbow=(0.9, -0.22, 1), sink=0.008),
}

POSES = {
    "open": dict(shape="loose", wrist=(0.02, -0.17, 0.33), fwd=(0.42, 0.5, 0.76), palm=(0.8, 0.42, -0.3)),
    "stop": dict(shape="flat", wrist=(0.02, 0.02, 0.36), fwd=(0.1, 1, 0.12), palm=(0.1, -0.1, 1)),
    "fist": dict(shape="fist", wrist=(0.05, -0.12, 0.27), fwd=(0.3, 0.75, 0.6), palm=(0.9, 0.1, -0.4)),
    "point": dict(shape="point", reach=0.43, palm=(0.55, -0.8, 0)),
    "show": dict(shape="hold", wrist=(-0.07, 0, 0.25), fwd=(0.15, 1, 0.2), palm=(0.25, -0.1, 1), elbow=(0.9, -0.7, -0.3)),
    "ready": dict(shape="trigger", wrist=(0.002, 0.117, 0.186), fwd=(-0.11, 0.99, 0.02), palm=(0.74, 0.09, -0.67),
                  elbow=(0.88, -1, -0.42)),
}

HAND = "side to grip pose until rise fall arc lean offset"
MOVE = "to turn with by over arc curve"
RESTS = ("table", "lap", "hang", "row")
PLACES = ("top", "rim", "side", "axis", "under", "origin")
ADJUST = "wrist fwd palm elbow shape point where sink reach pivot"
_ACROSS, _ABOVE, _ON = 0.218, 0.06, 0.31
_STRETCH, _FARTHEST, _STAY = 0.985, 40.0, 12

BODY = {
    "mouth": ("head", (0, -0.076, 0.104), (0, 0, 1)),
    "chin": ("head", (0, -0.115, 0.089), (0, -0.55, 0.84)),
    "nose": ("head", (0, -0.035, 0.114), (0, 0, 1)),
    "brow": ("head", (0, 0.055, 0.096), (0, 0.2, 0.98)),
    "cheek": ("head", (0.073, -0.045, 0.045), (1, 0, 0.25)),
    "temple": ("head", (0.073, 0.03, 0.03), (1, 0, 0)),
    "ear": ("head", (0.092, -0.01, -0.012), (1, 0, 0)),
    "chest": ("chest", (0.05, -0.13, 0.14), (0, 0, 1)),
    "front": ("chest", (0, -0.2, 0.17), (0, 0, 1)),
    "belly": ("chest", (0.03, -0.29, 0.185), (0, 0, 1)),
    "shoulder": ("chest", (0.15, 0.062, 0.0), (0, 1, 0)),
    "back": ("chest", (0.06, -0.14, -0.13), (0, 0, -1)),
    "lap": ("hips", (0.13, 0.1, 0.28), (0, 1, 0)),
    "pocket": ("hips", (0.21, -0.04, 0.2), (0.8, 0, -0.6), (0.45, -0.67, 0.59)),
}

CURVES = {
    "ease": lambda t: t * t * (3 - 2 * t),
    "linear": lambda t: t,
    "drop": lambda t: t * t,
    "arrive": lambda t: 1 - (1 - t) ** 3,
}

SIDES = {"L": 1, "R": -1}


def solid(value, where):
    """A prop's simple body for contact: {"box": [width, height, depth]} or {"cylinder": [radius, height]}."""
    fields(value, "box cylinder at", where)
    kind = next((k for k in ("box", "cylinder") if k in value), None)
    size = value.get(kind)
    require(kind and len(value) == 1 + ("at" in value) and isinstance(size, list)
            and len(size) == (3 if kind == "box" else 2) and all(number(v) and v > 0 for v in size), where,
            'give {"box": [width, height, depth]} or {"cylinder": [radius, height]} in metres, standing on its origin')
    point(value.get("at", [0, 0, 0]), where)
    return value


def point(value, where, size=(3,)):
    require(isinstance(value, list) and len(value) in size and all(map(number, value)), where, "give [x, y, z] in metres")
    return value


def ahead(place):
    """Whether a place is in front of a body, where a prop stands clear of the clothes with its whole solid."""
    return isinstance(place, str) and place.split(".")[1:2] == ["front"]


def props(scene, known, own):
    """Check the props of a scene: where each one starts, how it is held, its solid, and named spots on it."""
    rows = scene.get("props", {})
    require(isinstance(rows, dict) and rows.keys().isdisjoint(known), "props", "give each prop a name of its own")
    names = known | rows.keys()
    for name, row in rows.items():
        if row == "python":
            rows = rows | {name: {"at": "python"}}
            continue
        fields(row, "at grip by turn solid spots set", name)
        require("at" in row, name, 'say where it starts, "at" a point, a mark, a prop or part of an actor, or "python"')
        if row["at"] != "python":
            place(row["at"], names, name)
        if "grip" in row:
            table = GRIPS | own["grips"]
            require(isinstance(row["at"], str) and row["at"].partition(".")[2] in SIDES, name, 'a held prop starts in a hand, "at": "M.R"')
            require("wrist" in table.get(row["grip"], {}), name,
                    "hold it with one of " + ", ".join(k for k, v in table.items() if "wrist" in v))
            rows = rows | {name: row | {"grip": dict(table[row["grip"]])}}
        require(row.get("by") is None or row["by"] in row.get("spots", {}), name, "by names one of its own spots")
        require(not ahead(row["at"]) or "solid" in row or "by" in row, name, "give it a solid, so that it stands clear of the clothes")
        _turn(row.get("turn", 0), name)
        if "solid" in row:
            solid(row["solid"], name)
        for spot, at in row.get("spots", {}).items():
            point(at, f"{name}.{spot}")
    return rows


def _turn(value, where):
    if number(value):
        return [0.0, float(value), 0.0]
    require(isinstance(value, list) and len(value) == 3 and all(map(number, value)), where,
            "give a heading in degrees, or [x, y, z] degrees")
    return [float(v) for v in value]


def _frames(cue, name, default, tempo=1):
    value = cue.get(name, max(1, round(default / tempo)))
    require(type(value) is int and 0 <= value <= 900, cue["id"], f"use whole frames for {name}")
    return value


def _adjusted(row, cue, key):
    """A named grip or pose with whatever numbers the cue changes in it."""
    row = dict(row)
    for name in cue.keys() & set(ADJUST.split()):
        value = cue[name]
        if name in ("wrist", "fwd", "palm", "elbow"):
            point(value, key)
        elif name in ("sink", "reach"):
            require(number(value), key, f"give {name} in metres")
        elif name == "pivot":
            require(number(value) and 0 <= value <= 1, key, "pivot runs from 0, turning with the thing, to 1")
        else:
            from ensemble import hands
            allowed = dict(shape=hands.SHAPES, point=hands.POINTS, where=PLACES)[name]
            require(value in allowed, key, f"choose {name} from {', '.join(allowed)}")
        row[name] = value
    return row


def hand(cue, profile, scene):
    """Timing and settings of one hand cue: reach, hold and let go."""
    key, tempo = cue["id"], profile.get("tempo", 1)
    fields(cue, f"id do actor at {HAND} {ADJUST}", key)
    side = cue.get("side")
    require(side in SIDES or side == "both", key, 'name the hand, "side": "L", "R" or "both"')
    row = dict(side=side, rise=_frames(cue, "rise", 16, tempo), fall=_frames(cue, "fall", 14, tempo))
    if "pose" in cue:
        table = POSES | scene.own["poses"]
        require(cue["pose"] in table, key, f"choose a pose from {', '.join(sorted(table))}")
        require("grip" not in cue and ("reach" in table[cue["pose"]]) == ("to" in cue), key,
                'a pose is free in the air. Only point needs something "to" aim at')
        row["pose"] = _adjusted(table[cue["pose"]], cue, key)
    else:
        table = GRIPS | scene.own["grips"]
        require("to" in cue, key, 'say what the hand goes "to", or give it a pose')
        require(cue.get("grip", "touch") in table, key, f"choose a grip from {', '.join(sorted(table))}")
        row["grip"] = _adjusted(table[cue.get("grip", "touch")], cue, key)
    if "to" in cue:
        target = cue["to"]
        row["to"] = target if target in RESTS else place(target, scene.known, key)
    if "offset" in cue:
        require("grip" in row and isinstance(row["to"], str) and row["to"].partition(".")[0] in scene.spots,
                key, "offset moves a grip in the prop's own axes, give a prop or prop.spot")
        row["offset"] = point(cue["offset"], key)
    row["arc"] = cue.get("arc", 0.09)
    require(number(row["arc"]), key, "give arc in metres")
    require(side != "both" or "grip" not in row or row.get("to") in RESTS or scene.solids.get(str(row["to"]).partition(".")[0]), key,
            "give the prop a solid, so that each hand can find its own side of it")
    if "elbow" in cue:
        row["elbow"] = True
    require(type(cue.get("lean", True)) is bool, key, "lean is true, or false to keep the body still while it reaches")
    row["lean"] = cue.get("lean", True)
    return dict(begin=-row["rise"], finish=1, gain=1, controls=[], hand=row)


def move(cue, profile, scene):
    """Timing and settings of one prop move."""
    key = cue["id"]
    fields(cue, f"id do actor at {MOVE}", key)
    require(("with" in cue) != ("to" in cue or "turn" in cue), key,
            'say where it goes "to", how it should "turn", or what it goes "with" from now on')
    row = dict(over=0 if "with" in cue else _frames(cue, "over", 18), curve=cue.get("curve", "ease"))
    require(row["curve"] in CURVES, key, f"choose a curve from {', '.join(CURVES)}")
    arc = cue.get("arc", 0)
    row["arc"] = [0, arc, 0] if number(arc) else point(arc, key)
    if "by" in cue:
        require("to" in cue and cue["by"] in scene.spots[cue["actor"]], key, "by names the prop's own spot that should arrive")
        row["by"] = cue["by"]
    require(not ahead(cue.get("to")) or "by" in cue or scene.solids.get(cue["actor"]), key,
            "give the prop a solid, so that it stands clear of the clothes")
    for name in {"to", "with"} & cue.keys():
        row[name] = place(cue[name], scene.known, key)
    if "turn" in cue:
        row["turn"] = _turn(cue["turn"], key)
    return dict(begin=-row["over"], finish=1, gain=1, controls=[], move=row)


def tables(scene):
    """Check a scene's own grips and poses. A grip or pose is one row like those in GRIPS and POSES."""
    own = {}
    for field, table in (("grips", GRIPS), ("poses", POSES)):
        rows = scene.get(field, {})
        require(isinstance(rows, dict), field, "name each one")
        allowed = set().union(*table.values())
        for name, row in rows.items():
            require(isinstance(row, dict) and set(row) <= allowed and {"shape", "palm"} <= set(row), f"{field}.{name}",
                    f"give shape, palm and any of {', '.join(sorted(allowed))}")
        own[field] = {name: dict(where="origin", sink=0.004, point="palm") | row if field == "grips" else row
                      for name, row in rows.items()}
    return own


def surfaces(scene):
    """Check the tables and counters of a scene: [x, z, width, depth, height] and an optional heading."""
    rows = scene.get("surfaces", {})
    require(isinstance(rows, dict), "surfaces", "name each one")
    for name, row in rows.items():
        point(row, name, (5, 6))
    return rows


def _rests(value, where):
    """Where a pair of idle hands lies: one name for both, or {"L": ..., "R": ...}."""
    both = value if isinstance(value, dict) else {"L": value, "R": value}
    require(both.keys() == SIDES.keys() and all(v in RESTS for v in both.values()), where,
            f"rest each hand on one of {', '.join(RESTS)}")
    return both


def _lerp(a, b, w):
    return (1 - w) * np.asarray(a, float) + w * np.asarray(b, float)


def _axes(up, on):
    """The approach frame of a hand: columns for the left hand's inward side, up and on."""
    on = on - (on @ up) * up
    on = on / np.linalg.norm(on)
    return np.stack([-np.cross(up, on), up, on], 1)


def nearest(body, where, toward, pair=False):
    """The spot of a solid a grip wants, its outward normal and how thick it is there, in the prop's own frame.

    One of a pair of hands takes its own half of the thing.
    """
    base = np.array(body.get("at", [0, 0, 0]), float)
    up = np.array([0.0, 1, 0])
    flat = toward * [1, 0, 1]
    flat = flat / max(np.linalg.norm(flat), 1e-9)
    if "cylinder" in body:
        radius, height = body["cylinder"]
        edge = flat * radius
    else:
        half = np.array(body["box"]) * [0.5, 1, 0.5]
        height = half[1]
        scale = min(half[i] / abs(flat[i]) if abs(flat[i]) > 1e-9 else np.inf for i in (0, 2))
        edge, radius = flat * min(scale, 10), min(half[0], half[2])
    if where == "axis":
        return base + up * height / 2, up, radius
    if pair and where in ("top", "under"):
        base = base + 0.9 * edge
    if where == "under":
        return base, up, 0.0
    if where == "rim":
        return base + edge + up * height, up, 0.0
    if where == "side":
        return base + edge + up * height / 2, up, 0.0
    return base + up * height, up, 0.0


def _reaches(body, way):
    """How far a solid reaches from its prop's origin in a direction, both in the prop's own axes."""
    base = np.array(body.get("at", [0, 0, 0]), float) @ way
    if "cylinder" in body:
        radius, height = body["cylinder"]
        return base + radius * np.hypot(way[0], way[2]) + max(0, height * way[1])
    width, height, depth = body["box"]
    return base + (width * abs(way[0]) + depth * abs(way[2])) / 2 + max(0, height * way[1])


def keep_out(body, q, sink=0.0):
    """Push points in a prop's own frame out of its solid, by the shortest way."""
    base = np.array(body.get("at", [0, 0, 0]), float)
    v = q - base
    if "cylinder" in body:
        radius, height = body["cylinder"]
        out = np.hypot(v[:, 0], v[:, 2])
        deep = np.stack([radius - sink - out, height - sink - v[:, 1], v[:, 1] - sink], 1)
        inside = (deep > 0).all(1)
        way = np.argmin(deep, 1)
        side = inside & (way == 0)
        v[np.ix_(side, [0, 2])] *= ((radius - sink) / np.maximum(out[side], 1e-9))[:, None]
        v[inside & (way == 1), 1] = height - sink
        v[inside & (way == 2), 1] = sink
    else:
        half = np.array(body["box"]) * [0.5, 1, 0.5]
        low, high = np.array([-half[0], 0, -half[2]]) + sink, half - sink
        inside = ((v > low) & (v < high)).all(1)
        gaps = np.concatenate([v - low, high - v], 1)
        way = np.argmin(gaps, 1)
        for i in range(3):
            v[inside & (way == i), i] = low[i]
            v[inside & (way == i + 3), i] = high[i]
    q[:] = v + base
    return q


class Crew:
    """Every prop and hand of a film: crew().prop(name, frame) is a prop's position and rotation on any frame.

    It is built from the resolved scene alone. figure(actor, frame) returns that actor's pose without
    business, and other is an optional function (prop, frame) for the props an episode moves itself.
    """

    def __init__(self, stage, beats, figure, other=None):
        beats = {name: b if name == k else b | {"hand": b["hand"] | {"side": name[-1], "pair": True}}
                 for k, b in beats.items() for name in ([f"{k}/{side}" for side in SIDES] if "hand" in b and b["hand"]["side"] == "both" else [k])}
        self.stage, self.beats, self.other = stage, beats, other
        self.figure = lru_cache(64)(figure)
        moves, cues = {}, {}
        for k, b in beats.items():
            if "move" in b:
                moves.setdefault(b["actor"], []).append(k)
            if "hand" in b:
                cues.setdefault((b["actor"], b["hand"]["side"]), []).append(k)
        self.moves = {k: sorted(v, key=lambda c: beats[c]["peak"]) for k, v in moves.items()}
        self.steps = {k: chain(v, beats) for k, v in cues.items()}
        self.busy = []
        self.prop = lru_cache(256)(self._prop)
        self.grip = lru_cache(256)(self._grip)
        self.held = lru_cache(256)(self._held)

    def thing(self, k):
        """The prop a cue touches."""
        to = self.beats[k]["hand"].get("to") if self.touches(k) else None
        name = to.partition(".")[0] if isinstance(to, str) else None
        return name if name in self.stage["props"] else None

    def _give(self, key, side, name):
        """How deep a hand's grip lets it press into a prop or a person, in metres."""
        hands = [self.beats[k]["hand"] for _, k, _ in self.steps.get((key, side), ()) if self.touches(k)]
        rows = [go["grip"] for go in hands if str(go["to"]).partition(".")[0] == name]
        rows += [row["grip"] for n, row in self.stage["props"].items() if n == name and "grip" in row]
        return max([0.004, *(row.get("sink", 0) for row in rows)])

    def _begins(self, step):
        """The frame on which a hand sets off."""
        at, k, by = step
        return at - self.beats[by]["hand"]["rise"] if k == by else at

    def _lands(self, step):
        """The frame on which a hand arrives."""
        at, k, by = step
        return at if k == by else at + self.beats[by]["hand"]["fall"]

    def touches(self, k):
        """Whether a cue takes the hand to something it touches, and not into the air or back to rest."""
        return k is not None and "grip" in self.beats[k]["hand"] and self.beats[k]["hand"]["to"] not in RESTS

    def spot(self, name, f, side="L"):
        """A place as (point, rotation, outward normal) on a frame."""
        up = np.array([0.0, 1, 0])
        if isinstance(name, (list, tuple)):
            return np.array(name, float), np.eye(3), up
        head, _, part = name.partition(".")
        if head in self.stage["props"]:
            at, spin = self.prop(head, f)
            local = self.stage["props"][head].get("spots", {})
            require(not part or part in local, name, f"name a spot of {head}: {', '.join(local) or 'it has none'}")
            return at + spin @ np.array(local.get(part, [0, 0, 0]), float), spin, spin[:, 1]
        if head in self.stage["marks"]:
            return np.array(self.stage["marks"][head], float), np.eye(3), up
        if part in SIDES:
            return self.held(head, part, f)[:3]
        p = self.figure(head, f)
        part, _, own = part.partition(".")
        require(part in BODY and own in ("", *SIDES), name,
                f"name a part of {head}: {', '.join([*BODY, 'L', 'R'])}, with .R after it for the right one")
        bone, offset, normal, *top = BODY[part]
        s = SIDES[own or side]
        at, spin = dict(head=(p["H"], p["R"]["head"]), chest=(p["S"], p["C"]),
                        hips=(p["P"]["root"], p["R"]["root"]))[bone]
        out = spin @ (np.array(normal, float) * [s, 1, 1] / np.linalg.norm(normal))
        up = spin @ (np.array(top[0]) * [s, 1, 1]) if top else spin[:, 1] if abs(out @ spin[:, 1]) < 0.9 else spin[:, 2]
        up = up - (up @ out) * out
        up /= np.linalg.norm(up)
        return at + spin @ (np.array(offset) * [s, 1, 1]), np.stack([np.cross(up, out), up, out], 1), out

    def _held(self, key, side, f):
        """The middle of a solved hand's grip, with +Z along the fingers and +Y out of its back, and its wrist."""
        from ensemble import hands

        p = hands.repose(dict(self.figure(key, f)), {side: self.arm(key, side, f)})
        fwd, palm = hands.hand_axes(p, side)
        return hands.grip(p, side), palmed(fwd, palm), -palm, p["P"]["wrist." + side]

    def _prop(self, name, f):
        row = self.stage["props"][name]
        if row["at"] == "python":
            require(callable(self.other), name, "define blocking.prop(name, frame) and return its position and rotation")
        require((name, f) not in self.busy, name, f"is carried by something that waits for it on frame {f}")
        self.busy.append((name, f))
        try:
            return self._travel(name, row, f) if row["at"] != "python" else self._asked(name, f)
        finally:
            self.busy.pop()

    def _asked(self, name, f):
        """Where the episode's own code puts a prop. That code may ask crew() for the other props meanwhile."""
        with answering(self):
            at, spin = self.other(name, f)
        return np.array(at, float), np.array(spin, float)

    def _travel(self, name, row, f, count=None):
        """A prop's place after its moves so far, or after the first few. One that goes with something keeps its place on it."""
        from ensemble.bones import slerp
        from ensemble.perform import rot

        at, spin, normal = self.spot(row["at"], f)
        if "grip" in row:
            key, _, side = row["at"].partition(".")
            wrist, fwd, palm = _fixed(row["grip"], side)
            spin = spin @ palmed(fwd, palm).T
            at = self.held(key, side, f)[3] - spin @ wrist
        spots, body = row.get("spots", {}), row.get("solid")
        angle, by = np.array(_turn(row.get("turn", 0), name)), np.array(spots.get(row.get("by"), [0, 0, 0]), float)

        def clear(place, spot, normal):
            return normal if body and spot is None and ahead(place) else np.zeros(3)

        off = clear(row["at"], row.get("by"), normal)
        for i, (go, peak) in enumerate(self._begun(name, f)):
            if i == count:
                break
            if "with" in go:
                old, held = self._travel(name, row, peak, i)
                base, frame, _ = self.spot(go["with"], peak)
                there, now, _ = self.spot(go["with"], f)
                at, spin = there + now @ frame.T @ (old - base), now @ frame.T @ held
                angle, by, off = np.zeros(3), np.zeros(3), np.zeros(3)
                continue
            w = CURVES[go["curve"]](min(1.0, 1 - (peak - f) / go["over"])) if go["over"] else 1.0
            if "to" in go:
                there, now, normal = self.spot(go["to"], f)
                at = _lerp(at, there, w) + np.sin(np.pi * w) * np.array(go["arc"], float)
                spin, by = slerp(spin, now, w), _lerp(by, spots.get(go.get("by"), [0, 0, 0]), w)
                off = _lerp(off, clear(go["to"], go.get("by"), normal), w)
            if "turn" in go:
                angle = _lerp(angle, go["turn"], w)
        spin = spin @ rot(*angle)
        if off.any():
            at = at + _reaches(body, -(off @ spin) / np.linalg.norm(off)) * off
        return at - spin @ by, spin

    def _begun(self, name, f):
        """The moves of a prop that are under way or over on a frame, as (settings, last frame)."""
        for k in self.moves.get(name, ()):
            go, peak = self.beats[k]["move"], self.beats[k]["peak"]
            begin = peak - go["over"]
            if f < begin or f == begin and (go["over"] or "with" in go):
                break
            yield go, peak

    def _taken(self, key, side, name, f):
        """The frame since which a prop goes with this hand, or None."""
        since = None
        for go, peak in self._begun(name, f):
            if "with" in go or "to" in go:
                since = peak if go.get("with") == f"{key}.{side}" else None
        return since

    def owner(self, name, f):
        """The actor whose hand, pocket or body a prop is on, or None when it stands by itself."""
        at = self.stage["props"][name]["at"]
        for go, _ in self._begun(name, f):
            at = go.get("with", go.get("to", at))
        head = at.partition(".")[0] if isinstance(at, str) and at != "python" else None
        return self.owner(head, f) if head in self.stage["props"] else None if head in self.stage["marks"] else head

    def _carried(self, arm, key, since, f):
        """An arm that keeps its place in front of the body while the body moves on."""
        old, now = self.figure(key, since), self.figure(key, f)
        turn = now["C"] @ old["C"].T
        out = arm | {name: turn @ arm[name] for name in ("guide", "fwd", "palm")}
        return out | {"wrist": now["S"] + turn @ (arm["wrist"] - old["S"])}

    def _riding(self, key, side, f):
        """The prop this hand carries on a frame and its grip, so that its fingers stay closed on it."""
        hand = f"{key}.{side}"
        for name, row in self.stage["props"].items():
            anchor, grip = row["at"], row.get("grip")
            for go, peak in self._begun(name, f):
                if "with" in go:
                    took = [c for _, c, _ in self.steps.get((key, side), ()) if self.thing(c) == name and self.beats[c]["peak"] <= peak]
                    anchor, grip = go["with"], self.beats[took[-1]]["hand"]["grip"] if took else None
                elif "to" in go:
                    anchor, grip = go["to"], None
            if grip and anchor == hand:
                return name, grip
        return None, None

    def stowed(self, name, f):
        """Whether a prop is still, or again, out of sight in a pocket."""
        def pocket(place):
            return str(place).split(".")[1:2] == ["pocket"]

        inside = pocket(self.stage["props"][name]["at"])
        for go, peak in self._begun(name, f):
            if "to" in go or "with" in go:
                inside = pocket(go.get("to")) and f >= peak
        return inside

    def shoulder(self, key, side, f):
        """Where a shoulder is over the hips before the body leans in, so that a grip never depends on the lean it causes."""
        from ensemble.perform import rig

        p = self.figure(key, f)
        return p["P"]["root"] + p["R"]["root"] @ (rig.head["upperarm01." + side] - rig.head["root"])

    def contact(self, k, f):
        """Where a hand cue touches on a frame: the point, its normal, and how thick the prop is behind it."""
        b = self.beats[k]
        go = b["hand"]
        at, spin, normal = self.spot(go["to"], f, go["side"])
        name, _, part = go["to"].partition(".") if isinstance(go["to"], str) else ("", "", "")
        body = self.stage["props"].get(name, {}).get("solid")
        if body and not part and go["grip"].get("where", "origin") != "origin":
            old, frame, _ = self.spot(go["to"], b["peak"])
            toward = frame.T @ (self.shoulder(b["actor"], go["side"], b["peak"]) - old)
            if go.get("pair"):
                toward = frame.T @ self.figure(b["actor"], b["peak"])["C"][:, 0] * SIDES[go["side"]]
            local, up, thick = nearest(body, go["grip"]["where"], toward, go.get("pair"))
            return at + spin @ local, spin @ up, thick
        return at, normal, 0.0

    def _grip(self, k):
        """The hand of a cue, fixed to what it holds: wrist and hand axes in that thing's own frame."""
        from ensemble import hands

        b = self.beats[k]
        go, f = b["hand"], b["peak"]
        row, side = go["grip"], go["side"]
        s = SIDES[side]
        mirror = np.array([s, 1, 1])
        if "wrist" in row:
            return _fixed(row, side)
        p = self.figure(b["actor"], f)
        base, spin, _ = self.spot(go["to"], f, side)
        at, up, thick = self.contact(k, f)
        away = at - self.shoulder(b["actor"], side, f)
        frame = _axes(up, away / np.linalg.norm(away) + 0.12 * p["R"]["root"][:, 2])
        fwd, palm = (frame @ (np.array(row[name], float) * mirror) for name in ("fwd", "palm"))
        fwd = fwd / np.linalg.norm(fwd)
        palm = palm - (palm @ fwd) * fwd
        palm /= np.linalg.norm(palm)
        into = {"top": -up, "under": up}.get(row["where"], palm)
        if row["point"] == "palm":
            thick += hands.flesh(side, row["shape"], fwd, palm, into, row["where"] not in ("top", "under")) - row.get("sink", 0.004)
        spec = hands.touching(side, at - into * thick, [0, -1, 0], fwd, palm, row["shape"], row["point"])
        return spin.T @ (spec["wrist"] - base), spin.T @ fwd, spin.T @ palm

    def _hold(self, k, f):
        """Wrist, fingers and palm of a cue that touches something, wherever that thing is on a frame."""
        from ensemble.bones import slerp

        go, peak = self.beats[k]["hand"], self.beats[k]["peak"]
        at, spin, _ = self.spot(go["to"], f, go["side"])
        wrist, fwd, palm = self.grip(k)
        turned = spin
        if go["grip"].get("pivot"):
            base, was, _ = self.spot(go["to"], peak, go["side"])
            touching = was.T @ (self.contact(k, peak)[0] - base)
            turned = slerp(spin, was, go["grip"]["pivot"])
            at, wrist = at + spin @ touching, wrist - touching
        if "offset" in go:
            at = at + spin @ go["offset"]
        return at + turned @ wrist, turned @ fwd, turned @ palm

    def _wrist(self, k, f):
        """Where a cue that touches something wants its wrist."""
        return self._hold(k, f)[0]

    def forget(self):
        """Drop what was worked out from rows that have changed since."""
        for kept in (self.figure, self.prop, self.grip, self.held):
            kept.cache_clear()

    def _goal(self, k, key, side, f):
        """The whole arm of one cue on a frame. Without a cue, the hand at rest."""
        from ensemble import hands

        p = self.figure(key, f)
        s = SIDES[side]
        mirror = np.array([s, 1, 1])
        if k is None:
            return self._rest(p, side, self.stage["rests"].get(key, {}).get(side, "row"))
        go = self.beats[k]["hand"]
        shoulder = p["P"]["upperarm01." + side]

        def elbow(wrist):
            """Back and out while the hand is low, then whichever way the grip or pose wants it."""
            row = go.get("pose") or go["grip"]
            high = 1.0 if "elbow" in go else float(ramp(np.array(wrist[1] - shoulder[1]), -0.42, -0.02))
            return p["C"] @ (_lerp((0.55, -1.0, -0.6), row.get("elbow", (0.55, -1.0, -0.6)), high) * mirror)

        if "pose" in go:
            row = go["pose"]
            if "reach" in row:
                away = self.spot(go["to"], f, side)[0] - shoulder
                away = away / np.linalg.norm(away)
                palm = _axes(np.array([0.0, 1, 0]), away + 1e-6 * p["C"][:, 2]) @ (np.array(row["palm"]) * mirror)
                wrist = shoulder + row["reach"] * away
                return hands.spec(wrist, elbow(wrist), away, palm, row["shape"])
            wrist, fwd, palm = (p["C"] @ (np.array(row[name]) * mirror * [-1, 1, 1]) for name in ("wrist", "fwd", "palm"))
            return hands.spec(shoulder + wrist, elbow(shoulder + wrist), fwd, palm, row["shape"])
        if go["to"] in RESTS:
            return self._rest(p, side, go["to"])
        name = self.thing(k)
        since = self._taken(key, side, name, f) if name else None
        if since is not None:
            return self._carried(self._goal(k, key, side, since), key, since, f)
        wrist, fwd, palm = self._hold(k, f)
        return hands.spec(wrist, elbow(wrist), fwd, palm, go["grip"]["shape"])

    def _rest(self, p, side, name):
        from ensemble import hands

        if name in ("hang", "auto"):
            arm = hands.hang(p, SIDES[side])
            arm["wrist"] = arm["wrist"] + p["R"]["root"] @ p.get("swing", {}).get(side, np.zeros(3))
            if name == "auto" and p["sit"]:
                lap = hands.thigh(p, SIDES[side], "lap")
                arc = p["seat"] @ [.07 * SIDES[side], .052, .04]
                return hands.blend(arm, (p["sit"], lap, arc))
            return arm
        return hands.thigh(p, SIDES[side], "lap") if name == "lap" else hands.settled(p, side)

    def arm(self, key, side, f, last=None):
        """One arm on a frame. A hand that leaves something lets go of it first, and one that carries something holds on."""
        steps = self.steps.get((key, side), ())
        if last is None:
            arm, grip = self.arm(key, side, f, len(steps) - 1), self._riding(key, side, f)[1]
            return arm | _closed(grip["shape"]) if grip else arm
        i = last
        while i >= 0 and f < self._begins(steps[i]):
            i -= 1
        if i < 0:
            return self._goal(None, key, side, f)
        at, k, by = steps[i]
        begin, land = self._begins(steps[i]), self._lands(steps[i])
        there = self._goal(k, key, side, f)
        if f >= land:
            return there
        if i and self.touches(steps[i - 1][1]):
            here = self._carried(self.arm(key, side, begin, i - 1), key, begin, f)
        else:
            here = self.arm(key, side, f, i - 1)
        w = float(ramp(np.array(f), begin, land))
        arc = 0.0 if i and self.thing(k) and self.thing(k) == self.thing(steps[i - 1][1]) else self.beats[by]["hand"]["arc"]
        grips = [self.beats[c]["hand"]["grip"] for c in (k, steps[i - 1][1] if i else None) if self.touches(c)]
        return swing(here, there, w, side, arc, self.figure(key, f), grips[0] if grips else None)

    def arms(self, key, f):
        """Both arms of an actor, leaving out the ones that simply follow their row."""
        rests = self.stage["rests"].get(key, {})
        return {side: self.arm(key, side, f) for side in SIDES
                if (key, side) in self.steps or rests.get(side, "row") in ("lap", "hang", "auto") or self._riding(key, side, f)[0]}

    def _grasps(self, key, f):
        """(prop, side) for every hand that holds a thing, or is on its way to or from it."""
        for side in SIDES:
            found = {self._riding(key, side, f)[0]}
            steps = self.steps.get((key, side), ())
            for i, step in enumerate(steps):
                after = steps[i + 1] if i + 1 < len(steps) else None
                if self._begins(step) <= f and (after is None or f < self._lands(after)):
                    found.add(self.thing(step[1]) if step[1] else None)
            yield from ((name, side) for name in sorted(found - {None}))

    def steady(self, key, side, name, f):
        """Whether a hand keeps the same hold on a prop that it had on the frame before, so that nothing between them moves."""
        steps = self.steps.get((key, side), ())
        return self._riding(key, side, f)[0] == self._riding(key, side, f - 1)[0] == name or any(
            self._lands(step) < f and (after is None or f < self._begins(after)) and self.thing(step[1]) == name
            for step, after in zip(steps, [*steps[1:], None]) if step[1])


def palmed(fwd, palm):
    """The frame of a hand from its two axes: +Z along the fingers and +Y out of its back."""
    fwd, back = np.array(fwd, float) / np.linalg.norm(fwd), -np.array(palm, float)
    back = back - (back @ fwd) * fwd
    back /= np.linalg.norm(back)
    return np.stack([np.cross(back, fwd), back, fwd], 1)


def _closed(shape):
    """The finger settings of a named hand shape alone."""
    from ensemble import hands

    spec = hands.spec([0, 0, 0], [0, 0, 0], [0, 0, 1], [0, -1, 0], shape)
    return {name: spec[name] for name in ("curl", "thumb", "oppose", "spread")}


def _fixed(row, side):
    """Wrist, fingers and palm of a grip that belongs to the prop, in the prop's own axes."""
    flip = np.array(row.get("flip", (-1, 1, 1)) if side == "R" else (1, 1, 1))
    return tuple(np.array(row[name], float) * flip for name in ("wrist", "fwd", "palm"))


def swing(a, b, w, side, arc, p, grip=None):
    """One arm on its way from one place to another: over things in front, and out around the actor's own body.

    The part of the hand that touches leads, so fingers come down on a thing and lift off it without sweeping through.
    """
    from ensemble import hands
    from ensemble.bones import slerp

    if w >= 1:
        return b
    s = SIDES[side]
    fwd, palm = hands.rig.hand_frame(side, s)
    turns = [hands.hand_turn(side, arm["fwd"], arm["palm"]) for arm in (a, b)]
    turned = slerp(*turns, w)
    out = {name: _lerp(a[name], b[name], w) for name in a}
    out["fwd"], out["palm"] = turned @ fwd, turned @ palm
    if grip:
        lead = hands.reach_of(side, grip["shape"], grip.get("point", "palm"))
        out["wrist"] = out["wrist"] + (_lerp(*turns, w) - turned) @ lead
    lift = arc * np.sin(np.pi * w) * min(1.0, np.linalg.norm(b["wrist"] - a["wrist"]) / 0.25)
    away = ((a["wrist"] + b["wrist"]) / 2 - p["P"]["root"]) * [1, 0, 1]
    far = np.linalg.norm(away)
    close = 1 - float(ramp(np.array(far), 0.2, 0.36))
    over = np.array([0.0, 0.94, 0]) + 0.34 * s * p["R"]["root"][:, 0]
    out["wrist"] = out["wrist"] + lift * ((1 - close) * over + 2 * close * away / max(far, 1e-6))
    return out


def stretch(film, tracks, slots):
    """Lean and turn each body toward what its hands must reach, just enough, for as long as they need it."""
    from ensemble import perform

    bones = perform.rig.head
    order = [slots[c] for c in perform.COLUMNS]
    more = {}
    for (actor, side), steps in film.steps.items():
        track = tracks[actor]
        frames = np.arange(len(track))
        joints = [bones[f"{bone}.{side}"] for bone in ("upperarm01", "lowerarm01", "wrist")]
        longest = _STRETCH * sum(np.linalg.norm(b - a) for a, b in zip(joints, joints[1:]))
        for i, step in enumerate(steps):
            begin, a = film._begins(step), max(0, film._lands(step))
            b = min(len(track), film._begins(steps[i + 1]) if i + 1 < len(steps) else len(track))
            if not film.touches(step[1]) or not film.beats[step[1]]["hand"]["lean"] or a >= b:
                continue
            on = np.unique(np.linspace(a, b - 1, min(b - a, 120)).astype(int))
            goals = np.array([film._wrist(step[1], int(f)) for f in on])

            def far(lean):
                rows = track[on][:, order].copy()
                rows[:, perform.INDEX["bx"]] += lean
                rows[:, perform.INDEX["by"]] -= SIDES[side] * lean / 2
                return np.linalg.norm(perform.shoulders(rows, side) - goals, axis=1) - longest

            if far(0).max() <= 0:
                continue
            leans = np.linspace(0, _FARTHEST, 17)
            miss = np.array([far(lean) for lean in leans])
            first, column = np.where((miss <= 0).any(0), np.argmax(miss <= 0, 0), np.argmin(miss, 0)), np.arange(len(on))
            before, after = miss[np.maximum(first - 1, 0), column], miss[first, column]
            back = np.where((before > 0) & (after <= 0), after / np.minimum(after - before, -1e-9), 0)
            need = np.interp(np.arange(a, b), on, leans[first] - back * leans[1])
            need = footwork.eased(need, _STAY)
            whole = np.where(frames < a, need[0] * ramp(frames, begin - 3, a), need[np.clip(frames - a, 0, len(need) - 1)])
            whole = np.where(frames >= b, need[-1] * (1 - ramp(frames, b, b + 18)), whole)
            more.setdefault(actor, {}).setdefault(side, []).append(whole)
    for actor, arms in more.items():
        lean = {side: np.max(found, axis=0) for side, found in arms.items()}
        both = [lean.get(side, np.zeros(len(tracks[actor]))) for side in SIDES]
        tracks[actor][:, slots["bx"]] += np.maximum(*both)
        tracks[actor][:, slots["by"]] -= (both[0] - both[1]) / 2
    film.forget()


def on_table(rows, tables):
    """Lay the wrists of a seated actor's rows on the nearest table in front of them."""
    a = np.radians(rows["hips"])
    ahead = np.stack([rows["x"] + 0.45 * np.sin(a), rows["z"] + 0.45 * np.cos(a)], 1)
    height = np.full(len(a), 0.75)
    best = np.full(len(a), 0.8)
    for x, z, _, _, top, *_ in tables:
        near = np.hypot(ahead[:, 0] - x, ahead[:, 1] - z)
        height, best = np.where(near < best, top, height), np.minimum(near, best)
    for s, side in ((1, "l"), (-1, "r")):
        rows[side + "x"] = rows["x"] + np.cos(a) * _ACROSS * s + np.sin(a) * _ON
        rows[side + "z"] = rows["z"] - np.sin(a) * _ACROSS * s + np.cos(a) * _ON
        rows[side + "y"] = height + _ABOVE


def staged(scene, actors, marks, known, own):
    """Everything a scene declares about bodies and things, checked, or None when it declares nothing."""
    found = dict(props=props(scene, known, own), marks=marks, surfaces=surfaces(scene), starts={}, rests={})
    for k, profile in actors.items():
        if profile.keys() & {"sit", "stand", "seat"}:
            found["starts"][k] = footwork.placed(profile, marks, k)
        default = "table" if found["surfaces"] and "sit" in profile else "lap" if "sit" in profile else "hang"
        if "hands" in profile or k in found["starts"]:
            found["rests"][k] = _rests(profile.get("hands", default), k)
    return found if any(found.values()) else None


def placed(stage, ground, actor):
    """The base columns of an actor the scene places, with hands where they rest."""
    rows = ground.rows(actor)
    if "table" in stage["rests"][actor].values():
        on_table(rows, stage["surfaces"].values())
    return rows


_running = None
_asking = []


def assemble(board, beats, row):
    """The crew of a finished performance. row(actor, frame) is the whole row of that actor's rig."""
    import blocking
    import registry

    stage = board.get("stage") or dict(props={}, marks={}, surfaces={}, starts={}, rests={})
    ground = footwork.Ground(stage["starts"], beats, board["frames"])
    swings = {k: ground.rows(k)["swing"] for k in stage["starts"]}

    def figure(k, f):
        member = registry.lookup(k)
        return ready(getattr(member, "module", member).pose(row(k, f), f), k, f, swings)

    made = Crew(stage, beats, figure, getattr(blocking, "prop", None))
    made.ground, made.swings = ground, swings
    return made


@contextmanager
def answering(film):
    """Let crew() answer with this one while the film is still being put together."""
    _asking.append(film)
    try:
        yield film
    finally:
        _asking.pop()


def crew():
    """The crew of the film that is loaded, built once for each compiled edit."""
    global _running
    if _asking:
        return _asking[-1]
    import play

    require(hasattr(play, "B"), "crew()", "ask while drawing or checking, the scene is still being put together")
    if _running is None or _running[0] is not play.B:
        _running = play.B, assemble(play.B, play.beats, play.row)
    return _running[1]


def ready(p, key, f, swings):
    """Give a pose what resting hands need: its seat, its origin and how far its arms swing."""
    p.setdefault("origin", p["P"]["root"].copy())
    p.setdefault("seat", p["R"]["root"])
    if key in swings and swings[key][f]:
        p["swing"] = {side: np.array([0, 0.25 * abs(swings[key][f]), -s * swings[key][f]]) for side, s in SIDES.items()}
    return p


def used(play, key=None):
    """Whether a scene places people or props or moves hands with cues of its own, for one actor or for anyone."""
    return "stage" in getattr(play, "B", ()) or any(
        "hand" in b and key in (None, b["actor"]) for b in getattr(play, "beats", {}).values())


def pose(key, f):
    """The finished pose of one actor on a frame. A staging.pose may start from it and change anything."""
    import play
    import registry

    return registry.lookup(key).pose(play.row(key, f), f)


def finish(key, p, f):
    """Carry out the scene on a posed actor: feet, hands, seat, table and contact.

    Every ensemble character does this by itself. A scene without places, props or hand cues
    leaves the pose exactly as the row asked, and so does a figure posed outside any film.
    """
    play = sys.modules.get("play")
    if play is None or not used(play, key):
        return p
    from ensemble import furniture, hands

    film = crew()
    p = ready(p, key, f, film.swings)
    arms, feet = film.arms(key, f), film.ground.feet(key, f) if key in film.stage["starts"] else {}
    if arms or feet:
        hands.repose(p, arms, feet)
    now = None
    if key in film.stage["starts"]:
        begin, now, go = film.ground.span(key, f)
        if isinstance(go, footwork.SeatChange) and f < begin + go.over:
            now = go.seat
    tables = [furniture.Surface(*row) for row in film.stage["surfaces"].values()]
    seat = furniture.Surface(now["x"], now["z"], 0.47, 0.47, now["seat"], now["heading"]) if now and now["kind"] == "sit" else None
    if tables or seat:
        furniture.around(p, tables, seat)
    held = [(name, side) for name, side in film._grasps(key, f) if "solid" in film.stage["props"][name]]
    if held:
        table = p.get("touch")

        def touch(side, q):
            if table:
                table(side, q)
            for name, hand in held:
                if hand == side:
                    at, spin = film.prop(name, f)
                    local = (q - at) @ spin
                    keep_out(film.stage["props"][name]["solid"], local)
                    q[:] = at + local @ spin.T

        p["touch"] = touch
    return p


def _painters():
    """How the film draws its props: staging.PROPS maps each one to draw(mesh, frame), in the prop's own axes."""
    import staging

    found = getattr(staging, "PROPS", {})
    for name in found:
        require(name in crew().stage["props"], f"staging.PROPS {name}", "add it to props in cues.json")
    return found


def shown(name, f):
    """Whether a prop is in the picture's set on a frame, out of any pocket and not held by someone who is not drawn."""
    import play

    film, shot = crew(), play.cut[f]
    return (film.stage["props"][name].get("set", shot["set"]) == shot["set"] and not film.stowed(name, f)
            and film.owner(name, f) in (None, *shot["visible"]))


def things(play):
    """The names of a film's props."""
    return crew().stage["props"].keys() if used(play) else set()


def places(play, f, names=None):
    """The position of every prop to be seen in the set on a frame, or of exactly the ones named, wherever they are."""
    return {name: crew().prop(name, f)[0] for name in things(play) if (shown(name, f) if names is None else name in names)}


def draw(mesh, f, names=None):
    """Draw the props of staging.PROPS into a Mesh where they are on this frame."""
    for name, paint in _painters().items():
        if (names is None or name in names) and shown(name, f):
            with mesh.at(*crew().prop(name, f)):
                paint(mesh, f)
    return mesh


def crossings(f, people, *, raw=False):
    """Pairs for the clearance check: hands against faces and what they hold, and held things against their owner.

    Skin gives as far as the grip's sink. The depth of a crossing says too much at the thin rim of a dish, so a hand
    that no longer touches once its skin is drawn in that far passes too. A hold that does not change is looked at
    twice a second. Only hands the scene moves are checked, and only the props of staging.PROPS.
    For a rehearsal measurement raw gives every pair on the selected frame, before allowing for soft skin.
    """
    import play
    from model import Mesh
    import mesh_checks

    film, paint = crew(), _painters()

    def layers(k, *names):
        maps = play.cast[k].design["maps"]
        return [v for name in {maps.get(name, name) for name in names} for v in people[k][1].batches.get(name, ())]

    def pair(k, side, name, thing):
        skin, give = mesh_checks.hands(people[k][1], play.cast[k])["LR".index(side)], film._give(k, side, name)
        if raw:
            return f"{k}.{side}", skin, name, thing, give
        drawn = skin.copy()
        drawn[:, :3] -= give * drawn[:, 3:6]
        clear = not mesh_checks.hits(drawn, thing, include_edges=True)
        return f"{k}.{side}", drawn if clear else skin, name, thing, 0 if clear else give

    for k in people:
        for side in film.arms(k, f):
            for j in people:
                if head := layers(j, "head"):
                    first, skin, _, _, give = pair(k, side, j, head)
                    yield first, skin, f"{j}'s head", head, give
        held = [(name, side) for name, side in film._grasps(k, f) if name in paint and shown(name, f)]
        for name in dict(held):
            thing = draw(Mesh(), f, {name})
            yield from (pair(k, side, name, thing) for other, side in held
                        if other == name and (raw or f % 15 == 0 or not film.steady(k, side, name, f)))
            for word, own in (("head", layers(k, "head")), ("clothes", layers(k, "coat", "cloth"))):
                if own:
                    yield name, thing, f"{k}'s {word}", own


def unchecked(play):
    """A line for each thing that hands touch but staging.PROPS does not draw, so that nobody takes it for checked."""
    if not used(play):
        return []
    film = crew()
    held = {film.thing(k) for steps in film.steps.values() for _, k, _ in steps if k}
    held |= {name for name, row in film.stage["props"].items() if "grip" in row}
    return [f"nothing checks hands against {name}, add how it looks to PROPS in staging.py"
            for name in sorted(held - {None} - _painters().keys())]


def check(play, near=0.012):
    """Report reach misses on sampled visible poses, up to five per hand contact and nine per walking foot."""
    if not used(play):
        return []
    film, out = crew(), []

    def seen(actor, a, b, count=5):
        on = [f for f in range(max(0, a), min(play.N, b)) if actor in play.cut[f]["visible"]]
        return [on[i] for i in sorted({round(j * (len(on) - 1) / (count - 1)) for j in range(count)})] if on else []

    def worst(actor, frames, bone, wanted):
        return max(((float(np.linalg.norm(play.pose(actor, f)["P"][bone] - wanted(f))), f) for f in frames), default=(0, 0))

    for (actor, side), steps in film.steps.items():
        for i, step in enumerate(steps):
            if not film.touches(step[1]):
                continue
            end = film._begins(steps[i + 1]) if i + 1 < len(steps) else play.N
            miss, f = worst(actor, seen(actor, film._lands(step), end), "wrist." + side, lambda f: film.arm(actor, side, f)["wrist"])
            if miss > near:
                out.append(f"{step[1].partition('/')[0]}: {actor}'s {'left' if side == 'L' else 'right'} hand stops {1000 * miss:.0f} mm "
                           f"short of {film.beats[step[1]]['hand']['to']} on frame {f}, bring them closer or let the body lean")
    for actor, spans in film.ground.spans.items():
        for begin, _, go in spans:
            for side in SIDES if go else ():
                miss, f = worst(actor, seen(actor, begin, begin + go.over, 9), "foot." + side, lambda f: go.feet(f)[side][0])
                if miss > near:
                    advice = ("check the seat height and distance to the standing position" if isinstance(go, footwork.SeatChange)
                              else "give the walk more time or a shorter step")
                    out.append(f"{actor}'s {'left' if side == 'L' else 'right'} foot is {1000 * miss:.0f} mm off its step on frame {f}, "
                               + advice)
    return out
