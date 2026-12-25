"""Where bodies are: sitting, standing and walking with feet that stay where they are put.

A walk is planned as footprints. Each foot lands where the body will be half a step later and does
not move until it is lifted again, so it cannot slide, whatever the path, the pace or the turn.

GAITS: speed is metres a second and step the metres between footfalls. lift is how high a foot
swings, bob and sway move the hips, swing moves the hands, all in metres. lean is degrees
forward at full speed, and crouch lowers the hips in metres.
"""

import numpy as np

from acting import near, ramp
from gestures import fields, number, require

GAITS = {
    "walk": dict(speed=1.2, step=0.62, lift=0.07, bob=0.016, sway=0.016, swing=0.17, lean=2.5, crouch=0.018),
    "stroll": dict(speed=0.8, step=0.52, lift=0.055, bob=0.012, sway=0.02, swing=0.11, lean=1.0, crouch=0.012),
    "hurry": dict(speed=1.8, step=0.74, lift=0.09, bob=0.024, sway=0.012, swing=0.25, lean=7.0, crouch=0.035),
    "creep": dict(speed=0.45, step=0.36, lift=0.11, bob=0.008, sway=0.028, swing=0.04, lean=12.0, crouch=0.08),
}

WALK = "to via face gait over leaving keep"
PLACE = "sit stand seat"

STAND, SEAT, PAD, LEG = 0.96, 0.118, 0.436, 0.9
SOLE = np.array([[x, -0.092, z] for x in (-0.055, 0.0, 0.055) for z in (-0.075, 0.0, 0.1, 0.17, 0.209)])


def tables(scene):
    """Check a scene's own gaits. A row fills in whatever it leaves out from an ordinary walk."""
    rows = scene.get("gaits", {})
    require(isinstance(rows, dict), "gaits", "name each one")
    for name, row in rows.items():
        require(isinstance(row, dict) and set(row) <= set(GAITS["walk"]) and all(number(v) and v >= 0 for v in row.values()),
                f"gaits.{name}", f"use numbers for {', '.join(GAITS['walk'])}")
    return {"gaits": {name: GAITS["walk"] | row for name, row in rows.items()}}


def spot(value, marks, where, size=3):
    """A full [x, z, heading] placement, or an [x, z] walk target that can also be a mark."""
    if size == 2 and isinstance(value, str):
        require(value in marks, where, f"name a mark: {', '.join(marks) or 'the scene has none'}")
        return [marks[value][0], marks[value][2]]
    require(isinstance(value, list) and len(value) == size and all(map(number, value)), where,
            "give [x, z, heading in degrees]" if size == 3 else "give [x, z] in metres")
    return [float(v) for v in value]


def placed(row, marks, where):
    """Where someone is from now on, from {"sit": [x, z, heading]} or {"stand": [x, z, heading]}."""
    kind = "sit" if "sit" in row else "stand"
    require(kind == "sit" or "seat" not in row, where, "seat is the height of a chair, so it goes with sit")
    require(("sit" in row) != ("stand" in row), where, 'say either "sit" or "stand" as [x, z, heading in degrees]')
    x, z, heading = spot(row[kind], marks, where)
    height = row.get("seat", PAD) if kind == "sit" else STAND
    require(number(height) and 0.05 < height < 1.4, where, "give the seat's height in metres")
    return dict(kind=kind, x=x, z=z, heading=heading, seat=float(height))


def place(cue, profile, scene):
    """Put someone somewhere at once, for a cut to a new place."""
    key, actor = cue["id"], cue["actor"]
    fields(cue, f"id do actor at {PLACE}", key)
    require(actor in scene.here, key, f'give {actor} an initial "sit" or "stand" in actors before using place')
    now = placed(cue, scene.marks, key)
    scene.here[actor] = now
    return dict(begin=0, finish=1, gain=1, controls=[], ground=now)


def rounded(points):
    """Round the corners of a path and return it with the distance walked at each point."""
    path = np.array(points, float)
    for _ in range(3):
        if len(path) > 2:
            a, b = path[:-1], path[1:]
            path = np.concatenate([path[:1], np.stack([0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b], 1).reshape(-1, 2)[1:-1], path[-1:]])
    return path, np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]


