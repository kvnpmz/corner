"""Shared production entry point for directed movies and beat previews."""
from cornerctl.slot_guard import current
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import time

import directed
import movie
import presets
import sound

HERE = current()
ENGINE = Path("engine")


def writable():
    if (HERE/"checks/release/state.json").exists():
        raise ValueError("release already started")
    heading = (HERE / "EPISODE.md").read_text().splitlines()[0]
    match = re.match(r"^# Part ([1-9][0-9]*)\b", heading)
    if not match or HERE != current() or HERE.name != "part" + match[1]:
        raise ValueError("use the active directed episode card")
    if ((Path("films") / f"part{match[1]}.mp4").exists()
            or (Path("../archive/corner") / f"part{match[1]}").exists()):
        raise ValueError("episode already released")
    if any((HERE / folder / "release/approval.json").exists() for folder in ("checks", ".")):
        raise ValueError("episode already approved")


def hashes():
    return {str(p.relative_to(ENGINE)): sound.digest(directed.local(p))
            for p in sorted(ENGINE.rglob("*")) if p.is_file()
            and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def capture(root, engine):
    root.mkdir()
    for path in HERE.iterdir():
        if path.is_file():
            shutil.copy2(path, root)
    for name in ("characters", "media", "audio"):
        if (HERE / name).is_dir():
            shutil.copytree(HERE / name, root / name)
    for name in set(directed.inputs()) | set(directed.read(HERE / directed.RECEIPT)["inputs"]):
        if Path(name).is_relative_to(ENGINE):
            continue
        path = Path(name)
        target = root / path.relative_to(HERE) if path.is_relative_to(HERE) else root / "external" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(path, target)
    shutil.copytree(ENGINE, root / "engine")
    sound.dump(root / "engine.json", engine)


def clearance():
    """Repeat the clearance headline when the gates that wrote it saw this direction."""
    try:
        report = directed.read(HERE / "checks/clearance.json")
        direction = directed.digest((HERE / directed.RECEIPT).read_bytes())
    except (OSError, ValueError):
        return
    if not isinstance(report, dict) or report.get("direction") != direction:
        return
    if report.get("findings"):
        count = len(report["findings"])
        raise ValueError(f"clearance found {count} problem{'s' if count > 1 else ''}, see checks/clearance.json")
    print("PASS clearance", report.get("headline"), flush=True)


def verification(full=False):
    """Share the parent job lock. A nested corner verify job would deadlock."""
    env = dict(os.environ, PYTHONPATH=str(Path.cwd().parent / "tools/corner"))
    root = Path.cwd()
    episode = re.match(r"^# Part ([1-9][0-9]*)\b", (HERE/"EPISODE.md").read_text())[1]
    if not full:
        check = "from pathlib import Path; from cornerctl.slot_guard import current; current(); from cornerctl.production import proof; proof(Path.cwd(),False)"
        if not subprocess.run([sys.executable, "-B", "-P", "-c", check], env=env,
                              stderr=subprocess.DEVNULL).returncode:
            print("PASS current forced pre-render checks", flush=True)
            clearance()
            return
    env.pop("CORNER_JOB_LOG", None)
    groups = "all" if full else "standard,episode"
    print("Running fresh verification", groups, flush=True)
    result = subprocess.run([sys.executable, "-B", "-P", "-m", "cornerctl.verifyrun",
                             "--project", root, "--episode", episode, "--groups", groups,
                             *(["--candidate-build"] if full else [])], env=env)
    if result.returncode:
        raise ValueError(f"review failed, run corner verify {episode} --only {groups}")
    clearance()


def render(mode):
    import play
    source = directed.binding()
    play.data()
    draft = mode == "workprint"
    width, samples = (360, 0) if draft else (720, 4)
    dest, path = {
        "workprint": (HERE / "work/early/night", HERE / "work/early/night/workprint.mp4"),
        "look": (HERE / "work/look", HERE / "work/look/night.mp4"),
        "candidate": (HERE / "checks", HERE / "candidate.mp4"),
    }[mode]
    if mode != "candidate" and path.exists():
        raise ValueError(f"preserve the existing {path}")
    if draft and (dest / "inputs").exists():
        # An interrupted capture without a movie must not block a retry.
        dest.rename(dest.with_name(f"incomplete-{time.time_ns()}"))
    dest.mkdir(parents=True, exist_ok=True)
    engine = hashes()
    if draft:
        capture(dest / "inputs", engine)
    start = time.monotonic()
    mix = HERE / "audio/mix.wav"
    scope, pipeline = movie.encode(play, path, width, samples, 0, play.N, mix, mode=mode, production=True)
    movie.check_pipeline(pipeline, play.N)
    directed.prepared()
    if hashes() != engine or directed.binding() != source:
        raise ValueError("inputs changed during rendering, rerun prep")
    if mode == "candidate":
        presets.delivery(path)
    sound.dump(dest / "candidate-engine.json", engine)
    sound.dump(dest / "render.json", dict(
        movie=sound.digest(path), width=width, internalWidth=width, height=width * 16 // 9,
        direction=source["direction"], frames=play.N, msaa=samples, mode=mode,
        preset=presets.preset(mode), gpu=scope.ctx.info["GL_RENDERER"], mapTaps=scope.taps,
        seconds=time.monotonic() - start, engine=engine, audio=sound.digest(mix), pipeline=pipeline))
    print("PASS", mode, path, play.N, flush=True)

    if mode == "candidate":
        # Full verification runs engine/check once, then screening and listening.
        # Publish the SHA only after those pass and before the read-only preflight.
        verification(full=True)
    else:
        subprocess.run(["sh", HERE / "run", "engine/check.py", HERE, path,
                        *(["--draft"] if draft else []), "--dest", dest / "checks"], check=True)
        subprocess.run(["sh", HERE / "run", "engine/production.py", "listen", path], check=True)


def main(mode, *args):
    if mode not in ("beat", "workprint", "look", "candidate") or len(args) != int(mode == "beat"):
        raise ValueError("use workprint, look, candidate or beat ID")
    for module in (directed, movie, presets, sound):
        if Path(module.__file__).resolve().parent != Path.cwd() / ENGINE:
            raise ValueError(f"restore live engine import for {module.__name__}")
    writable()
    # Preserve the inherited storage, roster and episode-specific setup checks.
    # The wrapper never selects or performs a movie encode for this command.
    subprocess.run(["bash", HERE / "build.sh", "movie-setup"], check=True)
    if mode == "beat":
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9-]*", args[0]):
            raise ValueError("choose a cue or shot ID")
        if subprocess.run(["sh", HERE / "run", HERE / "prepare.py", "ready"],
                          stderr=subprocess.DEVNULL).returncode:
            subprocess.run(["bash", HERE / "build.sh", "prep"], check=True)
    writable()
    directed.main("ready")
    if mode == "beat":
        directed.main("preview", args[0])
    else:
        if mode == "candidate":
            from screening import EARLY
            if not all((EARLY / name).is_file() for name in (
                    "workprint.mp4", "checks/checks.json", "checks/audio-review.json")):
                raise ValueError("preserve and review a workprint before rendering the candidate")
            # Preserve the previous encode on every iteration. Never rely on the user to copy it.
            path = HERE/"candidate.mp4"
            if path.exists():
                sha = sound.digest(path)
                target = HERE/"versions"/f"{sha}.mp4"
                target.parent.mkdir(exist_ok=True)
                if not target.exists():
                    shutil.copyfile(path, target)
                if sound.digest(target) != sha:
                    raise ValueError("iteration archive conflict")
        verification()
        writable()
        directed.main("ready")
        render(mode)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL movie: {exc}")
