"""Required directed wiring and read-only inspection of production receipts."""

import json
from pathlib import Path
import tomllib

from .config import Layout, TOOL_ROOT
from .errors import RefusedError
from .util import sha256_file

TEMPLATES = TOOL_ROOT / "templates/direct"
ENTRY = ["sh", "next/run"]
PROBE = ENTRY + ["{checker}", "next", "--root", "{root}", "--force"]
CHECKER = "/workspace/tools/video_check.py"
VERIFY = dict(
    video_check=PROBE,
    video_check_deep=PROBE + ["--deep"],
    pass_prefix="PASS next ",
    checker_shared=CHECKER,
    checker="",
    engine_check=ENTRY + ["engine/check.py", "next", "{master}"],
)
REVIEWS = {
    "delivery-encode": ENTRY + ["-m", "presets", "{master}"],
    "direction-verify": ENTRY + ["next/prepare.py", "verify"],
    "direction-candidate": ENTRY + ["next/prepare.py", "candidate", "{master}"],
    "production-gates": ENTRY + ["engine/production.py", "gates"],
    "production-models": ENTRY + ["engine/production.py", "models"],
    "production-screen": ENTRY + ["engine/production.py", "screen", "{master}"],
}
# These exact historical commands are now implemented together in the shared passes.
REPLACED = {
    "gates": ENTRY + ["next/gates.py"],
    "captions": ENTRY + ["next/captions_check.py"],
    **{
        name: ENTRY + [f"next/{script}.py", "{master}"]
        for name, script in [
            ("opening", "opening"),
            ("performance", "performance_review"),
            ("eyes", "eye_review"),
            ("sightlines", "sightlines"),
            ("boundary", "boundary"),
        ]
    },
}


def release_config(data, legacy):
    verify = data.setdefault("verify", {})
    verify.update(VERIFY)
    extras = [
        r
        for r in verify.get("reviews", [])
        if r["name"] not in REVIEWS
        and not (legacy and r["name"] in REPLACED and r["command"] == REPLACED[r["name"]])
    ]
    verify["reviews"] = [dict(name=k, required=True, command=v) for k, v in REVIEWS.items()] + extras
    return data


def wiring(layout):
    n = layout.number()
    for name in ("build.sh", "run", "prepare.py", "board.py", "play.py", "readings.py", "roster.py"):
        path = layout.next / name
        template = (TEMPLATES / name).read_bytes().replace(b"@N@", str(n).encode())
        if path.resolve() != path or not path.is_file() or path.read_bytes() != template:
            raise RefusedError(
                f"next/{name} is missing or lacks the directed movie wiring",
                next_hint="restore the shared entry points per PRODUCTION.md",
            )
    for name in (
        "render_cut",
        "movie",
        "packed",
        "production",
        "voicebank",
        "soundstage",
        "screening",
        "pose_checks",
        "import_poses",
    ):
        path = layout.root / "engine" / f"{name}.py"
        if not path.is_file() or path.resolve() != path:
            raise RefusedError(f"restore the live engine/{name}.py")
    try:
        path = layout.next / "release.toml"
        if path.resolve() != path:
            raise ValueError("linked config")
        verify = tomllib.loads(path.read_text())["verify"]
        rows = verify["reviews"]
        reviews = {r["name"]: r for r in rows}
        if len(reviews) != len(rows) or any(verify.get(k) != v for k, v in VERIFY.items()):
            raise ValueError("restore forced checks, unique reviews and delivery checks")
        for k, command in REVIEWS.items():
            if reviews[k] != dict(name=k, required=True, command=command):
                raise ValueError(f"restore required review {k}")
    except (KeyError, ValueError, OSError, TypeError) as exc:
        raise RefusedError(
            f"next/release.toml: {exc}", next_hint="restore shared reviews per PRODUCTION.md"
        )


def file_hash(root, name):
    p = root / name
    if Path(name).is_absolute() or ".." in Path(name).parts or p.resolve() != p or not p.is_file():
        raise ValueError(f"restore {name}")
    return sha256_file(p)