def walk(cue, profile, scene):
    """Timing and route of one walk. `at` is when it arrives, or sets off with "leaving": true."""
    key, actor = cue["id"], cue["actor"]
    fields(cue, f"id do actor at {WALK} " + " ".join(GAITS["walk"]), key)
    here = scene.here.get(actor)
    require(here and here["kind"] == "stand", key, f'give {actor} a place to walk from, "stand": [x, z, heading]')
    table = GAITS | scene.own.get("gaits", {})
    require(cue.get("gait", "walk") in table, key, f"choose a gait from {', '.join(sorted(table))}")
    gait = dict(table[cue.get("gait", "walk")])
    for name in gait.keys() & cue.keys():
        require(number(cue[name]) and cue[name] >= 0, key, f"use a number for {name}")
        gait[name] = float(cue[name])
    require(gait["speed"] > 0.05 and gait["step"] > 0.1, key, "use a faster or longer step")
    start = [here["x"], here["z"]]
    to = spot(cue["to"], scene.marks, key, 2) if "to" in cue else start
    require("to" in cue or "face" in cue, key, 'say where to walk "to", or which way to "face"')
    path = [start, *(spot(p, scene.marks, key, 2) for p in cue.get("via", [])), to]
    path = [p for i, p in enumerate(path) if i == 0 or np.hypot(p[0] - path[i - 1][0], p[1] - path[i - 1][1]) > 1e-6]
    route, along = rounded(path)
    length = float(along[-1])
    last = np.degrees(np.arctan2(*(route[-1] - route[-2]))) if length > 0.02 else here["heading"]
    face = cue.get("face", here["heading"] if cue.get("keep") else float(last))
    if isinstance(face, str):
        mark = spot(face, scene.marks, key, 2)
        face = float(np.degrees(np.arctan2(mark[0] - to[0], mark[1] - to[1])))
    require(number(face), key, "give a heading in degrees or a mark to face")
    face = float(near(face, here["heading"]))
    ways = [here["heading"], face] if length < 0.02 or cue.get("keep") else [here["heading"], *headings(route), face]
    turning = float(sum(abs(near(b, a) - a) for a, b in zip(ways, ways[1:])))
    natural = 30 * length / gait["speed"] + 14 * min(1, length / 0.5) + 9 * max(0, turning - 45) / 90
    over = cue.get("over", max(16, round(natural / profile.get("tempo", 1))))
    require(type(over) is int and 4 <= over <= 1800, key, "use whole frames for over")
    leaving = bool(cue.get("leaving"))
    scene.here[actor] = now = dict(kind="stand", x=to[0], z=to[1], heading=face, seat=here["seat"])
    return dict(begin=0 if leaving else -over, finish=over + 1 if leaving else 1, gain=1, controls=[],
                ground=dict(now, walk=dict(path=path, over=over, leaving=leaving, keep=bool(cue.get("keep")), **gait)))


def headings(route):
    step = np.diff(route, axis=0)
    return np.degrees(np.unwrap(np.arctan2(step[:, 0], step[:, 1])))


