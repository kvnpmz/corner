"""Reusable rig-space gestures. Degrees for head, eyes and spine. Unit face channels."""
from math import isfinite

import motion


ACTIONS = {
    "glance": ({"gazeX": 12, "gazeY": 0}, 3, 5, None),
    "blink": ({"blink": 1}, 8, 9, 2.1),
    "turn": ({"yaw": 18}, 10, 13, None),
    "nod": ({"pitch": 6}, 5, 8, None),
    "expression": ({"brow": .4, "smile": .15}, 6, 10, None),
    "lean": ({"bx": 4}, 11, 14, None),
    "bend": ({"bx": 38, "y": -.1}, 20, 20, None),
    "settle": ({"bx": -3}, 16, 0, None),
    "almost": ({"silent": 1.02}, 9, 14, 6.1),
}
CONTROLS = {
    "glance": {"gazeX", "gazeY"},
    "turn": {"yaw", "pitch", "roll"},
    "expression": {"brow", "smile"},
    "lean": {"bx", "by", "bz"},
    "bend": {"bx", "by", "bz", "x", "y", "z"},
    "settle": {"bx", "by", "bz", "yaw", "pitch", "roll", "smile", "brow", "gazeX", "gazeY"},
}
SPEECH = ("jaw", "fric", "round", "wide")


def require(ok, where, fix):
    if not ok:
        raise ValueError(f"{where}: {fix}")


def number(v):
    return type(v) in (float, int) and isfinite(v)


def fields(item, allowed, where):
    require(isinstance(item, dict), where, "use an object")
    extra = item.keys() - set(allowed.split())
    require(not extra, where, f"remove unknown fields {sorted(extra)}")


def channels(values, available, where):
    require(isinstance(values, dict) and values, where, "supply named controls")
    for k, v in values.items():
        require(k in available and number(v), where, f"check control {k} and supply a finite number")


def timing(cue, profile, columns):
    """Normalize a gesture before resolving anchor dependencies."""
    key = cue["id"]
    kind = cue.get("do")
    common = "id do actor at blend strength"
    require(isinstance(kind, str) and (kind in ACTIONS or kind == "phrase"), key,
            "choose a known action with corner direct actions")
    gain = cue.get("strength", profile.get("strength", 1))
    require(number(gain), key, "use numeric strength")
    require(cue.get("blend", "reject") in ("reject", "add"), key, 'use blend "add" for intentional overlap')
    if kind == "phrase":
        fields(cue, common + " channels keys", key)
        names = cue.get("channels")
        require(isinstance(names, str) and names.split(), key, "list space-separated channels")
        names = names.split()
        require(len(names) == len(set(names)) and set(names) <= set(columns).difference(SPEECH), key,
                "choose distinct non-speech columns")
        rows = cue.get("keys")
        require(isinstance(rows, list) and len(rows) >= 2, key, "supply two or more [offset, ...] keys")
        last = None
        for row in rows:
            require(isinstance(row, list) and len(row) == len(names) + 1 and type(row[0]) is int
                    and (last is None or row[0] > last) and all(map(number, row[1:])), key,
                    "use increasing integer offsets and one value per channel")
            last = row[0]
        require(rows[0][0] <= 0 < last, key, "include the anchor in the key range")
        return dict(begin=rows[0][0], finish=last, controls=names, gain=gain, keys=rows)
    defaults, rise, fall, width = ACTIONS[kind]
    allowed = common + " rise hold fall until"
    if width:
        allowed += " width"
    if kind == "turn":
        allowed += " eyes lead"
    if kind in CONTROLS:
        allowed += " values"
    fields(cue, allowed, key)
    values = dict(cue.get("values", defaults)) if isinstance(cue.get("values", defaults), dict) else {}
    channels(values, CONTROLS.get(kind, defaults), key)
    lead = 0
    if "eyes" in cue or "lead" in cue:
        eyes = cue.get("eyes")
        require(isinstance(eyes, list) and len(eyes) == 2 and all(map(number, eyes)), key,
                "give eyes [horizontal, vertical] in degrees")
        values.update(gazeX=eyes[0], gazeY=eyes[1])
        lead = cue.get("lead", 3)
    tempo = profile.get("tempo", 1)
    rise = cue.get("rise", max(1, round(rise / tempo)))
    fall = cue.get("fall", max(1, round(fall / tempo)) if fall else rise if "until" in cue else 0)
    hold = cue.get("hold", "end" if kind == "settle" and not fall else 0)
    require(not {"hold", "until"} <= cue.keys(), key, "use hold or until, not both")
    require(all(type(x) is int and 0 <= x <= 1800 for x in (rise, fall, lead))
            and (hold == "end" or type(hold) is int and 0 <= hold <= 1800), key,
            'use nonnegative frame counts for rise, fall, lead and hold (or hold "end")')
    if hold == "end":
        require("fall" not in cue or fall == 0, key, "remove fall for a held pose")
    if width:
        width = cue.get("width", width / tempo)
        require(number(width) and width > 0, key, "set a positive width")
    require(set(values) <= set(columns) | {"silent"}, key, "check rig columns for this action")
    return dict(begin=-rise-lead, finish=None if hold == "end" else hold+fall+1,
                controls=values, gain=gain, lead=lead, rise=rise, fall=fall, hold=hold, width=width)


def samples(spec, start, peak, end):
    """Yield sparse (frame, control, delta) values. End is always exclusive."""
    for f in range(start, end):
        t = f - peak
        if "keys" in spec:
            for name, v in zip(spec["controls"], motion.keys(t, spec["keys"]), strict=True):
                yield f, name, v * spec["gain"]
            continue
        for name, v in spec["controls"].items():
            lead = spec["lead"] if name in ("gazeX", "gazeY") else 0
            if t < -spec["rise"]-lead:
                continue
            if t < -lead:
                x, length = -lead-t, spec["rise"]
            elif spec["hold"] == "end" or t <= spec["hold"]:
                x, length = 0, 1
            else:
                x, length = t-spec["hold"], spec["fall"]
            weight = motion.pulse(x, 0, spec["width"]) if spec["width"] else 1-motion.ease(x, 0, length)
            yield f, name, v * spec["gain"] * weight
