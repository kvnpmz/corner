"""Production adapter for directed scenes. No writing or episode imports on import."""
from cornerctl.slot_guard import current
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import traceback

import numpy as np

import business
from directions import COLUMNS, animate, camera_frames, index, read, require, resolve, showing
from film_length import check_length
import sound
import subtitles


HERE = current()
OUTPUT = ("performance.json", "shots.json", "cameras.json", "articulation.json", "animation.json", "candidate.srt")
RECEIPT = "direction.json"
SAVED = HERE / "checks/direction-inputs"


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def publish(folder, bundle):
    """Stage everything on the same volume. Keep the original inodes until the receipt lands."""
    done = []
    with tempfile.TemporaryDirectory(dir=folder, prefix=".conform-") as tmp:
        stage = Path(tmp)
        for name, data in bundle.items():
            dest = folder / name
            require(dest.resolve() == folder.resolve() / name and not dest.is_symlink(), name, "unlink unsafe output")
            (stage / name).write_bytes(data)
            if dest.exists():
                os.link(dest, stage / ("old-" + name))
        try:
            for name in bundle:
                os.replace(stage / name, folder / name)
                done.append(name)
        except BaseException:
            for name in reversed(done):
                saved = stage / ("old-" + name)
                if saved.exists():
                    os.rename(saved, folder / name)
                else:
                    (folder / name).unlink()
            raise


def local(path):
    root = Path.cwd()
    path = Path(path)
    require(not path.is_absolute() and ".." not in path.parts and path.resolve() == root / path,
            path, "use an unlinked project-relative file")
    return path


def dependencies():
    """Include the selected audio and all files declared by episode hooks."""
    import blocking
    import readings
    paths = set()
    require((HERE / "approved.json").is_file(), "approved.json",
            f"lock the takes first with corner build {HERE.name.removeprefix('part')} approve")
    approved = read(HERE / "approved.json")
    require(isinstance(approved, dict), "approved.json", "lock the takes before prep")
    for key, take in approved.items():
        require(isinstance(take, list) and len(take) == 3 and isinstance(take[1], str),
                key, "restore the [take, path, sha256] lock")
        paths.add(local(take[1]))
    for module in (blocking, readings):
        if hasattr(module, "inputs"):
            paths.update(local(p) for p in module.inputs())
    if (HERE / "mix.py").is_file():
        paths.update(map(local, re.findall(r"audio/music/[\w.-]*\w", (HERE / "mix.py").read_text())))
    for path in paths:
        require(path.is_file() and not path.is_relative_to(SAVED) and ".git" not in path.parts,
                path, "restore the source file or fix inputs()")
    return paths


def inputs():
    """Extra dependencies for the independent video checker and workprint capture."""
    paths = dependencies() | {HERE / "approved.json", HERE / "cues.json", HERE / "candidate.srt"}
    return sorted(map(str, paths))