class Walk:
    """One walk on its own clock: the hips' track and a list of footprints."""

    def __init__(self, before, after, begin):
        go = self.go = after["walk"]
        self.begin, self.over = begin, go["over"]
        t = np.arange(self.over + 1) / self.over
        a = min(0.42, 13 / self.over)
        x = np.clip(np.minimum(t, 1 - t) / a, 0, 1)
        self.pace = x * x * (3 - 2 * x)
        gone = np.r_[0, np.cumsum((self.pace[1:] + self.pace[:-1]) / 2)]
        gone /= gone[-1]
        route, along = rounded(go["path"])
        length = along[-1]
        s = gone * length
        self.x, self.z = np.interp(s, along, route[:, 0]), np.interp(s, along, route[:, 1])
        first, last = before["heading"], after["heading"]
        if length < 0.02 or go["keep"]:
            self.heading = first + (last - first) * ramp(t, 0, 1)
        else:
            middle = (along[1:] + along[:-1]) / 2
            way = np.interp(s, middle, near(headings(route)[0], first) + headings(route) - headings(route)[0])
            settle = min(0.45, 0.42 / length)
            end = near(last, way[-1])
            into, out = ramp(s / length, 0, settle), ramp(s / length, 1 - settle, 1)
            self.heading = first + into * (way - first) + out * (end - way)
        self.end = self.heading[-1]
        effort = np.hypot(np.gradient(s) / go["step"], np.gradient(self.heading) / 62)
        effort = np.r_[0, np.cumsum((effort[1:] + effort[:-1]) / 2)]
        self.count = max(1, round(float(effort[-1])))
        self.effort = effort / max(effort[-1], 1e-9) * self.count
        turn = near(self.heading[min(len(t) - 1, max(1, len(t) // 3))], first) - first
        self.lead = 1 if turn > 4 or (abs(turn) <= 4 and before.get("lead", 1) < 0) else -1
        self.prints = {1: [(-99.0, -99.0, 0.0)], -1: [(-99.0, -99.0, 0.0)]}
        beat = min(14.0, 30 * go["step"] / go["speed"])
        for i in range(1, self.count + 2):
            down = self.when(i - 0.5, beat)
            up = max(self.when(i - 1.5, beat) + 0.1 * beat, down - 15)
            side = self.lead if i % 2 else -self.lead
            self.prints[side].append((max(up, self.prints[side][-1][1] + 1), down, min(i, self.count)))
        self.stop = max(p[-1][1] for p in self.prints.values())
        self.foot = -side

    def when(self, effort, beat):
        """The frame, on the walk's clock, by which this many steps' worth of ground is covered."""
        if effort < 0:
            return effort * beat
        if effort > self.count:
            return self.over + (effort - self.count) * beat
        return float(np.interp(effort, self.effort, np.arange(len(self.effort)) + np.arange(len(self.effort)) * 1e-9))

    def under(self, effort, side):
        """The flat foot that belongs under the hips once this much ground is covered."""
        i = float(np.interp(effort, self.effort, np.arange(len(self.effort)) + np.arange(len(self.effort)) * 1e-9))
        x, z, heading = (np.interp(i, np.arange(len(v)), v) for v in (self.x, self.z, self.heading))
        a = np.radians(heading)
        out, on = side * 0.126, 0.057 - 0.025 * side
        return np.array([x + np.cos(a) * out + np.sin(a) * on, 0.0, z - np.sin(a) * out + np.cos(a) * on]), heading

    def feet(self, f):
        """Ankle and foot rotation on each side at a frame of the film."""
        from ensemble.perform import rot

        t = f - self.begin
        out = {}
        for side in (1, -1):
            steps = self.prints[side]
            i = max(j for j, (up, _, _) in enumerate(steps) if up <= t)
            up, down, effort = steps[i]
            here, turn = self.under(effort, side)
            now = float(np.interp(np.clip(t, 0, self.over), np.arange(len(self.effort)), self.effort))
            if t < down:
                old, was = self.under(steps[i - 1][2], side)
                u = (t - up) / (down - up)
                glide = u * u * (3 - 2 * u)
                stride = min(1.0, np.linalg.norm(here - old) / max(self.go["step"], 1e-6))
                flat = old + (here - old) * glide
                angle = was + (turn - was) * glide
                pitch = stride * (26 * (1 - ramp(np.array(u), 0, 0.45)) - 13 * ramp(np.array(u), 0.55, 1))
                height = self.go["lift"] * (0.35 + 0.65 * stride) * np.sin(np.pi * min(1, u)) ** 0.9
            else:
                flat, angle, height = here, turn, 0.0
                after = steps[i + 1] if i + 1 < len(steps) else None
                late = float(ramp(np.array(t), after[0] - 6, after[0])) if after else 0.0
                far = min(1.0, np.linalg.norm(self.under(after[2], side)[0] - here) / self.go["step"]) if after else 0.0
                landed = 1 - float(ramp(np.array(t), down, down + 4)) if i else 0.0
                old = np.linalg.norm(here - self.under(steps[i - 1][2], side)[0]) if i else 0.0
                pitch = 26 * late * far - 13 * landed * min(1.0, old / self.go["step"])
                now = 0.0
            toe = rot(pitch, angle + 9 * side, 0)
            pivot = np.array([0, -0.092, 0.209 if pitch > 0 else -0.075])
            level = rot(0, angle + 9 * side, 0)
            ankle = flat + (level - toe) @ pivot
            ankle[1] = height - (SOLE @ toe.T)[:, 1].min()
            out["L" if side > 0 else "R"] = ankle, toe, None
        return out


def eased(need, span=5):
    """At least as much as is needed on every frame, without a sharp start or end."""
    wide = np.lib.stride_tricks.sliding_window_view(np.pad(need, 2 * span, "edge"), 2 * span + 1).max(1)
    return np.convolve(wide, np.ones(2 * span + 1) / (2 * span + 1), "valid")


class Ground:
    """Every placed actor's hips, seat and feet on every frame."""

    def __init__(self, starts, beats, count):
        self.count, self.spans, self.walks = count, {}, {}
        for actor, start in starts.items():
            spans = [(0, start, None)]
            cues = sorted((b for b in beats.values() if b["actor"] == actor and "ground" in b), key=lambda b: b["start"])
            for b in cues:
                now = b["ground"]
                before = spans[-1][1]
                if "walk" in now:
                    begin = b["peak"] if now["walk"]["leaving"] else b["peak"] - now["walk"]["over"]
                    go = Walk(before, now, begin)
                    free = spans[-1][0] + (spans[-1][2].over if spans[-1][2] else 0) if len(spans) > 1 else begin
                    require(begin >= free, actor, f"let one walk finish before the next, this one sets off on frame {begin} "
                                                  f"and the one before ends on {free}")
                    spans.append((begin, dict(now, heading=go.end, lead=go.foot), go))
                else:
                    spans.append((b["peak"], now, None))
            self.spans[actor] = spans

    def span(self, actor, f):
        found = self.spans[actor][0]
        for span in self.spans[actor]:
            if span[0] <= f or span[2] and span[0] + min(p[1][0] for p in span[2].prints.values() if len(p) > 1) <= f:
                found = span
        return found

    def rows(self, actor):
        """Columns for a whole film: hips, chest and head headings, seat, resting hands and lifted feet."""
        n = self.count
        out = {c: np.zeros(n) for c in ("x", "y", "z", "bx", "by", "yaw", "hips", "seat", "pitch", "walk", "bz",
                                        "lx", "ly", "lz", "rx", "ry", "rz", "lcurl", "rcurl", "swing")}
        out["lcurl"] += 0.24
        out["rcurl"] += 0.24
        spans = self.spans[actor]
        for i, (begin, now, go) in enumerate(spans):
            end = spans[i + 1][0] if i + 1 < len(spans) else n
            f = np.arange(max(0, begin), min(n, end))
            if not len(f):
                continue
            sit = now["kind"] == "sit"
            x, z, heading, y = (np.full(len(f), float(v)) for v in
                                (now["x"], now["z"], now["heading"], now["seat"] + SEAT if sit else now["seat"]))
            extra = dict.fromkeys(("hips", "by", "bx", "swing", "walk"), np.zeros(len(f)))
            if go:
                t = np.clip(f - begin, 0, go.over)
                x, z, heading = go.x[t], go.z[t], go.heading[t].copy()
                effort, pace = go.effort[t], go.pace[t]
                beat = np.cos(np.pi * (effort - 0.5)) * go.lead * pace
                a = np.radians(heading)
                side = go.go["sway"] * go.lead * np.cos(np.pi * (effort - 1)) * pace
                x, z = x + np.cos(a) * side, z - np.sin(a) * side
                y = y - pace * go.go["crouch"] + pace * go.go["bob"] * np.cos(2 * np.pi * effort)
                y = y - eased(np.maximum(0, y - self.reach(go, f, x, z, heading)))
                stride = min(1.0, go.go["step"] / 0.6)
                extra = dict(hips=-4.5 * stride * beat, by=3.2 * stride * beat, bx=go.go["lean"] * pace,
                             swing=go.go["swing"] * beat, walk=self.lifts(go, f))
            out["x"][f], out["y"][f], out["z"][f], out["seat"][f] = x, y, z, float(sit)
            out["hips"][f], out["by"][f] = heading + extra["hips"], heading + extra["by"]
            out["yaw"][f], out["bx"][f] = heading, extra["bx"] + (2 if sit else 1)
            out["pitch"][f], out["walk"][f], out["swing"][f] = 1, extra["walk"], extra["swing"]
        self.hands(out)
        return out

    def reach(self, go, f, x, z, heading):
        """The highest the hips can be with both feet where they are."""
        out = np.full(len(f), 9.0)
        for i, frame in enumerate(f):
            a = np.radians(heading[i])
            for s, (ankle, _, _) in zip((1, -1), go.feet(frame).values(), strict=True):
                dx = ankle[0] - x[i] - np.cos(a) * s * 0.117 - np.sin(a) * 0.056
                dz = ankle[2] - z[i] + np.sin(a) * s * 0.117 - np.cos(a) * 0.056
                out[i] = min(out[i], ankle[1] - 0.0066 + np.sqrt(max(0.05, LEG**2 - dx * dx - dz * dz)))
        return out

    def lifts(self, go, f):
        """The walk column: above zero while the left foot is up and below zero for the right."""
        out = np.zeros(len(f))
        for side in (1, -1):
            for up, down, _ in go.prints[side][1:]:
                u = (f - go.begin - up) / (down - up)
                out += side * np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)), 0)
        return out

    def hands(self, out):
        """Plausible wrists for a pose that nobody refines: hanging when standing, on the thighs when sitting."""
        a = np.radians(out["hips"])
        sit = out["seat"] > 0
        for s, side in ((1, "l"), (-1, "r")):
            across = np.where(sit, 0.17, 0.238) * s
            on = np.where(sit, 0.25, 0.045) - s * out["swing"]
            out[side + "x"] = out["x"] + np.cos(a) * across + np.sin(a) * on
            out[side + "z"] = out["z"] - np.sin(a) * across + np.cos(a) * on
            out[side + "y"] = np.where(sit, out["y"] + 0.118, 0.835)

    def feet(self, actor, f):
        """Ankles for hands.repose while someone walks, and after it where the last step left them."""
        begin, now, go = self.span(actor, f)
        return go.feet(f) if go else {}
