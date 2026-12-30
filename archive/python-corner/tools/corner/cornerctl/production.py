"""Required directed wiring and read-only inspection of production receipts."""

import json
from pathlib import Path
import tomllib

from .config import Layout
from .errors import RefusedError
from .util import sha256_file

ENTRY = ["sh", "next/run"]
CHECKER = "/workspace/archive/python-corner/tools/video_check.py"
FILMMAKER, OWNER = "filmmaker", "owner"
REVIEWS = {
    "delivery-encode": ENTRY + ["-m", "presets", "{master}"],
    "direction-verify": ENTRY + ["next/prepare.py", "verify"],
    "direction-candidate": ENTRY + ["next/prepare.py", "candidate", "{master}"],
    "production-gates": ENTRY + ["engine/production.py", "gates"],
    "production-models": ENTRY + ["engine/production.py", "models"],
    "production-screen": ENTRY + ["engine/production.py", "screen", "{master}"],
}


def wiring(layout, episode=None):
    from .fitness import structural
    contract = structural(layout.root, episode if episode is not None else layout.number())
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
    return contract


def file_hash(root, name):
    p = root / name
    if Path(name).is_absolute() or ".." in Path(name).parts or p.resolve() != p or not p.is_file():
        raise ValueError(f"restore {name}")
    return sha256_file(p)


def sources(root):
    """Bind fresh passes to the complete input set, including non-code dependencies."""

    def load(name):
        return json.loads((root / name).read_bytes())

    files = [f"{Layout(root).relative}/direction.json", f"{Layout(root).relative}/prepared.json"]
    result = {name: file_hash(root, name) for name in files}
    receipt, prepared = map(load, files)
    if result[files[0]] != prepared["direction"]:
        raise ValueError("stale direction")
    from .inputs import verify
    verify(root, Layout(root).next, receipt)
    inputs = dict(receipt["inputs"])
    for tree in (f"{Layout(root).relative}/media", f"{Layout(root).relative}/characters", "library/cast", "engine", Layout(root).relative):
        for path in (root / tree).rglob("*"):
            p = path.relative_to(root)
            if not path.is_file() or "__pycache__" in p.parts:
                continue
            if tree == Layout(root).relative and (
                p.suffix not in (".py", ".glsl")
                or {"work", "versions", "release", "checks"}.intersection(p.parts)
            ):
                continue
            if str(p) not in inputs:
                raise ValueError(f"new input {p}, run corner build {Layout(root).number()} prep")
    outputs = {f"{Layout(root).relative}/" + k: v for k, v in receipt["outputs"].items()}
    saved = {f"{Layout(root).relative}/checks/direction-inputs/{inputs[k]}": inputs[k] for k in receipt["saved"]}
    if set(prepared["stems"]) != {"dialogue", "atmosphere", "foley", "music", "premix"}:
        raise ValueError("missing stem receipts")
    audio = {f"{Layout(root).relative}/audio/{k}.wav": v for k, v in dict(prepared["stems"], mix=prepared["mix"]).items()}
    for name, sha in (inputs | outputs | saved | audio).items():
        if file_hash(root, name) != sha:
            raise ValueError(f"{name} changed, run corner build {Layout(root).number()} prep")
    result["checker"] = sha256_file(CHECKER)
    return result


