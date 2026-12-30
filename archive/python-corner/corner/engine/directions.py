"""Scene v1. Resolve the edit and gesture graph once, then sample the live rig."""
import json
import re
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import acting
import business
import footwork
import gestures
import motion
from film_length import FPS, EditBoundsError, check_length
from gestures import SPEECH, channels, fields, number, require, samples, timing
import subtitles
import words


ID = r"[A-Za-z_][A-Za-z_0-9-]*"
REF = re.compile(rf"(line|shot|cue|word|moment)\.({ID}?)(?:\.([^\W_]+(?:\.\d+)?))?([+-]\d+)?")
VERBS = {"look": acting.look, "feel": acting.feel, "hand": business.hand, "move": business.move,
         "walk": footwork.walk, "place": footwork.place}
COLUMNS = acting.COLUMNS
CAMERA = "from to curve at until over with follow share steady"


CHOICES = {
    "look": (acting.LOOK, {"manner": acting.MANNERS}),
    "feel": (acting.FEEL, {"mood": acting.MOODS}),
    "hand": (business.HAND + " " + business.ADJUST, {"grip": business.GRIPS, "pose": business.POSES, "rest": business.RESTS}),
    "move": (business.MOVE, {"curve": business.CURVES}),
    "walk": (footwork.WALK, {"gait": footwork.GAITS}),
    "place": (footwork.PLACE, {}),
}


def catalog():
    """Everything a cue can do: its settings, and the names each one chooses from."""
    out = {k: dict(settings=words.split(), **{name: list(table) for name, table in tables.items()})
           for k, (words, tables) in CHOICES.items()}
    out["look"]["target"] = ["an actor", "a prop or prop.spot", "a mark", "[x,y,z]", "[left,up] in degrees", *business.BODY]
    out["idle"] = dict(settings=list(acting.IDLES["calm"]), style=list(acting.IDLES))
    out["gestures"] = {k: dict(controls=v, rise=a, fall=b) for k, (v, a, b, _) in gestures.ACTIONS.items()}
    return out


def read(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, path, f"remove duplicate field {key}")
            obj[key] = value
        return obj
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def readback(value):
    """A value as it returns from a compiled file, so that a fresh plan equals the saved one."""
    return json.loads(json.dumps(value))


def identifier(key):
    return isinstance(key, str) and re.fullmatch(ID, key)


def index(items, label):
    require(isinstance(items, list), label, "use an array")
    result = {}
    for i, item in enumerate(items):
        key = item.get("id") if isinstance(item, dict) else None
        require(identifier(key) and key not in result, f"{label}[{i}]", f"give {key!r} a unique stable ID")
        result[key] = item
    return result


def action_rows(items):
    """Compact [id, actor, action, at, optional settings] expands before validation."""
    require(isinstance(items, list), "actions", "use an array")
    rows = []
    for i, row in enumerate(items):
        if isinstance(row, list):
            require(len(row) in (4, 5), f"cue[{i}]", "use [id, actor, action, at, optional settings]")
            settings = row[4] if len(row) == 5 else {}
            names = ("id", "actor", "do", "at")
            require(isinstance(settings, dict) and settings.keys().isdisjoint(names), row[0],
                    "use a settings object without duplicate fields")
            row = dict(zip(names, row[:4], strict=True)) | settings
        rows.append(row)
    return rows


def declared_hold(key, shot):
    """A picture kept still on purpose, with the reason. It covers the shot or a named part of it."""
    hold = shot["hold"]
    if isinstance(hold, str):
        hold = {"why": hold}
    fields(hold, "why from to", f"{key} hold")
    require(isinstance(hold.get("why"), str) and hold["why"].strip(), f"{key} hold", "say why the picture stays still")
    return hold["why"].strip(), hold.get("from", f"shot.{key}.start"), hold.get("to", f"shot.{key}.end")


def resolve(scene, events, columns=COLUMNS):
    """Resolve the complete edit before sampling cameras, gestures or sound."""
    plan = resolve_scene(scene, events, columns)
    check_length(plan[0]["frames"])
    return plan


def recorded(event):
    """The trimmed take behind a line, read only when a word has no measured time."""
    import sound
    return sound.wav(event["path"])


def spoken(event, word):
    """The frame on which a word of a line starts."""
    require(word, f"word.{event['id']}", "add the word, as in word.offer.gift")
    return words.frame(event, word, lambda _: recorded(event))