def sources(root):
    """Bind fresh passes to the complete input set, including non-code dependencies."""

    def load(name):
        return json.loads((root / name).read_bytes())

    files = ["next/direction.json", "next/prepared.json"]
    result = {name: file_hash(root, name) for name in files}
    receipt, prepared = map(load, files)
    if result[files[0]] != prepared["direction"]:
        raise ValueError("stale direction")
    inputs = dict(receipt["inputs"])
    for tree in ("next/media", "next/characters", "library/cast", "engine", "next"):
        for path in (root / tree).rglob("*"):
            p = path.relative_to(root)
            if not path.is_file() or "__pycache__" in p.parts:
                continue
            if tree == "next" and (
                p.suffix not in (".py", ".glsl")
                or {"work", "versions", "release", "checks"}.intersection(p.parts)
            ):
                continue
            if str(p) not in inputs:
                raise ValueError(f"new input {p}, rerun prep")
    outputs = {"next/" + k: v for k, v in receipt["outputs"].items()}
    saved = {f"next/checks/direction-inputs/{inputs[k]}": inputs[k] for k in receipt["saved"]}
    if set(prepared["stems"]) != {"dialogue", "atmosphere", "foley", "music", "premix"}:
        raise ValueError("missing stem receipts")
    audio = {f"next/audio/{k}.wav": v for k, v in dict(prepared["stems"], mix=prepared["mix"]).items()}
    for name, sha in (inputs | outputs | saved | audio).items():
        if file_hash(root, name) != sha:
            raise ValueError(f"{name} changed, rerun prep")
    result["checker"] = sha256_file(CHECKER)
    return result


def evidence(root, movie):
    checks = root / "next/checks"

    def report(name):
        return json.loads((checks / name).read_bytes())

    rows = report("poses/source.json")
    models = report("poses/blender.json")["checks"]
    validation = report("poses/validation.json")
    if (
        not rows
        or len(rows) != len(models)
        or validation["direction"] != file_hash(root, "next/direction.json")
        or validation["poses"] != len(rows)
        or validation["randomAccess"]["exact"] is not True
        or report("captions.json")["sha256"] != file_hash(root, "next/candidate.srt")
    ):
        raise ValueError("incomplete Blender evidence")
    names = [
        "next/checks/" + k
        for k in ("poses/source.json", "poses/blender.json", "poses/validation.json", "captions.json")
    ]
    for r, m in zip(rows, models, strict=True):
        name = "next/checks/poses/" + r["name"]
        if not m["boundsOK"] or r["sha256"] != m["sha256"] or file_hash(root, name) != r["sha256"]:
            raise ValueError(f"bad pose {name}")
    if movie:
        for key in ("checks", "eyes", "matched", "performance", "sightlines", "audio-review"):
            if report(key + ".json")["sha256"] != movie:
                raise ValueError(f"stale {key} report")
            names.append(f"next/checks/{key}.json")
        names += [
            "next/checks/" + k
            for k in ("candidate-engine.json", "render.json", "pages.json", "workprint-look.jpg")
        ]
        early = "next/work/early/night"
        early_sha = file_hash(root, f"{early}/workprint.mp4")
        for relative, field in (("render.json", "movie"), ("checks/checks.json", "sha256"),
                                ("checks/audio-review.json", "sha256")):
            name = f"{early}/{relative}"
            if json.loads((root / name).read_bytes())[field] != early_sha:
                raise ValueError(f"stale workprint evidence {name}")
        names += [
            "next/work/early/night/workprint.mp4",
            "next/work/early/night/render.json",
            "next/work/early/night/candidate-engine.json",
            "next/work/early/night/inputs/engine.json",
            "next/work/early/night/checks/checks.json",
            "next/work/early/night/checks/audio-review.json",
            "next/candidate.sha256",
        ]
        matches = report("matched.json")
        frames = set(matches["edges"]) | set(map(int, matches["frames"]))
        fast = matches["fastest"]
        frames.update(f for f in (fast-1, fast+1) if 0 <= f <= max(matches["edges"]))
        names.extend(f"next/work/detail/full_{f:04}.png" for f in sorted(frames))
        names.extend(
            "next/checks/" + name for name in ("streams.json", "loudness.txt", "speech.csv", "master.csv")
        )
        board = json.loads((root / "next/shots.json").read_bytes())
        names.extend(f"next/checks/sequence-{s['id']}.jpg" for s in board["shots"])
        if report("eyes.json")["shots"]:
            names.append("next/checks/eye-pairs.png")
        if report("performance.json")["lines"]:
            names.append("next/checks/mouths.jpg")
    return {name: file_hash(root, name) for name in names}