def evidence(root, movie):
    checks = root / f"{Layout(root).relative}/checks"

    def report(name):
        return json.loads((checks / name).read_bytes())

    rows = report("poses/source.json")
    models = report("poses/blender.json")["checks"]
    validation = report("poses/validation.json")
    if (
        not rows
        or len(rows) != len(models)
        or validation["direction"] != file_hash(root, f"{Layout(root).relative}/direction.json")
        or validation["poses"] != len(rows)
        or validation["randomAccess"]["exact"] is not True
        or report("captions.json")["sha256"] != file_hash(root, f"{Layout(root).relative}/candidate.srt")
    ):
        raise ValueError("incomplete Blender evidence")
    names = [
        f"{Layout(root).relative}/checks/" + k
        for k in ("poses/source.json", "poses/blender.json", "poses/validation.json", "captions.json",
                  "clearance.json")
    ]
    clearance = report("clearance.json")
    if clearance["findings"] or clearance["direction"] != validation["direction"]:
        raise ValueError("failed or stale clearance evidence")
    for r, m in zip(rows, models, strict=True):
        name = f"{Layout(root).relative}/checks/poses/" + r["name"]
        if not m["boundsOK"] or r["sha256"] != m["sha256"] or file_hash(root, name) != r["sha256"]:
            raise ValueError(f"bad pose {name}")
    if movie:
        for key in ("checks", "eyes", "matched", "performance", "sightlines", "subtitles", "audio-review"):
            if report(key + ".json")["sha256"] != movie:
                raise ValueError(f"stale {key} report")
            names.append(f"{Layout(root).relative}/checks/{key}.json")
        names += [
            f"{Layout(root).relative}/checks/" + k
            for k in ("candidate-engine.json", "render.json", "pages.json", "workprint-look.jpg")
        ]
        early = f"{Layout(root).relative}/work/early/night"
        early_sha = file_hash(root, f"{early}/workprint.mp4")
        for relative, field in (("render.json", "movie"), ("checks/checks.json", "sha256"),
                                ("checks/audio-review.json", "sha256")):
            name = f"{early}/{relative}"
            if json.loads((root / name).read_bytes())[field] != early_sha:
                raise ValueError(f"stale workprint evidence {name}")
        names += [
            f"{Layout(root).relative}/work/early/night/workprint.mp4",
            f"{Layout(root).relative}/work/early/night/render.json",
            f"{Layout(root).relative}/work/early/night/candidate-engine.json",
            f"{Layout(root).relative}/work/early/night/inputs/engine.json",
            f"{Layout(root).relative}/work/early/night/checks/checks.json",
            f"{Layout(root).relative}/work/early/night/checks/audio-review.json",
            f"{Layout(root).relative}/candidate.sha256",
        ]
        matches = report("matched.json")
        frames = set(matches["edges"]) | set(map(int, matches["frames"]))
        fast = matches["fastest"]
        frames.update(f for f in (fast-1, fast+1) if 0 <= f <= max(matches["edges"]))
        names.extend(f"{Layout(root).relative}/work/detail/full_{f:04}.png" for f in sorted(frames))
        names.extend(
            f"{Layout(root).relative}/checks/" + name for name in ("streams.json", "loudness.txt", "speech.csv", "master.csv")
        )
        board = json.loads((root / f"{Layout(root).relative}/shots.json").read_bytes())
        names.extend(f"{Layout(root).relative}/checks/sequence-{s['id']}.jpg" for s in board["shots"])
        if report("eyes.json")["shots"]:
            names.append(f"{Layout(root).relative}/checks/eye-pairs.png")
        if report("performance.json")["lines"]:
            names.append(f"{Layout(root).relative}/checks/mouths.jpg")
    fingerprints = {name: file_hash(root, name) for name in names}
    fingerprints.update(declared_files(root, "outputs"))
    if (Layout(root).next / "preflight.py").exists():
        for kind in ("normal", "deep"):
            path = f"{Layout(root).relative}/checks/video-{kind}-inputs.json"
            fingerprints[path] = file_hash(root, path)
            for name, value in json.loads((root / path).read_bytes()).items():
                source = root / name
                if (source != source.resolve() or not source.is_file()
                        or sha256_file(source) != value):
                    raise ValueError(f"changed video check input {name}")
    return fingerprints


def declared_files(root, field):
    from .verifycache import _files
    layout = Layout(root)
    rules = tomllib.loads((layout.next / "verify-inputs.toml").read_text())["checks"]
    return {f"{field}/{key}": _files(root, [p.replace("{n}", str(layout.number()))
                                          for p in rule[field]]) for key, rule in rules.items()}