def at(ref, board, beats, events):
    """The frame a reference names once the edit is resolved."""
    if type(ref) is int:
        return ref
    if ref == "end":
        return board["frames"]
    match = REF.fullmatch(ref) if isinstance(ref, str) else None
    require(match, ref, "use a frame, line.id.end-3, shot.id.start+2, cue.id.peak, word.id.word or moment.name")
    kind, key, edge, offset = match.groups()
    lines = {e["id"]: e for e in events}
    if kind == "word":
        require(key in lines, ref, f"name one of the lines {', '.join(lines)}")
        value = spoken(lines[key], edge)
    else:
        table = dict(line=lines, cue=beats, shot={s["id"]: s for s in board["shots"]},
                     moment={k: {None: f} for k, f in board.get("moments", {}).items()})[kind]
        require(key in table, ref, f"name one of {', '.join(table) or 'nothing yet'}")
        require(edge in table[key] and type(table[key][edge]) is int, ref, "use start, end or peak")
        value = table[key][edge]
    return value + int(offset or 0)


_showing = []
_named = [None, {}]


def when(ref):
    """The frame a reference names, for the cameras, props and sounds an episode codes itself: when("line.offer.end-4")."""
    if _showing:
        plan = _showing[-1]
    else:
        import play
        require(hasattr(play, "B"), ref, "ask inside a function, the edit is not resolved while the file loads")
        plan = play.B, play.beats, play.events
    if _named[0] is not plan[0]:
        _named[:] = plan[0], {}
    if ref not in _named[1]:
        _named[1][ref] = at(ref, *plan)
    return _named[1][ref]


def showing(plan, call, *args):
    """Call one of an episode's own functions while when() reads the edit that is being compiled."""
    _showing.append(plan)
    try:
        return call(*args)
    finally:
        _showing.pop()


