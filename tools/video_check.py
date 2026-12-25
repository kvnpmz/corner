"""Quick episode preflight. See tools/video_check.md for the episode hooks."""

import argparse
from contextlib import contextmanager
import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
import math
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
DEFAULT_ROOT = WORKSPACE / "corner"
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


def declared_inputs(extra):
    """Keep local paths portable and preserve absolute external hook inputs."""
    root = Path.cwd()
    files = {}
    for name in extra:
        path = Path(name).absolute()
        require(path.resolve() == path and path.is_file(), f"invalid verification input {name}")
        key = path.relative_to(root) if path.is_relative_to(root) else path
        files[str(key)] = digest(path)
    return files


def fingerprint(args, extra):
    ep = Path(args.episode)
    files = {HERE, HERE.with_suffix(".requirements.txt"), ep / "run", ep / "play.py"}
    files.update(p for p in Path().iterdir() if p.is_file() and p.suffix.lower() in SOURCE)
    files.update(ep.glob("build.sh"))
    files.update(Path("/usr/share/fonts/TTF").glob("DejaVu*-Bold.ttf"))
    files.update(map(Path, extra))
    roots = {ep, Path("kit"), Path("engine"), Path("shaders"), Path("library/cast")}
    for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep):
        path = Path(entry).resolve()
        if path != Path.cwd() and path.is_relative_to(Path.cwd()):
            roots.add(path.relative_to(Path.cwd()))
    for root in roots:
        for p in root.rglob("*"):
            if p.is_file() and (p.suffix.lower() in SOURCE or root in (ep, Path("shaders"), Path("library/cast"))):
                if (ep == Path("next") or ep.parent == Path("episodes")) and ({"work", "checks", "versions", "release"}.intersection(p.parts)
                                         or p.name.startswith("candidate.")):
                    continue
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
        self.boundary = {}
        self.count = 0
        if args.replay:
            require(self.saved, "no saved counterexamples")

    def save(self, name, value):
        self.saved[name] = value
        store(self.path, self.saved)

    def fit_frames(self, n):
        """Retry obsolete built-in probes on the new boundary without rewriting the saved case."""
        for name in ("render", "render.frame", "scene.frame", "direct.frame", "direct.readback"):
            frame = self.saved.get(name)
            if type(frame) is int and frame >= n:
                self.boundary[name] = max(0, n - (4 if name == "direct.readback" else 1))

    def property(self, name, strategy, test, budget=32, *, required=(), external=False):
        """Generate and shrink with the full budget, then fill unvisited mandatory cases."""
        from hypothesis import Phase, given, settings
        from hypothesis.errors import Flaky

        require(name not in self.ran and name != "render", f"duplicate or reserved property={name}")
        self.ran.add(name)
        pending = {} if self.args.replay else {compact(v): v for v in required}
        failed = []

        def check(value):
            self.count += 1
            if pending:
                pending.pop(compact(value), None)
            try:
                result = test(value)
                require(result is None or bool(result), "returned False")
            except Exception as exc:
                failed.append(FailedCase(name, value, exc))
                raise failed[-1] from exc

        if name in self.saved:
            check(self.boundary.get(name, self.saved[name]))
        if self.args.replay:
            return

        cases = []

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
            case = json.loads(compact(value))
            if external:
                cases.append(case)
            else:
                check(case)

        try:
            generated()
            for value in cases:
                check(value)
            for value in list(pending.values()):
                check(value)
        except FailedCase as exc:
            self.save(name, exc.value)
            raise
        except Flaky as exc:
            raise RuntimeError(f"unsteady check, the same case failed and then passed: {failed[-1]}") from exc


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


def resize_line(events, i, delta, fps, rate):
    """Return a private performance with one take resized and later starts shifted."""
    from copy import deepcopy

    shifted = deepcopy(events)
    line = shifted[i]
    line["end"] += delta
    if "samples" in line:
        begin = line.get("startSample", sample_window(line["start"], fps, rate, True)[0])
        low, high = sample_window(line["end"], fps, rate, False)
        proposed = begin + line["samples"] + delta * rate // fps
        finish = min(max(proposed, low, begin + 1), high)
        line["samples"] = finish - begin
        if "endSample" in line:
            line["endSample"] = finish
    for event in shifted[i + 1 :]:
        retime(event, delta, fps, rate)
    return shifted


def validate_board(board, events):
    validate_edit(board["shots"], board["frames"], events)
    check_clock(board, events)