def verification_inputs(root, cfg, steps, *, scene=None):
    """Bind the plan, runtime and probes beyond the direction/mix fingerprint."""
    import importlib.metadata
    import subprocess
    from .durable import environment
    from .verifycache import _files, _gpu, _hash
    from .verifyrun import step_env
    layout = Layout(root)
    env = step_env(cfg)
    try:
        gpu = _gpu(cfg["project"]["venv_python"], env)
    except subprocess.SubprocessError as exc:
        raise ValueError(f"cannot identify verification GPU: {exc}") from exc
    extra = [str(p.relative_to(root)) for p in layout.next.rglob("*")
             if p.is_file() and p.name not in ("EPISODE.md", "candidate.mp4", "candidate.sha256")
             and not {"work", "checks", "release", "versions", "__pycache__"}.intersection(p.parts)]
    extra.extend(name for name in ("kit", "shaders") if (root / name).is_dir())
    extra.extend(p.name for p in root.glob("*.py") if p.name != cfg["project"]["repo_map"])
    runtime = environment()
    runtime["packages"].update({pkg: importlib.metadata.version(pkg) for pkg in ("glcontext", "sortedcontainers")})
    runtime["fonts"] = {p.name: sha256_file(p) for p in Path("/usr/share/fonts/TTF").glob("DejaVu*-Bold.ttf")}
    plan = [[s["group"], s["name"], s["argv"], s["prefix"], s["skip"], s["blocked"]]
            for s in steps if s["name"] != "candidate-sidecar"]
    declared = declared_files(root, "inputs")
    if scene is not None:
        from .scene_reuse import keys
        scene.update(keys(root, plan, runtime, gpu, extra, declared))
    return _hash([plan, runtime, gpu, _files(root, extra), declared])


def receipt(root, full):
    return root / f"{Layout(root).relative}/checks" / ("evidence-index.json" if full else "pre-render.json")


def proof(root, full=True):
    layout = Layout(root)
    try:
        index = json.loads(receipt(root, full).read_bytes())
        wiring(layout)
        movie = file_hash(root, f"{Layout(root).relative}/candidate.mp4") if full else None
        from .scene_reuse import CHECKS
        required = CHECKS.copy()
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
        from .config import load_config
        from .verifyplan import build, GROUPS
        from .ratchet import candidate_record, measure
        n=layout.number()
        cfg=load_config(root)
        cfg['verify']['script_command']=['sh',layout.relative+'/run','{script}']
        plan=build(cfg,root,n,list(GROUPS) if full else ['standard','episode'])
        if any(s["blocked"] for s in plan["steps"]):
            raise ValueError("blocked check in current plan")
        required.update(step['name'] for step in plan['steps'] if not step['skip'])
        if full:
            metrics, failures=measure(*candidate_record(layout,n),n)
            if failures or metrics['sha256']!=movie:
                raise ValueError(f'quality gate failed {failures}')
        if index["episode"] != layout.number() or index["sha256"] != movie:
            raise ValueError("episode or movie SHA changed")
        if index["sources"] != sources(root):
            raise ValueError("production sources changed")
        if index["verification_inputs"] != verification_inputs(root, cfg, plan["steps"]):
            raise ValueError("verification plan, inputs or runtime changed")
        if index["evidence"] != evidence(root, movie):
            raise ValueError("verification evidence changed")
        missing = required - set(index["passed"])
        if missing:
            raise ValueError(f"unverified checks: {sorted(missing)}")
        return index
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        raise RefusedError(
            f"production evidence missing or stale: {exc}",
            next_hint=f"corner verify {layout.number()}" + ("" if full else " --only standard,episode"),
        )


def next_step(root, n):
    """A hint only. Never imports an episode, authorizes a release or changes a file."""
    return upcoming(root, n)[1]


