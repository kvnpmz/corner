"""Acting for scene cues: who looks where and how, what they feel, and the small life between cues.

A look aims at a person, a mark, a prop or a point and keeps the eyes there while bodies move,
nod and lean. The eyes go first, the head follows, the shoulders last. A mood stays until the
next one. Idle life is breath, sway, blinks and small nods on stressed syllables.

MANNERS, MOODS and IDLES are interchangeable performances. A cue may override any number in one,
and a scene may add its own under "manners", "moods" and "idles".

MANNERS, how someone turns to look: eyes, lag and head are frames, for the eyes' own move, the
wait before the head follows and the head's move. share and body are the parts of the angle the
head and the shoulders take, 0 to 1, and twist is the most the shoulders give. free is the degrees
that need no head at all, and dip lowers the chin in mid-turn. "already": true makes any of them
finished by the cue's own frame, and "cheat" stops a look that many degrees short, which keeps the
face open to the camera.

MOODS, what a feeling does to face and posture: smile and brow run from about -1.2 to 1.4. tilt
leans the head to the actor's right shoulder, pitch lowers the chin and bx leans forward.

IDLES, what a body does by itself: breath and sway are degrees, period and blink are seconds,
drift is the slow wander of a head that holds a look, and nod scales the nods while speaking.
A shot's declared hold stops all of it, and "life" on a mood, from 0 to 1, says how much one person
keeps while that mood lasts.
"""

from zlib import crc32

import numpy as np

from gestures import fields, number, require

MANNERS = {
    "turn": dict(eyes=4, lag=3, head=15, share=0.78, free=4, body=0.14, twist=14, dip=1.5),
    "eyes": dict(eyes=4, lag=0, head=8, share=0, free=0, body=0, twist=0, dip=0),
    "snap": dict(eyes=3, lag=1, head=8, share=0.88, free=2, body=0.1, twist=8, dip=0),
    "slow": dict(eyes=7, lag=6, head=28, share=0.85, free=2, body=0.22, twist=22, dip=2),
    "whole": dict(eyes=4, lag=3, head=18, share=0.86, free=0, body=0.45, twist=50, dip=2),
    "sidelong": dict(eyes=5, lag=3, head=14, share=0.34, free=0, body=0, twist=0, dip=0),
}

MOODS = {
    "neutral": dict(smile=0),
    "warm": dict(smile=0.95, brow=0.52),
    "amused": dict(smile=0.62, brow=0.24, tilt=3),
    "grin": dict(smile=0.95, brow=0.12, tilt=-3.4),
    "proud": dict(smile=0.92, brow=0.44, tilt=4, pitch=-3, bx=-4),
    "cold": dict(smile=-0.9, brow=-0.9),
    "glare": dict(smile=-0.42, brow=-0.62, pitch=3, bx=4),
    "affront": dict(smile=-0.52, brow=0.6, tilt=6, pitch=-3),
    "hurt": dict(smile=-1.05, brow=-0.85, pitch=4),
    "worry": dict(smile=-0.36, brow=0.41),
    "alarm": dict(smile=-0.43, brow=0.83, pitch=-2, bx=-2),
    "doubt": dict(smile=-0.12, brow=0.62, tilt=-6, bx=-4),
    "quizzical": dict(brow=0.95, tilt=10),
    "strain": dict(smile=-0.52, brow=-0.7),
}

LOOK = "to manner miss cheat until already"
FEEL = "mood strength over values until life"

IDLES = {
    "calm": dict(breath=0.85, period=3.8, sway=0.5, drift=1.1, blink=3.6, nod=0.7),
    "still": dict(breath=0.5, period=4.6, sway=0.2, drift=0.4, blink=5.6, nod=0.3),
    "tense": dict(breath=1.0, period=2.7, sway=0.3, drift=0.5, blink=2.3, nod=0.4),
    "lively": dict(breath=1.0, period=3.2, sway=0.9, drift=2.2, blink=3.0, nod=1.2),
}

COLUMNS = ("x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips "
           "lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load").split()