def resolve_scene(scene, events, columns=COLUMNS):
    """Resolve the timing graph, also used for short, synthetic scene trials."""
    fields(scene, "version title end actors cameras shots actions subtitles moments marks props surfaces "
                  "manners moods idles grips poses gaits", "scene")
    require(type(scene.get("version")) is int and scene["version"] == 1, "scene", "use version 1")
    actors, cameras = scene.get("actors"), scene.get("cameras")
    require(isinstance(actors, dict) and actors and all(map(identifier, actors)), "actors", "name the cast")
    require(isinstance(cameras, dict) and all(map(identifier, cameras)), "cameras", "name the setups")
    require(len(set(columns)) == len(columns) and set(SPEECH) <= set(columns) and "silent" not in columns,
            "rig", "supply distinct columns including jaw, fric, round and wide")
    for k, profile in actors.items():
        fields(profile, "rest strength tempo idle sit stand seat hands", k)
        if "rest" in profile:
            channels(profile["rest"], set(columns).difference(SPEECH), k)
        for field in ("strength", "tempo"):
            v = profile.get(field, 1)
            require(number(v) and .05 <= v <= 10, k, f"set {field} between .05 and 10")
    own = acting.tables(scene) | business.tables(scene) | footwork.tables(scene)
    for k, profile in actors.items():
        if "idle" in profile:
            acting.idle(profile["idle"], k, own)
    moments, spots = scene.get("moments", {}), scene.get("marks", {})
    require(isinstance(moments, dict) and all(map(identifier, moments)), "moments", "name each time in the film")
    require(isinstance(spots, dict) and all(map(identifier, spots)) and spots.keys().isdisjoint(actors), "marks",
            "give each place a name no actor has")
    for k, value in spots.items():
        business.point(value, k)
    stage = business.staged(scene, actors, spots, set(actors) | set(spots), own)
    things = stage["props"].keys() if stage else set()
    crew = SimpleNamespace(own=own, marks=spots, known=set(actors) | set(spots) | set(things),
                           spots={k: v.get("spots", {}) for k, v in stage["props"].items()} if stage else {},
                           solids={k: "solid" in v for k, v in stage["props"].items()} if stage else {},
                           here={k: dict(v) for k, v in stage["starts"].items()} if stage else {})
    for k, camera in cameras.items():
        if isinstance(camera, dict):
            attached(camera, crew.known, f"camera {k}")
    lines = index(events, "line")
    shots = index(scene.get("shots"), "shot")
    cues = index(action_rows(scene.get("actions", [])), "cue")
    duplicate = shots.keys() & cues.keys()
    require(not duplicate, sorted(duplicate), "give shots and actions distinct IDs")
    require(shots, "shots", "add a shot starting at frame 0")
    graph = {"end": (scene.get("end"), 0)}
    graph.update({f"moment.{k}": (value, 0) for k, value in moments.items()})
    for k, event in lines.items():
        for edge in ("start", "end"):
            graph[f"line.{k}.{edge}"] = (event.get(edge), 0)
        require(type(event.get("start")) is int and type(event.get("end")) is int
                and 0 <= event["start"] < event["end"], k, "reconform the locked take")
    following = [f"shot.{key}.start" for key in list(shots)[1:]] + ["end"]
    for (k, shot), after in zip(shots.items(), following, strict=True):
        fields(shot, "id at camera visible action set hold subtitles", k)
        visible = shot.get("visible")
        require(isinstance(visible, list) and all(identifier(a) and a in actors for a in visible)
                and len(set(visible)) == len(visible), k, "list visible actor IDs once each")
        require(identifier(shot.get("camera")) and shot["camera"] in cameras, k, "choose a named camera")
        graph[f"shot.{k}.start"] = (shot.get("at"), 0)
        graph[f"shot.{k}.end"] = (after, 0)
        if "hold" in shot:
            _, begin, finish = declared_hold(k, shot)
            graph[f"shot.{k}.hold.start"], graph[f"shot.{k}.hold.end"] = (begin, 0), (finish, 0)
    specs = {}
    clip_starts, clip_ends = set(), set()
    for k, cue in cues.items():
        actor = cue.get("actor")
        subjects = things if cue.get("do") == "move" else actors
        require(identifier(actor) and actor in subjects, k,
                "choose a known actor" if subjects is actors else "move one of the scene's props")
        if cue.get("do") in VERBS:
            spec = specs[k] = VERBS[cue["do"]](cue, actors.get(actor, {}), crew)
            if "change" in spec.get("ground", {}) and "hands" not in actors[actor]:
                stage["rests"][actor] = dict(L="auto", R="auto")
            clip_starts.add(f"cue.{k}.start")
            clip_ends.add(f"cue.{k}.end")
        else:
            spec = specs[k] = timing(cue, actors[actor], columns)
        spec["blend"] = cue.get("blend")
        peak = f"cue.{k}.peak"
        graph[peak] = (cue.get("at"), 0)
        graph[f"cue.{k}.start"] = (peak, spec["begin"])
        graph[f"cue.{k}.end"] = ("end", 0) if spec["finish"] is None else (peak, spec["finish"])
        if "until" in cue:
            graph[f"cue.{k}.until"] = (cue["until"], 0)
            if "hold" in spec:
                graph[f"cue.{k}.end"] = (f"cue.{k}.until", spec["fall"] + 1)

    marks = {}
    def frame(name, path=()):
        """Clip public edges before offsets, leaving motion timing in specs.

        A tail used to set the film length must itself fit that length, checked with the other beats.
        """
        if name in marks:
            return marks[name]
        require(name not in path, name, "circular timing via " + " > ".join(path[-3:]) + ", anchor one to a frame")
        ref, delta = graph[name]
        if type(ref) is int:
            value = ref
        elif ref == "end":
            value = frame("end", path+(name,))
        else:
            match = REF.fullmatch(ref) if isinstance(ref, str) else None
            require(match, name, "use a frame or line.id.end-3, shot.id.start+2, cue.id.peak, word.id.word or moment.name")
            kind, key, edge, offset = match.groups()
            target = f"{kind}.{key}" + (f".{edge}" if edge else "")
            if kind == "word" and key in lines:
                value = spoken(lines[key], edge)
            else:
                require(target in graph, name, f"fix missing target {target}")
                value = frame(target, path+(name,))
            value += int(offset or 0)
        value += delta
        if name in clip_starts:
            value = max(0, value)
        elif name in clip_ends and "end" in marks:
            value = min(value, marks["end"])
        marks[name] = value
        return value

    n = frame("end")
    for name in graph:
        frame(name)
    for k, e in lines.items():
        if e["end"] > n:
            raise EditBoundsError(f"{k}: include the speaker and cover the whole take")
        require(identifier(e.get("speaker")) and e["speaker"] in actors, k,
                "include the speaker and cover the whole take")
    board = dict(title=scene.get("title", ""), fps=FPS, rate=48000, frames=n, shots=[])
    if moments:
        board["moments"] = {k: marks[f"moment.{k}"] for k in moments}
    if stage:
        board["stage"] = readback(stage)
    for k, shot in shots.items():
        a, b = marks[f"shot.{k}.start"], marks[f"shot.{k}.end"]
        if not (0 <= a < b <= n and (board["shots"] or a == 0)):
            raise EditBoundsError(f"{k}: order cuts from frame zero with positive durations")
        present = [e for e in events if a < e["end"] and e["start"] < b]
        who = sorted({e["speaker"] for e in present})
        board["shots"].append(dict(id=k, start=a, end=b, duration=b-a, camera=shot["camera"],
            visible=shot["visible"], action=shot.get("action", ""), set=shot.get("set", ""),
            lines=[e["id"] for e in present], speakers=who, offscreen=sorted(set(who)-set(shot["visible"]))))
        if "hold" in shot:
            first, last = marks[f"shot.{k}.hold.start"], marks[f"shot.{k}.hold.end"]
            if not a <= first < last <= b:
                raise EditBoundsError(f"{k} hold: keep [{first},{last}) inside its shot [{a},{b})")
            board["shots"][-1]["hold"] = dict(start=first, end=last, why=declared_hold(k, shot)[0])
        if "subtitles" in shot:
            board["shots"][-1]["subtitles"] = subtitles.place(shot["subtitles"], f"{k} subtitles")
    beats = {}
    for k, cue in cues.items():
        a, t, b = (marks[f"cue.{k}.{x}"] for x in ("start", "peak", "end"))
        if not 0 <= a <= t < b <= n:
            raise EditBoundsError(f"{k}: fit [{a},{b}) inside [0,{n}) by adjusting timing")
        beats[k] = dict(actor=cue["actor"], action=cue["do"], start=a, peak=t, end=b,
                        controls=list(specs[k]["controls"]))
        if "until" in cue:
            until = beats[k]["until"] = marks[f"cue.{k}.until"]
            require(t <= until <= n, k, f"until is frame {until}, put it after {t}")
            if "hold" in specs[k]:
                specs[k]["hold"] = until - t
        beats[k].update(readback({name: specs[k][name] for name in ("look", "hand", "move", "ground") if name in specs[k]}))
    for shot in board["shots"]:
        move = cameras[shot["camera"]]
        if isinstance(move, dict) and move.keys() & {"at", "until", "over"}:
            key = f"{shot['id']} camera {shot['camera']}"
            require("to" in move, key, "give the move a destination with to")
            first = at(move.get("at", shot["start"]), board, beats, events)
            last = at(move.get("until", shot["end"] - 1), board, beats, events)
            if "over" in move:
                over = move["over"]
                require(type(over) is int and over > 0, key, "give over in positive whole frames")
                require("at" not in move or "until" not in move, key, "choose at and until, or one of them with over")
                if "until" in move:
                    first = last - over
                else:
                    last = first + over
            if not shot["start"] <= first < last < shot["end"]:
                raise EditBoundsError(f"{key}: keep both pictures of the move {first}..{last} "
                                      f"inside {shot['start']}..{shot['end'] - 1}")
            shot["move"] = dict(first=first, last=last)
    return board, beats, specs


