"""Scene v1. Resolve the edit and gesture graph once, then sample the live rig."""
import json
import re
from pathlib import Path

import numpy as np
import motion
from film_length import FPS, EditBoundsError, check_length
from gestures import SPEECH, channels, fields, number, require, samples, timing
import subtitles


ID = r"[A-Za-z_][A-Za-z_0-9-]*"
REF = re.compile(rf"(line|shot|cue)\.({ID}?)\.(start|end|peak)([+-]\d+)?")
COLUMNS = ("x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips "
           "lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load").split()


def read(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, path, f"remove duplicate field {key}")
            obj[key] = value
        return obj
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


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


def resolve_scene(scene, events, columns=COLUMNS):
    """Resolve the timing graph, also used for short, synthetic scene trials."""
    fields(scene, "version title end actors cameras shots actions subtitles", "scene")
    require(type(scene.get("version")) is int and scene["version"] == 1, "scene", "use version 1")
    actors, cameras = scene.get("actors"), scene.get("cameras")
    require(isinstance(actors, dict) and actors and all(map(identifier, actors)), "actors", "name the cast")
    require(isinstance(cameras, dict) and all(map(identifier, cameras)), "cameras", "name the setups")
    require(len(set(columns)) == len(columns) and set(SPEECH) <= set(columns) and "silent" not in columns,
            "rig", "supply distinct columns including jaw, fric, round and wide")
    for k, profile in actors.items():
        fields(profile, "rest strength tempo", k)
        if "rest" in profile:
            channels(profile["rest"], set(columns).difference(SPEECH), k)
        for field in ("strength", "tempo"):
            v = profile.get(field, 1)
            require(number(v) and .05 <= v <= 10, k, f"set {field} between .05 and 10")
    lines = index(events, "line")
    shots = index(scene.get("shots"), "shot")
    cues = index(action_rows(scene.get("actions", [])), "cue")
    duplicate = shots.keys() & cues.keys()
    require(not duplicate, sorted(duplicate), "give shots and actions distinct IDs")
    require(shots, "shots", "add a shot starting at frame 0")
    graph = {"end": (scene.get("end"), 0)}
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
    for k, cue in cues.items():
        actor = cue.get("actor")
        require(identifier(actor) and actor in actors, k, "choose a known actor")
        spec = specs[k] = timing(cue, actors[actor], columns)
        spec["blend"] = cue.get("blend")
        peak = f"cue.{k}.peak"
        graph[peak] = (cue.get("at"), 0)
        graph[f"cue.{k}.start"] = (peak, spec["begin"])
        graph[f"cue.{k}.end"] = ("end", 0) if spec["finish"] is None else (peak, spec["finish"])

    marks = {}
    def frame(name, path=()):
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
            require(match, name, "use a frame or line.id.end-3, shot.id.start+2 or cue.id.peak")
            kind, key, edge, offset = match.groups()
            target = f"{kind}.{key}.{edge}"
            require(target in graph, name, f"fix missing target {target}")
            value = frame(target, path+(name,)) + int(offset or 0)
        marks[name] = value + delta
        return marks[name]

    for name in graph:
        frame(name)
    n = marks["end"]
    for k, e in lines.items():
        if e["end"] > n:
            raise EditBoundsError(f"{k}: include the speaker and cover the whole take")
        require(identifier(e.get("speaker")) and e["speaker"] in actors, k,
                "include the speaker and cover the whole take")
    board = dict(title=scene.get("title", ""), fps=FPS, rate=48000, frames=n, shots=[])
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
    return board, beats, specs


def camera_frames(scene, board, custom=None):
    """Position, target and vertical FOV. Move endpoints are sampled on first and last pictures."""
    frames = []
    for shot in board["shots"]:
        key = shot["camera"]
        move = scene["cameras"][key]
        label = f"{shot['id']} camera {key}"
        if move == "python":
            require(callable(custom), label, "define blocking.camera(frame, shot)")
        else:
            if isinstance(move, list):
                move = {"from": move}
            fields(move, "from to curve", label)
            start, end = move.get("from"), move.get("to", move.get("from"))
            for point in (start, end):
                require(isinstance(point, list) and len(point) == 7 and all(map(number, point)), label,
                        "supply [x,y,z, aimX,aimY,aimZ, fov]")
            require(move.get("curve", "ease") in ("ease", "linear"), label, "choose linear or ease")
        for f in range(shot["start"], shot["end"]):
            if move == "python":
                eye, aim, fov = custom(f, shot)
                row = np.array([*eye, *aim, fov], float)
            else:
                t = (f-shot["start"]) / max(1, shot["duration"]-1)
                row = motion.mix(start, end, t if move.get("curve") == "linear" else motion.ease(t, 0, 1))
            require(row.shape == (7,) and np.isfinite(row).all() and 0 < row[6] < 180
                    and np.linalg.norm(row[:3]-row[3:6]) > 1e-6
                    and (row[0] != row[3] or row[2] != row[5]), label, f"fix position, aim or lens at {f}")
            frames.append([shot["id"], *row.tolist()])
    return frames


def animate(scene, events, resolved, art, columns=COLUMNS, base=None, *, arrays=False):
    board, beats, specs = resolved
    n = board["frames"]
    slots = {c: i for i, c in enumerate(columns)}
    speech = [slots[c] for c in SPEECH]
    actors, silent, owners = {}, {}, {}
    for k, profile in scene["actors"].items():
        track = actors[k] = np.zeros((n, len(columns)))
        silent[k] = np.zeros(n)
        if base:
            for f in range(n):
                row = base(k, f, events, art[k][f].copy())
                require(np.shape(row) == (len(columns),), k, f"return one value per rig column at frame {f}")
                track[f] = row
        for name, v in profile.get("rest", {}).items():
            track[:, slots[name]] += v
        track[:, speech] = art[k]
    for key, beat in beats.items():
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
    for k, track in actors.items():
        require(np.isfinite(track).all() and np.isfinite(silent[k]).all(), k, "fix nonfinite motion")
        if "blink" in slots:
            np.clip(track[:, slots["blink"]], 0, 1, out=track[:, slots["blink"]])
    if arrays:
        return dict(columns=list(columns), actors=actors, silent=silent)
    return dict(columns=list(columns), actors={k: v.tolist() for k, v in actors.items()},
                silent={k: v.tolist() for k, v in silent.items()})