def upcoming(root, n):
    """(who decides, what comes next). None means a command is all it takes. The filmmaker or the owner means a
    planned stop, where Corner waits for somebody's judgment on purpose."""
    layout = Layout(root)
    here = layout.next
    try:
        wiring(layout)
    except (OSError, ValueError, RefusedError) as exc:
        from .recovery import trouble
        broken = trouble(dict(wiring=str(exc), known=True, delivery=None))
        return None, f"corner explain {broken.key} --episode {n} • {str(exc)[:105]}"
    if not (here / "SCRIPT.md").is_file():
        return FILMMAKER, f"write episodes/part{n}/SCRIPT.md, then set actors in cues.json and readings in voices.json"
    options = layout.checks / "night/options.json"
    if not options.is_file():
        return None, f"corner build {n} voices"
    audition = FILMMAKER, f"corner direct {n} takes • audition, set pick and why, then corner build {n} approve"
    if not (here / "approved.json").is_file() or not (here / "take-decisions.json").is_file():
        return audition
    try:
        decisions = json.loads((here / "take-decisions.json").read_bytes())
        lines = json.loads((here / "voices.json").read_bytes())["lines"]
        choices = {k: [row.get("pick"), row.get("why")] for k, row in lines.items()}
        if decisions["options"] != sha256_file(options) or decisions["choices"] != choices:
            return audition
        if not (here / "direction.json").is_file():
            return FILMMAKER, f"finish the scene and mix, then corner prepare {n}"
        sources(root)
    except (ValueError, OSError, KeyError, AttributeError, TypeError, RefusedError):
        return None, f"corner prepare {n} • after any new takes, audition and lock them first"
    if not (here / "staging.py").is_file():
        return FILMMAKER, f'write episodes/part{n}/staging.py with the ready-made stage, corner help "Drawing the scene", then rehearse one shot'
    early = layout.work / "early/night/workprint.mp4"
    if not early.is_file():
        return None, f"corner build {n} workprint"
    if not layout.candidate.is_file():
        return FILMMAKER, f"review the early cut {early.relative_to(root)}, then corner prepare {n} --candidate"
    try:
        report = json.loads((layout.checks / "render.json").read_bytes())
        prepared = json.loads((here / "prepared.json").read_bytes())
        if report["direction"] != prepared["direction"] or report["audio"] != prepared["mix"]:
            return None, f"corner prepare {n} --candidate • the movie is older than the prepared film"
        if (not layout.sidecar.is_file() or layout.sidecar.read_text().strip() !=
                f"{report['movie']}  {layout.relative}/candidate.mp4" or report["movie"] != sha256_file(layout.candidate)):
            return None, f"corner prepare {n} --candidate • the movie has not passed every check, fix what failed first"
        proof(root)
        from . import packet, worth
        missing = dict(packet.problems(layout, n, report["movie"]))
    except (ValueError, OSError, KeyError, TypeError, RefusedError):
        return None, f"corner verify {n} • evidence missing or stale"
    if "packet-stale" in missing:
        return None, f"corner evidence {n} --packet • it writes the review packet for this movie"
    pieces = worth.biggest(here, n, layout.archive, 4) if worth.LABEL in missing.get("card-unfinished", "") else ()
    steps = [text for key, text in (
        ("notes-missing", f"watch {layout.relative}/candidate.mp4 and write what you saw and heard under its heading "
                          f"in {layout.relative}/checks/{packet.NOTES}"),
        ("card-unfinished", f"finish {layout.relative}/EPISODE.md" + (
            f" ({worth.LABEL} could name {', '.join(pieces)})" if pieces else ""))) if key in missing]
    gate = f"corner gate {n} --sha {report['movie']}"
    if steps:
        return FILMMAKER, ", ".join([*steps, f"then {gate}"])
    return OWNER, f"{gate} • then show the owner the movie and wait"
