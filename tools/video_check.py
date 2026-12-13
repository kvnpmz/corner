"""Quick episode preflight. See tools/video_check.md for the episode hooks."""

import argparse
from contextlib import contextmanager
import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import traceback
from types import SimpleNamespace


HERE = Path(__file__).resolve()
WORKSPACE = HERE.parents[1]
DEFAULT_ROOT = WORKSPACE / "films/ps2/corner"
WIDTH = 180
SIZE = (WIDTH, WIDTH * 16 // 9)
SOURCE = {".py", ".so", ".glsl", ".vert", ".frag", ".geom", ".comp", ".tesc", ".tese", ".inc", ".vs", ".fs"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path):
    return json.loads(path.read_text())


def store(path, value):
    data = compact(value)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fingerprint(args, extra):
    ep = Path(args.episode)
    files = {HERE, HERE.with_suffix(".requirements.txt"), ep / "run", ep / "play.py"}
    files.update(p for p in Path().iterdir() if p.is_file() and p.suffix.lower() in SOURCE)
    files.update(Path().glob(f"build_{ep}.sh"))
    files.update(Path("/usr/share/fonts/TTF").glob("DejaVu*-Bold.ttf"))
    files.update(map(Path, extra))
    roots = {ep, Path("kit"), Path("shared"), Path("shaders"), Path("scene"), Path("src")}
    for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep):
        path = Path(entry).resolve()
        if path != Path.cwd() and path.is_relative_to(Path.cwd()):
            roots.add(path.relative_to(Path.cwd()))
    for root in roots:
        for p in root.rglob("*"):
            if p.is_file() and (p.suffix.lower() in SOURCE or root == ep or root == Path("shaders")):
                if not {"__pycache__", ".hypothesis", "out", "evidence"}.intersection(p.parts):
                    files.add(p)
    packages = ("hypothesis", "sortedcontainers", "moderngl", "glcontext", "numpy", "scipy", "pillow")
    versions = {k: importlib.metadata.version(k) for k in packages}
    env = {
        k: os.getenv(k)
        for k in ("PYTHONPATH", "LIGHT", "OLD_CAST", "PALE", "DRI_PRIME", "LIBGL_ALWAYS_SOFTWARE")
    }
    inputs = {str(p): digest(p) for p in sorted(files)}
    config = [inputs, versions, env, sys.version, args.deep, args.frames, args.legacy]
    return hashlib.sha256(compact(config).encode()).hexdigest()


def gpu(ctx):
    return [ctx.info[k] for k in ("GL_VENDOR", "GL_RENDERER", "GL_VERSION")]


def cached(args, path, current_key):
    if args.force or args.replay or not path.exists():
        return False
    try:
        record = read(path)
        if (
            not isinstance(record, dict)
            or record.get("key") != current_key
            or not isinstance(record.get("summary"), str)
            or not record["summary"].startswith("shots=")
        ):
            return False
    except (OSError, KeyError, TypeError, ValueError):
        return False
    import moderngl

    ctx = moderngl.create_standalone_context(backend="egl")
    try:
        if gpu(ctx) == record.get("gpu"):
            return record["summary"]
    finally:
        ctx.release()


def validate_edit(shots, n, events=None):
    require(type(n) is int and n > 0, f"invalid total frames={n}")
    end, ids = 0, set()
    for shot in shots:
        a, b, sid = shot["start"], shot["end"], shot["id"]
        require(sid not in ids, f"duplicate shot={sid}")
        ids.add(sid)
        require(
            type(a) is type(b) is int and a == end and a < b <= n,
            f"shot={sid} expected_start={end} start={a} end={b} total={n}",
        )
        require(shot.get("duration", b - a) == b - a, f"shot={sid} stale duration")
        if events is not None:
            live = [e for e in events if max(e["start"], a) < min(e["end"], b)]
            for name, key in (("lines", "id"), ("speakers", "speaker")):
                if name in shot:
                    require(
                        len(shot[name]) == len(set(shot[name])) and set(shot[name]) == {e[key] for e in live},
                        f"shot={sid} stale {name}",
                    )
        if "offscreen" in shot:
            require(
                set(shot["offscreen"]) == set(shot["speakers"]) - set(shot["visible"]),
                f"shot={sid} offscreen mismatch",
            )
        end = b
    require(end == n and n > 0, f"incomplete edit covered={end} frames={n}")