EYES = np.array([0, -0.001477, 0.0739555])
REACH = 29.0, 23.0
COMFORT = 21.0, 19.0
NECK, NOD, LEVEL = 60.0, 45.0, 0.55
STEADY = np.exp(-(np.linspace(-3, 3, 25) ** 2) / 2)
STEADY /= STEADY.sum()


def chosen(name, table, extra, where, what):
    """One named strategy, from the scene's own table or the engine's."""
    options = table | (extra or {})
    require(isinstance(name, str) and name in options, where, f"choose a {what} from {', '.join(sorted(options))}")
    return dict(options[name])


def tables(scene):
    """Check a scene's own manners, moods and idles. A row fills in whatever it leaves out."""
    own = {}
    for field, table, model in (("manners", MANNERS, "turn"), ("moods", MOODS, None), ("idles", IDLES, "calm")):
        rows = scene.get(field, {})
        require(isinstance(rows, dict), field, "name each one, as in {\"smug\": {\"smile\": 0.4}}")
        allowed = set(table[model]) if model else {"smile", "brow", "tilt", "pitch", "bx", "gazeX", "gazeY"}
        for name, row in rows.items():
            require(isinstance(row, dict) and row and set(row) <= allowed and all(map(number, row.values())),
                    f"{field}.{name}", f"use numbers for {', '.join(sorted(allowed))}")
        own[field] = {name: (table[model] if model else {}) | row for name, row in rows.items()}
    return own


def place(value, known, where):
    """Something to look at or reach: an actor, a prop, a mark, or a part of one, such as M.mouth."""
    if isinstance(value, str):
        head = value.partition(".")[0]
        require(head in known, where, f"name one of {', '.join(sorted(known))}, or give [x, y, z]")
        return value
    require(isinstance(value, list) and len(value) in (2, 3) and all(map(number, value)), where,
            "name an actor, prop or mark, give [x, y, z] in metres, or [degrees left, degrees up]")
    return value


def look(cue, profile, scene):
    """Timing and settings of one look."""
    key = cue["id"]
    fields(cue, f"id do actor at {LOOK} " + " ".join(MANNERS["turn"]), key)
    require("to" in cue, key, 'say what to look "to", or null to look ahead again')
    manner = chosen(cue.get("manner", "turn"), MANNERS, scene.own["manners"], key, "manner")
    for name in MANNERS["turn"]:
        if name in cue:
            require(number(cue[name]), key, f"use a number for {name}")
            manner[name] = cue[name]
    tempo = profile.get("tempo", 1)
    for name in ("eyes", "lag", "head"):
        value = manner[name] if name in cue else round(manner[name] / tempo)
        require(value == int(value) and 0 <= value <= 300, key, f"use whole frames for {name}")
        manner[name] = int(value)
    if cue.get("already"):
        manner.update(eyes=0, lag=0, head=0, dip=0)
    miss = cue.get("miss", [0, 0])
    require(isinstance(miss, list) and len(miss) == 2 and all(map(number, miss)), key,
            "give miss as [degrees left, degrees up]")
    cheat = cue.get("cheat", 0)
    require(number(cheat) and 0 <= cheat <= 120, key, "cheat is how many degrees short of the target to stop, 0 to 120")
    target = None if cue["to"] is None else place(cue["to"], scene.known, key)
    require(target != cue["actor"], key, "look at someone else")
    return dict(begin=-manner["eyes"], finish=manner["lag"] + manner["head"] + 1, gain=1,
                controls=["yaw", "pitch", "gazeX", "gazeY"], look=dict(to=target, miss=miss, cheat=cheat, **manner))