def attached(move, known, where):
    """Check a camera that goes "with" a thing or a person, fixed to it, or has to "follow" one through the set."""
    way = [k for k in ("with", "follow") if k in move]
    require(len(way) < 2, where, "choose with, which fixes the camera to the thing, or follow")
    for k in way:
        require(isinstance(move[k], str), where, f"{k} takes the name of a prop, a mark, a person or a part of one, such as M.brow")
        acting.place(move[k], known, where)
    require("follow" in move or not {"share", "steady"} & move.keys(), where, "share and steady belong to follow")
    share, width = move.get("share", 1), move.get("steady", 0)
    require(number(share) and 0 <= share <= 1, where, "share runs from 0, standing still, to 1, keeping its distance")
    require(type(width) is int and 0 <= width <= 90, where, "give steady in whole frames, up to 90")


def carried(rows, move, first, people):
    """A shot's camera rows once it is attached. The place of a person is their chest."""
    name = move.get("with") or move["follow"]
    name += ".chest" if name in people else ""
    film = business.crew()
    at, turn = map(np.array, zip(*(film.spot(name, f)[:2] for f in range(first, first + len(rows)))))
    if "with" in move:
        points = np.einsum("fij,fpj->fpi", turn, rows[:, :6].reshape(-1, 2, 3)) + at[:, None]
        return np.column_stack([points.reshape(-1, 6), rows[:, 6]])
    gone = motion.steady(at, move.get("steady", 8)) - at[0]
    return rows + np.column_stack([move.get("share", 1) * gone, gone, np.zeros(len(rows))])