def edit_properties(ep, checks, timeline=None):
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
        if timeline is None:
            validate_board(compose(shifted), shifted)
        else:
            timeline.gap(compose, shifted)

    checks.property(
        "edit.gap",
        st.fixed_dictionaries({"index": st.integers(1, len(events) - 1), "delay": st.integers(0, 5)}),
        gap,
    )


def _number(value, label):
    from numbers import Real

    require(
        isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value),
        f"invalid {label}={value!r}",
    )
    return float(value)


def _point(value):
    point = tuple(_number(x, "coordinate") for x in value)
    require(len(point) == 3, f"expected XYZ, got {point}")
    return point


class Constraints:
    """Optional episode rules. Keep these in the checker so a sealed copy works offline."""

    def __init__(self, checks, play, clock):
        from hypothesis import strategies as st

        self.st = st
        self.checks = checks
        self.n = clock["frames"]
        self.fps = clock.get("fps", 30)
        self.rate = clock.get("rate", 48000)
        self.cuts = {s["start"]: s["id"] for s in play.shots[1:]}
        self.events = getattr(play, "events", None)

    def _rule(self, kind, name, strategy, test, required=()):
        require(
            isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name),
            f"invalid {kind} name={name!r}",
        )
        self.checks.property(f"{kind}.{name}", strategy, test, required=required)

    def _span(self, start, end):
        require(
            type(start) is type(end) is int and 0 <= start < end <= self.n,
            f"invalid span=[{start},{end}) frames={self.n}",
        )

    def _window(self, kind, name, span, test, *, every=False):
        start, end = span
        self._span(start, end)

        def probe(f):
            require(type(f) is int and start <= f < end, f"frame={f} outside {span}")
            test(f)

        require(type(every) is bool, "every must be a boolean")
        if every:
            required = range(start, end)
        else:
            required = [start, (start + end) // 2, end - 1]
            for cut in self.cuts:
                if start < cut < end:
                    required.extend((cut - 1, cut))
        self._rule(kind, name, self.st.integers(start, end - 1), probe, required)

    def contact(self, name, span, points, *, tolerance, every=False):
        """Two world-space landmarks that must meet."""
        limit = _number(tolerance, "tolerance")
        require(limit >= 0, "negative contact tolerance")

        def probe(f):
            a, b = points(f)
            gap = math.dist(_point(a), _point(b))
            require(gap <= limit, f"frame={f} distance={gap:g} max={limit:g}")

        self._window("contact", name, span, probe, every=every)

    def clearance(self, name, span, gap, *, minimum, every=False):
        """Episode geometry supplies a signed surface distance, negative inside."""
        limit = _number(minimum, "minimum")

        def probe(f):
            actual = _number(gap(f), "clearance")
            require(actual >= limit, f"frame={f} clearance={actual:g} min={limit:g}")

        self._window("clearance", name, span, probe, every=every)

    def foley(self, name, frame, onset, *, tolerance_samples, offset_samples=0):
        """Measured onset relative to the first sample of the visual frame."""
        require(type(frame) is int and 0 <= frame < self.n, f"invalid Foley frame={frame}")
        require(
            type(tolerance_samples) is type(offset_samples) is int and tolerance_samples >= 0,
            "expected integer sample offset and nonnegative tolerance",
        )
        target = sample_window(frame, self.fps, self.rate, True)[0] + offset_samples
        stop = self.n * self.rate // self.fps
        require(0 <= target < stop, f"Foley target={target} outside edit")

        def probe(f):
            require(f == frame, f"cue moved to frame={frame}")
            sample = onset()
            require(type(sample) is int and 0 <= sample < stop, f"frame={f} invalid onset={sample}")
            require(
                abs(sample - target) <= tolerance_samples,
                f"frame={f} onset={sample} target={target} delta={sample - target} max={tolerance_samples} samples",
            )

        self._rule("foley", name, self.st.just(frame), probe)

    def ownership(self, name, spans, owner):
        """A contiguous schedule of exclusive owners. Check every frame, including handoffs."""
        schedule = {}
        previous = None
        for start, end, expected in spans:
            self._span(start, end)
            require(previous is None or start == previous, f"{name} ownership gap or overlap at {start}")
            require(isinstance(expected, str) and expected, f"invalid owner={expected!r}")
            schedule.update(dict.fromkeys(range(start, end), expected))
            previous = end
        require(schedule, f"empty ownership schedule for {name}")

        def probe(f):
            actual = owner(f)
            require(
                isinstance(actual, str) and actual == schedule[f],
                f"frame={f} owner={actual!r} expected={schedule[f]!r}",
            )

        self._window("ownership", name, (min(schedule), previous), probe, every=True)

    def eyeline(self, name, span, sight, *, degrees, every=False):
        """World-space eye centre, gaze direction and intended target point."""
        limit = _number(degrees, "degrees")
        require(0 <= limit <= 180, "eyeline degrees outside [0,180]")

        def unit(v):
            length = math.hypot(*v)
            require(math.isfinite(length) and length > 0, "degenerate gaze ray or target")
            return [x / length for x in v]

        def probe(f):
            eye, ray, target = map(_point, sight(f))
            aim = unit([t - o for t, o in zip(target, eye)])
            direction = unit(ray)
            chord = math.dist(direction, aim)
            angle = math.degrees(2 * math.asin(min(1, chord / 2)))
            require(angle <= limit + 1e-12, f"frame={f} angle={angle:g} max={limit:g} degrees")

        self._window("eyeline", name, span, probe, every=every)

    def continuity(self, name, state, *, cuts=None, max_jump=None):
        """Match exact JSON state or bound a world-space jump across selected cuts."""
        frames = list(self.cuts if cuts is None else cuts)
        require(
            frames and all(type(f) is int and f in self.cuts for f in frames),
            f"expected nonempty cut starts, got {frames}",
        )
        if max_jump is not None:
            max_jump = _number(max_jump, "max_jump")
            require(max_jump >= 0, "negative max_jump")

        def probe(f):
            require(f in frames, f"unknown cut={f}")
            where = f"cut={self.cuts[f]} frames={f - 1},{f}"
            if max_jump is None:
                before, after = compact(state(f - 1)), compact(state(f))
                require(before == after, f"{where} state={before} -> {after}")
            else:
                jump = math.dist(_point(state(f - 1)), _point(state(f)))
                require(jump <= max_jump, f"{where} jump={jump:g} max={max_jump:g}")

        self._rule("continuity", name, self.st.sampled_from(frames), probe, frames)

    def dialogue(self, name, compose, *, duration_frames, lines=None, check=None):
        """Vary a line's duration, preserve the gaps and recompose on private events."""
        from copy import deepcopy

        events = self.events
        require(events, "dialogue needs play.events")
        indices = {e["id"]: i for i, e in enumerate(events)}
        ids = list(indices if lines is None else lines)
        require(
            ids and len(ids) == len(set(ids)) and all(k in indices for k in ids),
            f"invalid dialogue lines={ids}",
        )
        lo, hi = duration_frames
        require(type(lo) is type(hi) is int and lo <= hi and (lo or hi), "invalid duration_frames")
        for key in ids:
            row = events[indices[key]]
            require(row["end"] + lo > row["start"], f"nonpositive duration for {key}")

        def probe(case):
            key, delta = case["line"], case["delta"]
            require(key in ids and lo <= delta <= hi, "retiming case outside contract")
            shifted = resize_line(events, indices[key], delta, self.fps, self.rate)
            board = compose(deepcopy(shifted))
            require(
                (board.get("fps", 30), board.get("rate", 48000)) == (self.fps, self.rate),
                "retimed edit changed fps or rate",
            )
            validate_board(board, shifted)
            if check is not None:
                return check(board, shifted)
            require(
                board["frames"] == self.n + delta,
                f"retimed frames={board['frames']} expected={self.n + delta}",
            )

        strategy = self.st.fixed_dictionaries(
            {"line": self.st.sampled_from(ids), "delta": self.st.integers(lo, hi)}
        )
        required = [{"line": key, "delta": d} for key in ids for d in (lo, hi)]
        self._rule("dialogue", name, strategy, probe, required)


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


def render_probes(play, rules, checks, ctx, n, exposure=None):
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
        frames.add(checks.boundary.get("render", checks.saved["render"]))
    for f in frames:
        require(type(f) is int and 0 <= f < n, f"invalid probe frame={f} frames={n}")
    rendered, review = set(), set()
    risks = {}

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
            if exposure:
                risk = exposure(f, image)
                if risk:
                    risks[f] = f"{sid} frame={f} {risk}"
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
            if f != checks.boundary.get("render"):
                checks.save("render", f)
            raise
    warnings = ",".join(map(str, sorted(review)[:8]))
    summary = f"frames={len(rendered)}" + (f" low_contrast={len(review)} inspect={warnings}" if review else "")
    if risks:
        summary += " suspect_exposure " + ", ".join(risks[f] for f in sorted(risks)[:8])
    return summary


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


def cache_key(ep):
    """Keep saved examples local to one episode even when the next directory is reused."""
    project = os.fsencode(Path.cwd())
    card = ep / "EPISODE.md"
    if (ep == Path("next") or ep.parent == Path("episodes")) and card.is_file():
        part = re.match(rb"^# Part ([1-9][0-9]*)\b", card.read_bytes())
        if part:
            project += b"\0" + part[1]
    return hashlib.sha256(project).hexdigest()[:16]


def worker(args):
    require(__debug__, "Python optimization disables episode assertions")
    ep = Path(args.episode)
    folder = Path(os.environ["HYPOTHESIS_STORAGE_DIRECTORY"]).parent / cache_key(ep) / ep
    folder.mkdir(parents=True, exist_ok=True)
    passed = folder / "pass.json"
    try:
        with preview_guard(args.legacy):
            return preflight(args, ep, folder, passed)
    except BaseException:
        passed.unlink(missing_ok=True)
        raise


def preflight(args, ep, folder, passed):
    sys.path.append(str(ep.resolve()))
    sys.path.append(str(Path.cwd()))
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
    timeline = None
    if (ep == Path("next") or ep.parent == Path("episodes")) and any((ep / name).is_file() for name in ("direction.json", "cues.json")):
        import scene_checks

        require(Path(scene_checks.__file__).resolve() == Path("engine/scene_checks.py").resolve(),
                "restore live engine/scene_checks.py")
        timeline = scene_checks.Timeline(ep, validate_board)
        timeline.generated(checks, resize_line)
    edit_properties(ep, checks, timeline)
    summary, device = run_scene(args, ep, rules, checks, timeline)
    if not args.replay:
        require(fingerprint(args, dependencies()) == key, "inputs changed during preflight, retry")
        if os.getenv("CORNER_VERIFY_INPUTS") == "1" and (ep / "preflight.py").is_file():
            kind = "deep" if args.deep else "normal"
            store(ep / "checks" / f"video-{kind}-inputs.json", declared_inputs(extra))
        store(passed, {"key": key, "extra": extra, "gpu": device, "summary": summary})
    return summary


def run_scene(args, ep, rules, checks, timeline=None):
    play = importlib.import_module("play")
    require(Path(play.__file__).resolve() == (ep / "play.py").resolve(), "run imported the wrong play module")
    if timeline is None:
        scope = play.setup(WIDTH, 0)
        if not args.legacy or hasattr(play, "data"):
            play.data()
    else:
        play.data()
        play.make_cast(reuse_maps=True)
        scope = play.stage(WIDTH, 0)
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
    checks.fit_frames(n)
    exposure = None
    if timeline is not None:
        import pose_checks
        import scene_checks
        import subtitles
        from functools import partial

        exposure = partial(scene_checks.exposure, subtitles.load(ep))
        if not args.deep and not args.replay:
            # Before any other frame has established texture bindings on this stage.
            pose_checks.random_access(play)
    scene_properties(play, rules, checks, n)
    added = 0
    if hasattr(rules, "constraints"):
        count = len(checks.ran)
        result = rules.constraints(play, Constraints(checks, play, clock))
        require(result is None, "constraints must register checks and return None")
        added = len(checks.ran) - count
    frames = render_probes(play, rules, checks, ctx, n, exposure)
    if timeline is not None:
        timeline.playback(checks, play, scope)
    if args.replay:
        missing = checks.saved.keys() - checks.ran - {"render"}
        require(not missing, f"unknown replay properties={sorted(missing)}")
    summary = f"{'replay ' if args.replay else ''}shots={len(play.shots)} examples={checks.count} {frames}"
    for key, frame in checks.boundary.items():
        summary += f" saved-{key}={checks.saved[key]}->{frame}"
    if added:
        summary += f" constraints={added}"
    if timeline is not None:
        summary += timeline.summary()
    return summary, gpu(ctx)


def launch(args):
    ep = args.episode
    require(re.fullmatch(r"(?:[A-Za-z0-9_][A-Za-z0-9_.-]*|episodes/part[1-9][0-9]*)", ep), "expected episode name")
    root = args.root.resolve()
    if ep.startswith("episodes/"):
        sys.path.insert(0,str(HERE.parent/"corner"))
        from cornerctl.contracts import validate
        validate(root,int(ep.split("part")[1]))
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
        if ok and " suspect_exposure " in result:
            print("WARN sampled exposure • " + result.split(" suspect_exposure ", 1)[1].split(" scenes=")[0]
                  + " • inspect before drawing the movie")
        print(f"{'PASS' if ok else 'FAIL'} {args.episode} {result} time={time.monotonic() - start:.3f}s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