def check_clock(board, events):
    fps, rate = board.get("fps", 30), board.get("rate", 48000)
    require(all(type(x) is int and x > 0 for x in (fps, rate)), "invalid fps or rate")
    ids = set()
    for e in events:
        sid = e["id"]
        require(sid not in ids, f"duplicate performance={sid}")
        ids.add(sid)
        a, b = e["start"], e["end"]
        require(type(a) is type(b) is int, f"performance={sid} noninteger frames")
        require(0 <= a < b <= board["frames"], f"performance={e['id']} outside edit")
        if "startSample" in e or "endSample" in e:
            require("samples" in e, f"performance={sid} sample boundary requires samples")
        if "samples" in e:
            begin = e.get("startSample", (a * rate + fps - 1) // fps)
            require(
                all(type(x) is int for x in (e["samples"], begin, e.get("endSample", 0))),
                f"performance={sid} noninteger sample clock",
            )
            end = begin + e["samples"]
            require(
                begin < end
                and begin * fps // rate == a
                and (end * fps + rate - 1) // rate == b
                and end == e.get("endSample", end),
                f"performance={e['id']} sample clock",
            )


def sample_window(frame, fps, rate, begin):
    if begin:
        return (frame * rate + fps - 1) // fps, ((frame + 1) * rate + fps - 1) // fps - 1
    return (frame - 1) * rate // fps + 1, frame * rate // fps


class FailedCase(Exception):
    def __init__(self, name, value, exc):
        self.value = value
        source = traceback.extract_tb(exc.__traceback__)[-1]
        super().__init__(
            f"property={name} case={compact(value)} {type(exc).__name__} "
            f"{Path(source.filename).name}:{source.lineno} {exc}"
        )


class Checks:
    def __init__(self, args, path):
        self.args = args
        self.path = path
        self.saved = read(path) if path.exists() else {}
        require(isinstance(self.saved, dict), f"invalid saved cases {path}")
        self.ran = set()
        self.count = 0
        if args.replay:
            require(self.saved, "no saved counterexamples")

    def save(self, name, value):
        self.saved[name] = value
        store(self.path, self.saved)

    def property(self, name, strategy, test, budget=32):
        from hypothesis import Phase, given, settings

        require(name not in self.ran and name != "render", f"duplicate or reserved property={name}")
        self.ran.add(name)

        def check(value):
            self.count += 1
            try:
                result = test(value)
                require(result is None or bool(result), "returned False")
            except Exception as exc:
                raise FailedCase(name, value, exc) from exc

        if name in self.saved:
            check(self.saved[name])
        if self.args.replay:
            return

        @settings(
            max_examples=budget * (4 if self.args.deep else 1),
            derandomize=True,
            database=None,
            deadline=None,
            report_multiple_bugs=False,
            phases=(Phase.generate, Phase.shrink),
        )
        @given(strategy)
        def generated(value):
            check(json.loads(compact(value)))

        try:
            generated()
        except FailedCase as exc:
            self.save(name, exc.value)
            raise


def episode_module(ep, name):
    """Load a declared episode hook even if a shared namesake precedes it on the path."""
    path = (ep / f"{name}.py").resolve()
    existing = sys.modules.get(name)
    if (
        existing is not None
        and getattr(existing, "__file__", None)
        and Path(existing.__file__).resolve() == path
    ):
        return existing
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def retime(event, delta, fps, rate):
    event["start"] += delta
    event["end"] += delta
    if "samples" not in event:
        return
    low, high = sample_window(event["start"], fps, rate, True)
    if "startSample" in event:
        event["startSample"] = min(max(event["startSample"] + delta * rate // fps, low), high)
        begin = event["startSample"]
    else:
        begin = low
    low, high = sample_window(event["end"], fps, rate, False)
    finish = min(max(begin + event["samples"], low), high)
    event["samples"] = finish - begin
    if "endSample" in event:
        event["endSample"] = finish


def edit_properties(ep, checks):
    from hypothesis import strategies as st

    path = ep / "shots.json"
    if not path.exists():
        return
    board = read(path)
    perf = ep / "performance.json"
    events = read(perf) if perf.exists() else None
    validate_edit(board["shots"], board["frames"], events)
    check_clock(board, () if events is None else events)
    if events is None:
        return
    if not (ep / "board.py").exists():
        return
    compose = getattr(episode_module(ep, "board"), "compose", None)
    if not compose:
        return
    require(compose(events) == board, "stale shots.json, prepare the edit again")

    if len(events) < 2:
        return

    def gap(case):
        i, delta = case["index"], case["delay"]
        shifted = [dict(e) for e in events]
        fps, rate = board.get("fps", 30), board.get("rate", 48000)
        for e in shifted[i:]:
            retime(e, delta, fps, rate)
        new = compose(shifted)
        validate_edit(new["shots"], new["frames"], shifted)
        check_clock(new, shifted)

    checks.property(
        "edit.gap",
        st.fixed_dictionaries({"index": st.integers(1, len(events) - 1), "delay": st.integers(0, 5)}),
        gap,
    )


def scene_properties(play, rules, checks, n):
    import numpy as np
    from hypothesis import strategies as st

    cut = getattr(play, "cut", None)
    if cut is not None:
        require(len(cut) == n, f"cut length={len(cut)} expected={n}")
        for s in play.shots:
            for f in range(s["start"], s["end"]):
                require(cut[f]["id"] == s["id"], f"cut disagrees with shot={s['id']} frame={f}")
    lenses = getattr(play, "lenses", None)
    if lenses is not None:
        require(len(lenses) == n, "incomplete lenses")
        for f, (pos, target, fov) in enumerate(lenses):
            require(
                np.shape(pos) == np.shape(target) == (3,)
                and np.ndim(fov) == 0
                and np.isfinite([*pos, *target, fov]).all()
                and 0 < fov < 180
                and np.linalg.norm(np.subtract(pos, target)) > 1e-6,
                f"invalid camera frame={f}",
            )
    curves = getattr(play, "curves", {})
    for actor, track in curves.items():
        require(len(track) == n and np.isfinite(track).all(), f"actor={actor} invalid curves")

    def frame(f):
        shot = next(s for s in play.shots if s["start"] <= f < s["end"])
        if lenses is not None and callable(getattr(play, "lens", None)):
            for expected, actual in zip(lenses[f], play.lens(f, shot), strict=True):
                np.testing.assert_allclose(actual, expected, atol=1e-6)
        if callable(getattr(play, "motion", None)):
            for actor, track in curves.items():
                np.testing.assert_allclose(play.motion(actor, f), track[f], atol=1e-6)

    checks.property("scene.frame", st.integers(0, n - 1), frame)
    if hasattr(rules, "properties"):
        for name, (strategy, test) in rules.properties(play, st).items():
            checks.property(name, strategy, test)


def render_probes(play, rules, checks, ctx, n):
    from hypothesis import strategies as st
    from PIL import ImageStat

    args = checks.args
    frames = set()
    if not args.replay:
        frames.update(args.frames)
        for s in play.shots:
            frames.update((s["start"], s["end"] - 1))
            if args.deep:
                frames.add((s["start"] + s["end"]) // 2)
        if hasattr(rules, "frames"):
            frames.update(rules.frames(play))
    if "render" in checks.saved:
        frames.add(checks.saved["render"])
    for f in frames:
        require(type(f) is int and 0 <= f < n, f"invalid probe frame={f} frames={n}")
    rendered, review = set(), set()

    def probe(f):
        require(type(f) is int and 0 <= f < n, f"invalid probe frame={f} frames={n}")
        sid = next(s["id"] for s in play.shots if s["start"] <= f < s["end"])
        try:
            image = play.render(f)
            error = ctx.error
            require(error == "GL_NO_ERROR", error)
            require(image.size == SIZE and image.mode in ("RGB", "RGBA"), f"image={image.size} {image.mode}")
            if image.mode == "RGBA":
                require(image.getextrema()[3][1] > 0, "fully transparent frame")
            if all(lo == hi for lo, hi in image.getextrema()[:3]):
                require(
                    hasattr(rules, "allow_solid") and rules.allow_solid(play, f),
                    f"solid frame rgb={image.getpixel((0, 0))}",
                )
            elif ImageStat.Stat(image.convert("L")).stddev[0] <= 12:
                review.add(f)
            if hasattr(rules, "check_frame"):
                result = rules.check_frame(play, f, image)
                require(result is None or bool(result), "check_frame returned False")
            rendered.add(f)
        except Exception as exc:
            raise ValueError(f"shot={sid} frame={f} {type(exc).__name__} {exc}") from exc

    checks.property("render.frame", st.integers(0, n - 1), probe, budget=6)
    for f in sorted(frames - rendered):
        try:
            probe(f)
        except Exception:
            checks.save("render", f)
            raise
    warnings = ",".join(map(str, sorted(review)[:8]))
    return f"frames={len(rendered)}" + (f" low_contrast={len(review)} inspect={warnings}" if review else "")


@contextmanager
def preview_guard(legacy):
    """Keep legacy builders' incidental PNG exports out of the production tree."""
    from PIL import Image

    original = Image.Image.save

    def save(image, dest, *args, **kwargs):
        if not isinstance(dest, (str, bytes, os.PathLike)):
            return original(image, dest, *args, **kwargs)
        require(legacy, f"unexpected image export {dest}, use --legacy for old builders")

    Image.Image.save = save
    try:
        yield
    finally:
        Image.Image.save = original


def worker(args):
    require(__debug__, "Python optimization disables episode assertions")
    ep = Path(args.episode)
    root_id = hashlib.sha256(os.fsencode(Path.cwd())).hexdigest()[:16]
    folder = Path(os.environ["HYPOTHESIS_STORAGE_DIRECTORY"]).parent / root_id / ep
    folder.mkdir(parents=True, exist_ok=True)
    passed = folder / "pass.json"
    # Discover current dependency membership on hits too. A glob may have grown.
    # Guard hook imports as well as setup and drawing. A failed run cannot
    # leave an older certificate behind, even if setup raised before rendering.
    try:
        with preview_guard(args.legacy):
            return preflight(args, ep, folder, passed)
    except BaseException:
        passed.unlink(missing_ok=True)
        raise


def preflight(args, ep, folder, passed):
    sys.path.append(str(ep.resolve()))
    sys.path.append(str(Path.cwd()))
    # Use the installed packages’ normal bytecode caches. Episode imports below
    # must read source even when a same-size edit preserves the old timestamp.
    for package in ("hypothesis", "numpy", "scipy.io", "scipy.spatial", "scipy.ndimage"):
        importlib.import_module(package)
    sys.pycache_prefix = os.devnull
    rules = episode_module(ep, "preflight") if (ep / "preflight.py").is_file() else SimpleNamespace()
    prepare = episode_module(ep, "prepare") if (ep / "prepare.py").is_file() else None

    def dependencies():
        files = {str(p) for module in (rules, prepare) if hasattr(module, "inputs") for p in module.inputs()}
        if args.legacy:
            files.update(str(p) for p in Path("media").rglob("*") if p.is_file())
        return sorted(files)

    extra = dependencies()
    key = fingerprint(args, extra)
    hit = cached(args, passed, key)
    if hit:
        return f"cached {hit}"
    passed.unlink(missing_ok=True)
    checks = Checks(args, folder / "failures.json")
    edit_properties(ep, checks)
    summary, device = run_scene(args, ep, rules, checks)
    if not args.replay:
        require(fingerprint(args, dependencies()) == key, "inputs changed during preflight, retry")
        store(passed, {"key": key, "extra": extra, "gpu": device, "summary": summary})
    return summary


def run_scene(args, ep, rules, checks):
    play = importlib.import_module("play")
    require(Path(play.__file__).resolve() == (ep / "play.py").resolve(), "run imported the wrong play module")
    play.setup(WIDTH, 0)
    if not args.legacy or hasattr(play, "data"):
        play.data()
    import moderngl

    ctx = moderngl.get_context()
    error = ctx.error
    require(error == "GL_NO_ERROR", f"setup {error}")
    runtime = getattr(play, "B", None)
    runtime = runtime if isinstance(runtime, dict) else {}
    n = getattr(play, "N", runtime.get("frames"))
    require(n is not None, "supply play.N or play.B['frames']")
    require(
        type(runtime.get("frames", n)) is int and runtime.get("frames", n) == n, "renderer totals disagree"
    )
    prepared = read(ep / "shots.json") if (ep / "shots.json").is_file() else {}
    events = getattr(play, "events", None)
    validate_edit(play.shots, n, events)
    if prepared:

        def spans(shots):
            return [(s["id"], s["start"], s["end"]) for s in shots]

        require(
            n == prepared["frames"] and spans(play.shots) == spans(prepared["shots"]),
            "renderer disagrees with prepared edit",
        )
    # The presentation clock exists independently of a dialogue track.
    # Validate each declaration before merging so a valid one cannot mask a bad one.
    check_clock(runtime, ())
    clock = {**runtime, **prepared, "frames": n}
    if prepared and runtime:
        for key, default in (("fps", 30), ("rate", 48000)):
            require(
                runtime.get(key, default) == prepared.get(key, default),
                f"renderer disagrees with prepared {key}",
            )
    check_clock(clock, () if events is None else events)
    if events is not None:
        perf = ep / "performance.json"
        if perf.exists():

            def timings(rows):
                rate, fps = clock.get("rate", 48000), clock.get("fps", 30)
                return [
                    (
                        r["id"],
                        r.get("speaker"),
                        r["start"],
                        r["end"],
                        r.get("samples"),
                        r.get("startSample", (r["start"] * rate + fps - 1) // fps),
                    )
                    for r in rows
                ]

            require(timings(events) == timings(read(perf)), "renderer disagrees with prepared performances")
    scene_properties(play, rules, checks, n)
    frames = render_probes(play, rules, checks, ctx, n)
    if args.replay:
        missing = checks.saved.keys() - checks.ran - {"render"}
        require(not missing, f"unknown replay properties={sorted(missing)}")
    summary = f"{'replay ' if args.replay else ''}shots={len(play.shots)} examples={checks.count} {frames}"
    return summary, gpu(ctx)


def launch(args):
    ep = args.episode
    require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", ep), "expected episode name")
    root = args.root.resolve()
    for name in ("run", "play.py"):
        require((root / ep / name).is_file(), f"missing {root / ep / name}")
    env = os.environ.copy()
    venv = WORKSPACE / "venv"
    env["PATH"] = str(venv / "bin") + os.pathsep + env["PATH"]
    env["VIRTUAL_ENV"] = str(venv)
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONPATH"] = ep
    env.pop("PYTHONOPTIMIZE", None)
    cache = Path(env.get("XDG_CACHE_HOME", Path.home() / ".cache")).resolve() / "video-check"
    env["HYPOTHESIS_STORAGE_DIRECTORY"] = str(cache / "hypothesis")
    cmd = ["sh", f"{ep}/run", "-B", str(HERE), "--worker", *sys.argv[1:]]
    proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, errors="replace")
    lines = proc.stdout.splitlines()
    if lines and lines[-1].startswith("VIDEO_CHECK "):
        result = lines[-1].removeprefix("VIDEO_CHECK ")
        if proc.returncode == 0:
            return result
        raise RuntimeError(result)
    raise RuntimeError((proc.stderr or proc.stdout or f"runner exit={proc.returncode}").strip()[-300:])


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, f"FAIL {message}\n")


def main():
    start = time.monotonic()
    parser = Parser(description=__doc__)
    parser.add_argument("episode")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="directory containing the episode")
    parser.add_argument("--frames", nargs="+", type=int, default=[], help="additional zero-based frames")
    parser.add_argument("--force", action="store_true", help="ignore cached success")
    parser.add_argument("--deep", action="store_true", help="128 examples per property and shot midpoints")
    parser.add_argument("--replay", action="store_true", help="recheck saved counterexamples only")
    parser.add_argument(
        "--legacy", action="store_true", help="allow inline pose evaluation and suppress PNG exports"
    )
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        result = worker(args) if args.worker else launch(args)
        ok = True
    except (Exception, SystemExit) as exc:
        result = str(exc) if isinstance(exc, (RuntimeError, FailedCase)) else f"{type(exc).__name__} {exc}"
        ok = False
    result = " ".join(result.split())[:400]
    if args.worker:
        print(f"\nVIDEO_CHECK {result}")
    else:
        print(f"{'PASS' if ok else 'FAIL'} {args.episode} {result} time={time.monotonic() - start:.3f}s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