def receipt(root, full):
    return root / "next/checks" / ("evidence-index.json" if full else "pre-render.json")


def proof(root, full=True):
    layout = Layout(root)
    try:
        wiring(layout)
        index = json.loads(receipt(root, full).read_bytes())
        movie = file_hash(root, "next/candidate.mp4") if full else None
        required = {
            "direction-ready",
            "video-normal",
            "video-deep",
            "review-direction-verify",
            "review-production-gates",
            "review-production-models",
        }
        if full:
            required.update(
                {
                    "engine-check",
                    "preflight",
                    "review-direction-candidate",
                    "review-delivery-encode",
                    "review-production-screen",
                }
            )
        if (
            index["episode"] != layout.number()
            or index["sha256"] != movie
            or index["sources"] != sources(root)
            or index["evidence"] != evidence(root, movie)
            or not required <= set(index["passed"])
        ):
            raise ValueError("fresh verification required")
        return index
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        raise RefusedError(
            f"production evidence missing or stale: {exc}",
            next_hint=f"corner verify {layout.number()}" + ("" if full else " --only standard,episode"),
        )


def next_step(root, n):
    """A hint only. Never imports an episode, authorizes a release or changes a file."""
    layout = Layout(root)
    here = layout.next
    try:
        wiring(layout)
    except (OSError, ValueError, RefusedError) as exc:
        return f"check fork wiring • {str(exc)[:105]}"
    if not (here / "SCRIPT.md").is_file():
        return "write next/SCRIPT.md, then set actors in cues.json and readings in voices.json"
    options = layout.checks / "night/options.json"
    if not options.is_file():
        return f"corner build {n} voices"
    audition = f"corner direct {n} takes • audition, set pick and why, then corner build {n} approve"
    if not (here / "approved.json").is_file() or not (here / "take-decisions.json").is_file():
        return audition
    try:
        decisions = json.loads((here / "take-decisions.json").read_bytes())
        lines = json.loads((here / "voices.json").read_bytes())["lines"]
        choices = {k: [row.get("pick"), row.get("why")] for k, row in lines.items()}
        if decisions["options"] != sha256_file(options) or decisions["choices"] != choices:
            return audition
        if not (here / "direction.json").is_file():
            return f"finish the scene and mix, then corner build {n} prep"
        sources(root)
    except (ValueError, OSError, KeyError, AttributeError, TypeError):
        return f"corner build {n} prep • after any new takes, audition and lock them first"
    if not (here / "staging.py").is_file():
        return "write next/staging.py using DIRECTING.md, then preview one shot"
    if not (layout.work / "early/night/workprint.mp4").is_file():
        return f"corner build {n} workprint"
    if not layout.candidate.is_file():
        return f"inspect workprint, then corner build {n} candidate"
    try:
        report = json.loads((layout.checks / "render.json").read_bytes())
        prepared = json.loads((here / "prepared.json").read_bytes())
        if report["direction"] != prepared["direction"] or report["audio"] != prepared["mix"]:
            return f"corner build {n} candidate • previous render predates prep"
        if (not layout.sidecar.is_file() or layout.sidecar.read_text().strip() !=
                f"{report['movie']}  next/candidate.mp4" or report["movie"] != sha256_file(layout.candidate)):
            return f"fix any failed reviews and rerun corner build {n} candidate • stale movie or sidecar"
        proof(root)
    except (ValueError, OSError, KeyError, TypeError, RefusedError):
        return f"corner verify {n} • evidence missing or stale"
    return f"corner evidence {n} --check-audio • review motion and sound, then stop for exact SHA approval"