def fingerprint():
    paths = set(map(Path, inputs())) - {HERE / "candidate.srt"}
    for tree in (Path("library/cast"), HERE / "media", HERE / "characters"):
        paths.update(p for p in tree.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    for p in (HERE / "release.toml", HERE / "verify-inputs.toml", Path("kit/glb.py")):
        if p.is_file():
            paths.add(p)
    for tree in (Path("engine"), HERE):
        for p in tree.rglob("*"):
            if (p.is_file() and not {"work", "checks", "versions", "release", "__pycache__"}.intersection(p.parts)
                    and (tree.name == "engine" or p.suffix in (".py", ".glsl") or
                         p.name in ("SCRIPT.md", "build.sh", "run"))):
                paths.add(p)
    paths.add(HERE / "contract.toml")
    if "pink_coupe" in sys.modules or (HERE / "assets.json").exists():
        assets = read(HERE / "assets.json")
        require(assets == {"pink_coupe": "v1"}, "assets", "declare pink_coupe v1")
        paths.add(HERE / "assets.json")
        paths.update(p for p in Path("library/vehicles/pink_coupe/v1").rglob("*") if p.is_file())
    return {str(p): sound.digest(local(p)) for p in sorted(paths)}


def saved_inputs(receipt, *, capture=False):
    """Keep immutable copies of declared inputs through shipping, including ignored files."""
    folder = local(SAVED)
    if capture:
        folder.mkdir(parents=True, exist_ok=True)
    for name in receipt["saved"]:
        path = local(name)
        sha = receipt["inputs"][name]
        target = local(folder / sha)
        require(target.parent == folder and len(sha) == 64, path, "run corner build N prep")
        if capture and not target.exists():
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                copy = Path(tmp) / "input"
                shutil.copyfile(path, copy)
                require(sound.digest(copy) == sha, path, "changed during capture, run corner build N prep")
                os.link(copy, target)
        require(target.is_file() and sound.digest(target) == sha, path,
                f"missing or damaged rebuild copy {target}, restore it or run corner build N prep")


def locked():
    import readings
    with contextlib.redirect_stdout(io.StringIO()):
        events = readings.conform()
    lines = index(events, "line")
    approved = read(HERE / "approved.json")
    require(lines.keys() == approved.keys(), "approved.json", "restore the locked line IDs")
    last = 0
    previous = {}
    for key, e in lines.items():
        path = local(e["path"])
        require(approved[key] == [e["take"], e["path"], e["sha256"]] and sound.digest(path) == e["sha256"],
                key, "restore the approved recording")
        a, b = e["startSample"], e["endSample"]
        require(isinstance(e.get("text"), str) and e["text"].strip(), key, "supply caption text")
        require(all(type(x) is int for x in (a, b, e["samples"], e["start"], e["end"]))
                and last <= a < b and a // 1600 == e["start"] and (b+1599)//1600 == e["end"]
                and b-a == e["samples"] and e["start"] >= previous.get(e["speaker"], 0),
                key, "reconform sample boundaries and avoid same-speaker overlap")
        previous[e["speaker"]] = e["end"]
        last = a
    return events


def speech(events, actors, n):
    art = {k: np.zeros((n, 4)) for k in actors}
    for e in events:
        x = sound.wav(e["path"])
        require(len(x) == e["samples"], e["id"], "reconform trimmed samples")
        first = e["startSample"] % sound.spf
        art[e["speaker"]][e["start"]:e["end"]] = sound.shapes(np.pad(x, (first, 0)) if first else x)
    return art


def compose(events):
    import blocking
    return resolve(read(HERE / "cues.json"), events, getattr(blocking, "COLUMNS", COLUMNS))[0]


def tracks(events, n, *, scene=None, plan=None):
    import blocking
    if scene is None:
        scene = read(HERE / "cues.json")
    columns = getattr(blocking, "COLUMNS", COLUMNS)
    if plan is None:
        plan = resolve(scene, events, columns)
    require(n == plan[0]["frames"], "tracks", "refresh the edit")
    art = speech(events, scene["actors"], n)
    animation = animate(scene, events, plan, art, columns, getattr(blocking, "base", None),
                        prop=getattr(blocking, "prop", None))
    return {k: v.tolist() for k, v in art.items()}, animation


def performance(scene, events, resolve_edit=resolve):
    """Play a scene on a supplied dialogue clock in memory, without making a production receipt."""
    import blocking
    import registry
    import roster
    columns = getattr(blocking, "COLUMNS", COLUMNS)
    plan = resolve_edit(scene, events, columns)
    board, beats, _ = plan
    require(set(scene["actors"]) == set(registry._registered) == set(roster.order), "actors",
            "match registered roster IDs, including offscreen actors")
    from cornerctl.inputs import check_imports
    check_imports(Path.cwd(), HERE.resolve(), sys.modules.copy())
    art, anim = tracks(events, board["frames"], scene=scene, plan=plan)
    jaw = anim["columns"].index("jaw")

    def row(actor, f):
        values = np.array(anim["actors"][actor][f], float)
        values[jaw] = anim["silent"][actor][f] or values[jaw]
        return values

    with business.answering(business.assemble(board, beats, row)):
        cameras = showing((board, beats, events), camera_frames, scene, board, getattr(blocking, "camera", None))
    text = subtitles.compose(events, board["shots"], board["frames"], scene.get("subtitles", {}), sound.wav)
    return dict(performance=events, shots=board, cameras=dict(frames=cameras), animation=anim,
                articulation=art, beats=beats), subtitles.write(text)


def compile_scene():
    import registry
    import roster
    before = fingerprint()
    parts, captions = performance(read(HERE / "cues.json"), locked())
    board, beats = parts["shots"], parts.pop("beats")
    bundle = {f"{name}.json": encode(value) for name, value in parts.items()}
    bundle["candidate.srt"] = captions.encode()
    require(fingerprint() == before, "inputs", "changed during compile, retry")
    from cornerctl.inputs import recovery, tooling
    copies, manifest = recovery(Path.cwd(), before)
    receipt = dict(version=2, inputs=before, saved=copies, recovery=manifest, tooling=tooling(),
                   actors=sorted(registry._registered), operations=registry.operations,
                   outputs={k: digest(v) for k, v in bundle.items()}, beats=beats)
    bundle[RECEIPT] = encode(receipt)
    return bundle, board, beats


def load():
    """Read exactly the bytes checked. A missing, stale or partial bundle cannot play."""
    hint = "stale direction, run corner build N prep"
    require((HERE / RECEIPT).is_file(), RECEIPT, hint)
    receipt = read(HERE / RECEIPT)
    from cornerctl.inputs import tooling
    require(receipt["tooling"] == tooling(), RECEIPT, "tool inputs changed, run corner build N prep")
    current = fingerprint()
    if receipt.get("inputs") != current:
        changed = next(p for p in sorted(set(receipt["inputs"]) | current.keys())
                       if receipt["inputs"].get(p) != current.get(p))
        raise ValueError(f"{changed}: {hint}")
    data = {}
    for name in OUTPUT:
        path = local(HERE / name)
        require(path.is_file(), name, hint)
        raw = path.read_bytes()
        require(receipt["outputs"].get(name) == digest(raw), name, hint)
        if name.endswith(".json"):
            data[path.stem] = json.loads(raw)
    check_length(data["shots"]["frames"])
    data["beats"] = receipt["beats"]
    return data


def verify():
    bundle, board, beats = compile_scene()
    for name, payload in bundle.items():
        require((HERE / name).read_bytes() == payload, name, "stale, run corner build N prep")
    import play
    play.data()
    require(play.B == board and play.events == json.loads(bundle["performance.json"]), "play", "use the compiled edit")
    frames = json.loads(bundle["cameras.json"])["frames"]
    require(len(play.lenses) == len(play.cut) == len(frames), "play", "check frame count")
    for f, (eye, aim, fov) in enumerate(play.lenses):
        require(frames[f] == [play.cut[f]["id"], *eye, *aim, fov], f, "use compiled camera")
    animation = json.loads(bundle["animation.json"])
    require(animation["columns"] == play.columns, "play", "use compiled rig columns")
    for k, rows in animation["actors"].items():
        require(np.array_equal(rows, play.curves[k]) and np.array_equal(animation["silent"][k], play.silent[k]),
                k, "use compiled performance")
        posed = np.array(rows)
        mouth = np.array(animation["silent"][k])
        moving = mouth != 0
        posed[moving, play.columns.index("jaw")] = mouth[moving]
        require(np.array_equal(posed, [play.row(k, f) for f in range(len(rows))]),
                k, "pass the compiled row and silent jaw to the rig")
    print("PASS direction", board["frames"], "frames", len(beats), "actions")


def binding():
    from soundstage import FILES
    return dict(direction=sound.digest(HERE / RECEIPT), mix=sound.digest(HERE / "audio/mix.wav"),
                stems={k: sound.digest(HERE / f"audio/{k}.wav") for k in FILES if k != "mix"})


def prepared():
    data = load()
    require(locked() == data["performance"], "takes", "timing changed, run corner build N prep")
    stamp = HERE / "prepared.json"
    require(stamp.is_file() and read(stamp) == binding(), "mix", "stale, run corner build N prep")
    receipt = read(HERE / RECEIPT)
    from cornerctl.inputs import recovery
    require(recovery(Path.cwd(), receipt["inputs"]) == (receipt["saved"], receipt["recovery"]),
            RECEIPT, "stale recovery manifest, run corner build N prep")
    saved_inputs(receipt)
    return data


def preview(key):
    import play
    from movie import encode as render_movie
    source = binding()
    play.data()
    beat = play.beats.get(key)
    shot = next((s for s in play.shots if s["id"] == key), None)
    require(beat or shot, key, "choose a cue or shot ID")
    span = beat or shot
    first, end = max(0, span["start"]-3), min(play.N, span["end"]+3)
    out = HERE / "work" / "detail" / f"{key}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        movie = Path(tmp) / "preview.mp4"
        render_movie(play, movie, 360, 0, first, end, HERE / "audio/mix.wav", mode="clip",
                     burn=subtitles.load(HERE).burn, production=True)
        from cornerctl.previews import sidecars
        sheet, report = sidecars(movie, first, end, play.shots)
        load()
        require(source == binding(), key, "changed during preview, retry")
        publish(out.parent, {f"{key}.preview.png": sheet, f"{key}.preview.json": report,
                             out.name: movie.read_bytes()})
    print(f"PASS {out} [{first},{end})")
    print(f"PASS sheet {out.with_suffix('.preview.png')}")


def inspect(mode, key=None):
    bundle, board, beats = compile_scene()
    texts = subtitles.read(bundle["candidate.srt"].decode())
    if mode == "shot":
        shot = next((s for s in board["shots"] if s["id"] == key), None)
        require(shot, key, "choose a shot ID")
        beats = {k: v for k, v in beats.items() if v["start"] < shot["end"] and v["end"] > shot["start"]}
        texts = [t for t in texts if t["start"] < shot["end"] and t["end"] > shot["start"]]
        return dict(shot=shot, beats=beats, subtitles=texts)
    if mode == "actor":
        require(key in json.loads(bundle["animation.json"])["actors"], key, "choose a cast ID")
        return dict(actor=key, beats={k: v for k, v in beats.items() if v["actor"] == key},
                    shots=[s["id"] for s in board["shots"] if key in s["visible"]],
                    lines=[e["id"] for e in json.loads(bundle["performance.json"]) if e["speaker"] == key])
    return dict(frames=board["frames"], cuts={s["id"]: s["start"] for s in board["shots"]}, beats=beats,
                subtitles=texts)


def explain(exc):
    """Name the episode file and line behind an error whose own text says too little."""
    text = str(exc) or "check the take lock and episode assertions"
    frames = traceback.extract_tb(exc.__traceback__)
    if frames and frames[-1].name == "require":
        return text
    own = [f for f in frames if Path(f.filename).resolve().is_relative_to(HERE.resolve())]
    if own:
        return f"{Path(own[-1].filename).name}:{own[-1].lineno} in {own[-1].name}: {type(exc).__name__} {text}"
    return f"{type(exc).__name__} {text}" if isinstance(exc, (KeyError, IndexError, AssertionError)) else text


def main(mode="compile", *args):
    try:
        if mode in ("check", "shot", "actor"):
            print(json.dumps(inspect(mode, *args)))
        elif mode == "compile":
            require(not (HERE / "checks/release/approval.json").exists()
                    and not (HERE / "release/approval.json").exists(), "episode", "already approved")
            bundle, board, beats = compile_scene()
            publish(HERE, bundle)
            print("PASS conform", board["frames"], "frames", len(beats), "actions")
        elif mode == "verify":
            verify()
        elif mode == "mixed":
            load()
            saved_inputs(read(HERE / RECEIPT), capture=True)
            publish(HERE, {"prepared.json": encode(binding())})
        elif mode == "ready":
            return prepared()
        elif mode == "candidate":
            from movie import check_pipeline
            prepared()
            report = read(HERE / "checks/render.json")
            check_pipeline(report.get("pipeline"), read(HERE / "shots.json")["frames"])
            require(report.get("direction") == binding()["direction"] and report.get("audio") == binding()["mix"]
                    and report["movie"] == sound.digest(HERE / "candidate.mp4")
                    and (not args or report["movie"] == sound.digest(args[0])), "candidate", "render again")
        elif mode == "preview":
            prepared()
            preview(*args)
        else:
            raise ValueError(f"unknown direction mode {mode}")
    except (ValueError, KeyError, OSError, AssertionError, ImportError, TypeError, IndexError,
            ArithmeticError, subprocess.SubprocessError) as exc:
        print(f"FAIL direction: {explain(exc)}", file=sys.stderr)
        raise SystemExit(1)