def feel(cue, profile, scene):
    """Timing and settings of one lasting mood."""
    key = cue["id"]
    fields(cue, f"id do actor at {FEEL}", key)
    values = {}
    if cue.get("mood") is not None or "values" not in cue:
        values = chosen(cue.get("mood", "neutral"), MOODS, scene.own["moods"], key, "mood")
    more = cue.get("values", {})
    allowed = {"smile", "brow", "tilt", "pitch", "bx", "gazeX", "gazeY"}
    require(isinstance(more, dict) and set(more) <= allowed and all(map(number, more.values())), key,
            f"use numbers for {', '.join(sorted(allowed))}")
    gain = cue.get("strength", profile.get("strength", 1))
    require(number(gain) and 0 <= gain <= 3, key, "use a strength from 0 to 3")
    over = cue.get("over", max(1, round(12 / profile.get("tempo", 1))))
    require(type(over) is int and 0 <= over <= 600, key, "use whole frames for over")
    life = cue.get("life", 1)
    require(number(life) and 0 <= life <= 1, key, "life is how much idle movement is left, from 0 for frozen to 1")
    values = {name: v * gain for name, v in values.items()} | more
    return dict(begin=-over, finish=1, gain=1, controls=[c for c in values if c != "tilt"], feel=values, over=over, life=life)


def idle(value, where, own):
    """A named idle, or an object with a style and any numbers to change."""
    if isinstance(value, str):
        value = {"style": value}
    fields(value, "style " + " ".join(IDLES["calm"]), where)
    row = chosen(value.get("style", "calm"), IDLES, own["idles"], where, "idle style")
    row.update({name: v for name, v in value.items() if name != "style"})
    require(all(map(number, row.values())) and row["period"] > 0 and row["blink"] >= 0, where, "use numbers")
    return row


class Life:
    """Moods, idle life and eyelines of one performance, added around its gestures.

    Built from the plain rows before the gestures, and finished after them.
    """

    def __init__(self, scene, events, board, beats, specs, tracks, slots, art, crew=None):
        own = tables(scene)
        self.beats, self.specs, self.tracks, self.slots = beats, specs, tracks, slots
        self.events, self.shots, self.crew = events, board["shots"], crew
        self.frames = np.arange(board["frames"])
        self.looks, self.tilts, self.idles, self.calm, self.typed, self.places = {}, {}, {}, {}, {}, {}
        for k in tracks:
            mine = [c for c, b in beats.items() if b["actor"] == k]
            self.looks[k] = [c for c in mine if "look" in specs[c]]
            feels = [c for c in mine if "feel" in specs[c]]
            profile = scene["actors"][k]
            if not (self.looks[k] or feels or "idle" in profile):
                continue
            missing = set(COLUMNS) - slots.keys()
            require(not missing, k, f"looks, moods and idles need the standard columns, add {sorted(missing)}")
            self.typed[k] = {a: [beats[c]["peak"] for c in mine if beats[c]["action"] == a] for a in ("blink", "nod")}
            self.tilts[k] = None
        self.plain = {k: tracks[k].copy() for k in self.typed}
        for k in self.typed:
            feels = [c for c, b in beats.items() if b["actor"] == k and "feel" in specs[c]]
            if feels:
                self.tilts[k] = moods(tracks[k], slots, feels, beats, specs, self.frames)
            if "idle" in scene["actors"][k]:
                self.idles[k] = style = idle(scene["actors"][k]["idle"], k, own)
                self.calm[k] = liveliness(self.shots, k, feels, beats, specs, self.frames)
                alive(tracks[k], slots, k, style, events, art[k], self.calm[k], self.frames, self.typed[k]["nod"])

    def target(self, to, eyes, span, settled):
        """Where a look goes on every frame of its span: another actor's eyes, or any place the crew knows."""
        if isinstance(to, list):
            return np.broadcast_to(np.asarray(to, float), (len(self.frames), 3))
        if to in eyes:
            return self.steady(eyes[to])
        a, b = max(0, span[0]), min(len(self.frames), span[1])
        if (to, a, b) not in self.places or settled:
            self.places[to, a, b] = np.array([self.crew.spot(to, f)[0] for f in range(a, b)])
        found = self.places[to, a, b]
        return self.steady(found[np.clip(self.frames - a, 0, len(found) - 1)])

    def steady(self, points):
        """A moving target as eyes follow it. Nobody's eyes jump because someone off screen did."""
        out = points.copy()
        for shot in self.shots:
            part = np.pad(points[shot["start"]:shot["end"]], ((12, 12), (0, 0)), "edge")
            out[shot["start"]:shot["end"]] = np.stack([np.convolve(v, STEADY, "valid") for v in part.T], 1)
        return out

    def finish(self):
        """Aim the eyes, tilt the heads and close the lids, now that every gesture is in place."""
        cues = {k: v for k, v in self.looks.items() if v}
        turns = {}
        if cues:
            turns = eyelines(self.tracks, self.plain, self.slots, cues, self.beats, self.specs, self.tilts, self.target)
        for k, amount in self.tilts.items():
            if amount is not None:
                tilt(self.tracks[k], self.slots, amount)
        for k, style in self.idles.items():
            self.tracks[k][:, self.slots["blink"]] += blinks(
                k, style, self.events, self.shots, self.frames, self.typed[k]["blink"], turns.get(k, []), self.calm[k])