def camera_frames(scene, board, custom=None):
    """Position, target and vertical FOV. Move endpoints are sampled on first and last pictures."""
    frames = []
    for shot in board["shots"]:
        key = shot["camera"]
        move = scene["cameras"][key]
        label = f"{shot['id']} camera {key}"
        inside = range(shot["start"], shot["end"])
        if move == "python":
            require(callable(custom), label, "define blocking.camera(frame, shot)")
            rows = [np.array([*eye, *aim, fov], float) for eye, aim, fov in (custom(f, shot) for f in inside)]
        else:
            if isinstance(move, list):
                move = {"from": move}
            fields(move, CAMERA, label)
            span = shot.get("move", {})
            first, last = span.get("first", shot["start"]), span.get("last", shot["end"] - 1)
            start, end = move.get("from"), move.get("to", move.get("from"))
            for point in (start, end):
                require(isinstance(point, list) and len(point) == 7 and all(map(number, point)), label,
                        "supply [x,y,z, aimX,aimY,aimZ, fov]")
            require(move.get("curve", "ease") in ("ease", "linear"), label, "choose linear or ease")
            past = [min(1., max(0., (f-first) / max(1, last-first))) for f in inside]
            rows = [motion.mix(start, end, t if move.get("curve") == "linear" else motion.ease(t, 0, 1)) for t in past]
            if {"with", "follow"} & move.keys():
                rows = carried(np.array(rows), move, shot["start"], scene["actors"])
        for f, row in zip(inside, rows, strict=True):
            require(row.shape == (7,) and np.isfinite(row).all() and 0 < row[6] < 180
                    and np.linalg.norm(row[:3]-row[3:6]) > 1e-6
                    and (row[0] != row[3] or row[2] != row[5]), label, f"fix position, aim or lens at {f}")
            frames.append([shot["id"], *row.tolist()])
    return frames


def acting_crew(stage, beats, tracks, slots, prop):
    """The crew while the performance is still being worked out, so a look can follow a prop or a hand."""
    def figure(k, f):
        from ensemble import perform
        return business.ready(perform.pose(tracks[k][f][[slots[c] for c in COLUMNS]], f), k, f, {})
    return business.Crew(stage, beats, figure, prop)


def animate(scene, events, resolved, art, columns=COLUMNS, base=None, *, arrays=False, prop=None, aim=True):
    board, beats, specs = resolved
    plan = board, beats, events
    n = board["frames"]
    slots = {c: i for i, c in enumerate(columns)}
    speech = [slots[c] for c in SPEECH]
    actors, silent, owners = {}, {}, {}
    stage = board.get("stage")
    ground = footwork.Ground(stage["starts"], beats, n) if stage else None
    for k, profile in scene["actors"].items():
        track = actors[k] = np.zeros((n, len(columns)))
        silent[k] = np.zeros(n)
        if stage and k in stage["starts"]:
            for name, v in business.placed(stage, ground, k).items():
                if name in slots:
                    track[:, slots[name]] = v
        if base:
            for f in range(n):
                row = showing(plan, base, k, f, events, art[k][f].copy())
                if row is None:
                    continue
                if isinstance(row, dict):
                    require(row.keys() <= slots.keys(), k, f"add to known columns at frame {f}")
                    for name, v in row.items():
                        track[f, slots[name]] += v
                    continue
                require(np.shape(row) == (len(columns),), k, f"return one value per rig column at frame {f}")
                track[f] = row
        for name, v in profile.get("rest", {}).items():
            track[:, slots[name]] += v
        track[:, speech] = art[k]
    crew = acting_crew(stage or dict(props={}, marks={}, surfaces={}, starts={}, rests={}), beats, actors, slots,
                       prop and partial(showing, plan, prop))
    life = acting.Life(scene, events, board, beats, specs, actors, slots, art, crew)
    for key, beat in beats.items():
        if beat["action"] in VERBS:
            continue
        k = beat["actor"]
        for f, c, value in samples(specs[key], beat["start"], beat["peak"], beat["end"]):
            if value == 0:
                continue
            prev = owners.get((k, c, f))
            require(not prev or specs[key]["blend"] == "add", key,
                    f'{k}.{c} overlaps {prev} at {f}, move it or specify blend "add"')
            owners[k, c, f] = key
            if c == "silent":
                require(not any(e["speaker"] == k and e["start"] <= f < e["end"] for e in events), key,
                        f"move silent mouth outside {k}'s speech at {f}")
                silent[k][f] += value
            else:
                actors[k][f, slots[c]] += value
    if aim:
        business.stretch(crew, actors, slots)
        life.finish()
    for k, track in actors.items():
        require(np.isfinite(track).all() and np.isfinite(silent[k]).all(), k, "fix nonfinite motion")
        if "blink" in slots:
            np.clip(track[:, slots["blink"]], 0, 1, out=track[:, slots["blink"]])
    if arrays:
        return dict(columns=list(columns), actors=actors, silent=silent)
    return dict(columns=list(columns), actors={k: v.tolist() for k, v in actors.items()},
                silent={k: v.tolist() for k, v in silent.items()})