def ramp(f, a, b):
    """Ease from 0 at frame a to 1 at frame b, for a whole array of frames."""
    if b <= a:
        return (f >= b).astype(float)
    t = np.clip((f - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def chain(cues, beats):
    """An actor's lasting cues in order. One with `until` hands back to the one before it."""
    rows = sorted(((beats[k]["peak"], i, k) for i, k in enumerate(cues)))
    steps, stack = [], [None]
    timeline = [(at, 0, i, k) for at, i, k in rows]
    timeline += [(beats[k]["until"], 1, i, k) for _, i, k in rows if "until" in beats[k]]
    for at, back, _, k in sorted(timeline):
        if back:
            if k not in stack:
                continue
            current = stack[-1] == k
            stack.remove(k)
            if current:
                steps.append((at, stack[-1], k))
        else:
            if "until" not in beats[k]:
                stack = [None]
            stack.append(k)
            steps.append((at, k, k))
    return steps


def moods(track, slots, cues, beats, specs, frames):
    """Blend an actor's lasting moods and add them. Returns the tilt, which has no column."""
    names = sorted({c for k in cues for c in specs[k]["feel"]})
    state = {c: np.zeros(len(frames)) for c in names}
    for at, k, manner in chain(cues, beats):
        goal = specs[k]["feel"] if k else {}
        w = ramp(frames, at - specs[manner]["over"], at) if k == manner else ramp(frames, at, at + specs[manner]["over"])
        for c in names:
            state[c] += w * (goal.get(c, 0) - state[c])
    for c in names:
        if c != "tilt":
            track[:, slots[c]] += state[c]
    return state.get("tilt")


def stresses(jaw, start, end, gap=24):
    """The loudest syllables of a take, strongest first, at least `gap` frames apart."""
    voice = np.convolve(jaw[start:end], [0.25, 0.5, 0.25], "same")
    peaks = [i for i in range(1, len(voice) - 1) if voice[i - 1] <= voice[i] > voice[i + 1] and voice[i] > 0.55]
    kept = []
    for i in sorted(peaks, key=lambda i: -voice[i]):
        if all(abs(i - j) >= gap for j in kept):
            kept.append(i)
    return [(start + i, float(voice[i])) for i in kept]


def liveliness(shots, actor, feels, beats, specs, frames):
    """How much idle movement is left on each frame: none in a declared hold of a shot, and what the mood's life says."""
    out, spans = np.ones(len(frames)), []
    for at, k, by in chain(feels, beats):
        over = specs[by]["over"]
        out += (ramp(frames, at - over, at) if k == by else ramp(frames, at, at + over)) * ((specs[k]["life"] if k else 1) - out)
    for shot in shots:
        if "hold" in shot and actor in shot["visible"]:
            a, b = shot["hold"]["start"], shot["hold"]["end"]
            if spans and spans[-1][1] == a:
                a = spans.pop()[0]
            spans.append((a, b))
    for a, b in spans:
        out = np.minimum(out, 1 - ramp(frames, a - 1, a + 7) + ramp(frames, b - 7, b + 1))
    return out


def alive(track, slots, actor, style, events, art, calm, frames, typed):
    """Breath, sway, a wandering head and nods on stressed syllables."""
    rng = np.random.default_rng(crc32(actor.encode()))
    phase = rng.uniform(0, 2 * np.pi, 6)
    t = frames / 30
    breath = np.sin(2 * np.pi * t / (style["period"] * rng.uniform(0.94, 1.06)) + phase[0])
    talking = np.zeros(len(frames))
    lines = [e for e in events if e["speaker"] == actor]
    for e in lines:
        talking = np.maximum(talking, ramp(frames, e["start"] - 6, e["start"] + 6) - ramp(frames, e["end"] - 6, e["end"] + 8))

    def wander(a, b, slow, fast):
        return 0.62 * np.sin(2 * np.pi * t / slow + phase[a]) + 0.38 * np.sin(2 * np.pi * t / fast + phase[b])

    amount = style["drift"] * (1 + 0.9 * talking)
    track[:, slots["bx"]] += calm * style["breath"] * breath
    track[:, slots["pitch"]] += calm * (0.8 * style["breath"] * breath + 0.7 * amount * wander(1, 2, 5.3, 2.9))
    track[:, slots["yaw"]] += calm * amount * wander(3, 4, 6.7, 3.7)
    track[:, slots["bz"]] += calm * style["sway"] * np.sin(2 * np.pi * t / 7.9 + phase[5])
    nods = np.zeros(len(frames))
    for e in lines:
        for i, (peak, voice) in enumerate(stresses(art[:, 0], e["start"], e["end"])[: 1 + (e["end"] - e["start"]) // 45]):
            if not any(abs(peak - at) < 18 for at in typed):
                w = ramp(frames, peak - 5, peak) - ramp(frames, peak, peak + 9)
                nods = np.maximum(nods, w * voice * (1 if i == 0 else 0.6) * rng.uniform(0.75, 1.15))
    track[:, slots["pitch"]] += 5.0 * style["nod"] * nods


def blinks(actor, style, events, shots, frames, typed, turns, calm):
    """Lids that close on big looks, after lines and every few seconds, clear of cuts and typed blinks."""
    out = np.zeros(len(frames))
    if not style["blink"]:
        return out
    taken = sorted(typed)
    ends = [e["end"] for e in events if e["speaker"] == actor]
    for shot in shots:
        if actor not in shot["visible"]:
            continue
        a, b = shot["start"] + 7, shot["end"] - 7
        rng = np.random.default_rng(crc32(f"{actor}/{shot['id']}".encode()))
        wishes = [(at + 1, 0) for at, angle in turns if angle > 24]
        wishes += [(end + int(rng.integers(3, 10)), 1) for end in ends]
        at = a + rng.uniform(0.1, 0.8) * style["blink"] * 30
        while at < b:
            wishes.append((round(at), 2))
            at += 30 * max(1.1, style["blink"] * rng.lognormal(-0.08, 0.4))
        for at, rank in sorted(wishes, key=lambda w: (w[1], w[0])):
            room = 24 if rank < 2 else 0.55 * style["blink"] * 30
            if a <= at < b and calm[at] > 0.99 and all(abs(at - other) >= room for other in taken):
                taken.append(at)
                out = np.maximum(out, np.exp(-(((frames - at) / 1.8) ** 2)))
    return out


def bearing(v):
    """World direction as degrees round to the left of +Z and degrees up."""
    return (np.degrees(np.arctan2(v[:, 0], v[:, 2])),
            np.degrees(np.arctan2(v[:, 1], np.hypot(v[:, 0], v[:, 2]))))


def direction(yaw, up):
    yaw, up = np.radians(yaw), np.radians(up)
    return np.stack([np.sin(yaw) * np.cos(up), np.sin(up), np.cos(yaw) * np.cos(up)], 1)


def near(angle, about=0.0):
    return about + (angle - about + 180) % 360 - 180


def head_part(angle, manner, comfort, share=1.0):
    """How much of an angle the head takes. The eyes do the rest."""
    if not manner["share"]:
        return np.zeros_like(angle)
    size = abs(angle)
    return np.sign(angle) * np.maximum(share * manner["share"] * np.maximum(0, size - manner["free"]), size - comfort)


def eyelines(tracks, plain, slots, cues, beats, specs, tilts, targets):
    """Aim every looking actor. `tracks` hold the whole performance, `plain` the rows without cues.

    Heads move the eyes they carry, and people look at each other, so this settles in a few
    passes. Nods, leans and shakes stay on the head while the eyes keep to their mark. Eyes turn
    as far as REACH. Past COMFORT the head takes the rest whatever its share, up to NECK, and
    then the shoulders do, up to the manner's twist. Whatever is left over stays a glance that way.
    Up and down the head takes only LEVEL of its share and at most NOD, so that a face stays in the
    picture when it looks at a table, and hardly turns for something at its own feet.
    """
    from ensemble import perform
    from ensemble.perform import turned

    order = [slots[c] for c in perform.COLUMNS]
    frames = np.arange(len(next(iter(tracks.values()))))
    unseen = {k: track.copy() for k, track in tracks.items()}
    state = {}

    def head(k, track):
        place, spin = perform.heads(track[:, order])
        if tilts.get(k) is not None:
            spin = spin @ turned(np.zeros(len(frames)), np.zeros(len(frames)), tilts[k])
        return place + spin @ EYES, spin

    for k in cues:
        rows, base = unseen[k], plain[k]
        eye, spin = head(k, rows)
        gx, gy = base[:, slots["gazeX"]], base[:, slots["gazeY"]]
        ray = np.einsum("nij,nj->ni", spin, direction(gx, gy))
        hips = base[:, slots["hips"]]
        yaw, up = bearing(ray)
        state[k] = dict(hips=hips, ray=(near(yaw - hips), up), body=base[:, slots["by"]] - hips,
                        yaw=near(base[:, slots["yaw"]] - hips), pitch=base[:, slots["pitch"]],
                        steps=chain(cues[k], beats))
        first = min(at - specs[m]["look"]["eyes"] for at, _, m in state[k]["steps"])
        at, left, m = state[k]["steps"][-1]
        way = specs[m]["look"]
        last = len(frames) if left else at + max(way["eyes"], way["lag"] + 2 + int(np.ceil(1.4 * way["head"])))
        state[k]["live"] = (frames >= first) & (frames < last)

    for turn in range(4):
        eyes = {k: head(k, track)[0] for k, track in tracks.items()}
        for k, now in state.items():
            sight, up = (v.copy() for v in now["ray"])
            yaw, pitch, body = now["yaw"].copy(), now["pitch"].copy(), now["body"].copy()
            turns = []
            for i, (at, cue, manner_of) in enumerate(now["steps"]):
                manner = specs[manner_of]["look"]
                span = at - manner["eyes"], now["steps"][i + 1][0] + 60 if i + 1 < len(now["steps"]) else len(frames)
                to = specs[cue]["look"]["to"] if cue else None
                if to is None:
                    side, rise = now["ray"]
                    goals = now["body"], now["yaw"], now["pitch"]
                else:
                    if isinstance(to, list) and len(to) == 2:
                        side, rise = (np.full(len(frames), float(v)) for v in to)
                    else:
                        side, rise = bearing(targets(to, eyes, span, turn == 3) - eyes[k])
                        side = np.degrees(np.unwrap(np.radians(near(side - now["hips"]))))
                    held = specs[cue]["look"]
                    miss, cheat = held["miss"], held["cheat"]
                    short = np.maximum(0, 1 - cheat / np.maximum(np.hypot(side, rise), 1e-6))
                    side, rise = short * side + miss[0], short * rise + miss[1]
                    flat = np.cos(np.radians(rise))
                    away = side - now["body"]
                    lean = np.maximum(held["body"] * abs(away), abs(away) - NECK - COMFORT[0])
                    trunk = now["body"] + flat * np.sign(away) * np.minimum(lean, held["twist"])
                    face = flat * np.clip(head_part(side - trunk, held, COMFORT[0]), -NECK, NECK)
                    nod = np.clip(head_part(rise, held, COMFORT[1], LEVEL), -NOD, NOD)
                    goals = trunk, trunk + face, now["pitch"] - nod
                begin = at - manner["eyes"] if cue == manner_of else at
                start = begin + manner["lag"]
                quick = ramp(frames, begin, begin + manner["eyes"])
                follow = ramp(frames, start, start + manner["head"])
                last = ramp(frames, start + 2, start + 2 + 1.4 * manner["head"]) if manner["head"] else follow
                now_at = min(max(begin, 0), len(frames) - 1)
                turns.append((at, float(np.hypot(side[now_at] - sight[now_at], rise[now_at] - up[now_at]))))
                swing = min(1.0, abs(goals[1][now_at] - yaw[now_at]) / 40)
                sight, up = sight + quick * (side - sight), up + quick * (rise - up)
                body = body + last * (goals[0] - body)
                yaw = yaw + follow * (goals[1] - yaw)
                pitch = pitch + follow * (goals[2] - pitch) + manner["dip"] * swing * np.sin(np.pi * follow)
            live, track, rows, base = now["live"], tracks[k], unseen[k], plain[k]
            for name, value in (("by", body), ("yaw", yaw)):
                i = slots[name]
                track[live, i] = (now["hips"] + value + rows[:, i] - base[:, i])[live]
            i = slots["pitch"]
            track[live, i] = (pitch + rows[:, i] - base[:, i])[live]
            now.update(sight=sight, up=up, turns=turns)

    for k, now in state.items():
        track, rows, base = tracks[k], unseen[k], plain[k]
        _, spin = head(k, track)
        aim = np.einsum("nji,nj->ni", spin, direction(now["sight"] + now["hips"], now["up"]))
        for name, value, limit in zip(("gazeX", "gazeY"), bearing(aim), REACH, strict=True):
            i = slots[name]
            track[now["live"], i] = (np.clip(value, -limit, limit) + rows[:, i] - base[:, i])[now["live"]]
    return {k: now["turns"] for k, now in state.items()}


def tilt(track, slots, amount):
    """Lean the head toward a shoulder at any heading by rewriting its three columns."""
    from ensemble.perform import angles, turned

    i = [slots[c] for c in ("pitch", "yaw", "roll")]
    on = abs(amount) > 1e-6
    if on.any():
        now = track[on][:, i]
        none = np.zeros(on.sum())
        track[np.ix_(on, i)] = angles(turned(*now.T) @ turned(none, none, amount[on]), now)


def sights(play, limit=8.0, spots=4):
    """Eyeline checks that the looks themselves promise, in the shape of craft.SIGHTS."""
    cues = {k: b for k, b in getattr(play, "beats", {}).items() if "look" in b}
    for actor in {b["actor"] for b in cues.values()}:
        mine = [k for k in cues if cues[k]["actor"] == actor]
        steps = chain(mine, cues)
        for i, (at, cue, manner_of) in enumerate(steps):
            to = cues[cue]["look"]["to"] if cue else None
            if to is None or len(to) == 2 and isinstance(to, list) or any(cues[cue]["look"]["miss"]):
                continue
            manner, cheat = cues[manner_of]["look"], cues[cue]["look"]["cheat"]
            settled = at + max(0, manner["lag"] + manner["head"] - manner["eyes"])
            last = steps[i + 1][0] - cues[steps[i + 1][2]]["look"]["eyes"] if i + 1 < len(steps) else play.N
            for shot in play.shots:
                a, b = max(settled, shot["start"]), min(last, shot["end"])
                if actor in shot["visible"] and b > a:
                    frames = sorted({int(f) for f in np.linspace(a, b - 1, min(spots, b - a))})
                    yield actor, to, frames, limit + cheat
