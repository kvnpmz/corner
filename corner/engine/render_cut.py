"""Shared production entry point for directed movies and beat previews."""
from cornerctl.slot_guard import current
from cornerctl.errors import CornerError
from cornerctl.repository import committed
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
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
    if not full:
        # main already ran direction-ready under this slot's lock. A valid
        # pre-render record leaves no other live steps here.
        from cornerctl.production import proof
        try:
            proof(root, False)
        except CornerError:
            pass
        else:
            print("PASS reuse pre-render checks", flush=True)
            clearance()
            return
    episode = re.match(r"^# Part ([1-9][0-9]*)\b", (HERE/"EPISODE.md").read_text())[1]
    env.pop("CORNER_JOB_LOG", None)
    groups = "all" if full else "standard,episode"
    print("Verifying", groups, flush=True)
    result = subprocess.run([sys.executable, "-B", "-P", "-m", "cornerctl.verifyrun",
                             "--project", root, "--episode", episode, "--groups", groups,
                             *(["--candidate-build"] if full else [])], env=env)
    if result.returncode:
        raise ValueError(f"review failed, fix the finding and resume the build for Part {episode}")
    clearance()


def current_render(dest, path, mode, source, engine, frames):
    """A completed encode can outlive an interrupted review or missing sidecar."""
    try:
        report = directed.read(dest / "render.json")
        movie.check_pipeline(report["pipeline"], frames)
        return (report["mode"] == mode and report["frames"] == frames
                and (mode != "workprint" or directed.read(dest / "inputs/engine.json") == engine)
                and report["direction"] == source["direction"] and report["audio"] == source["mix"]
                and report["engine"] == engine == directed.read(dest / "candidate-engine.json")
                and report["preset"] == presets.preset(mode) and report["movie"] == sound.digest(path))
    except (OSError, ValueError, TypeError, KeyError):
        return False


def checked_preview(dest, path):
    try:
        sha = sound.digest(path)
        checks = directed.read(dest / "checks/checks.json")
        return (checks["status"] == "pass" and checks["full_decode"] == "pass"
                and checks["sha256"] == sha == directed.read(dest / "checks/audio-review.json")["sha256"]
                == directed.read(dest / "render.json")["movie"])
    except (OSError, ValueError, TypeError, KeyError):
        return False


def review(mode, dest, path):
    if mode == "candidate":
        verification(full=True)
    elif not checked_preview(dest, path):
        subprocess.run(["sh", HERE / "run", "engine/check.py", HERE, path,
                        *(["--draft"] if mode == "workprint" else []), "--dest", dest / "checks"], check=True)
        subprocess.run(["sh", HERE / "run", "engine/production.py", "listen", path], check=True)


def preserve(path):
    sha = sound.digest(path)
    target = HERE/"versions"/f"{sha}.mp4"
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.NamedTemporaryFile(dir=target.parent) as temp:
            with path.open("rb") as src:
                shutil.copyfileobj(src, temp)
            temp.flush()
            if sound.digest(temp.name) != sha:
                raise ValueError("movie changed while archiving")
            os.link(temp.name, target)
    if target.is_symlink() or sound.digest(target) != sha:
        raise ValueError("iteration archive conflict")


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
    engine = hashes()
    if current_render(dest, path, mode, source, engine, play.N):
        print("PASS reuse", mode, path, flush=True)
        return review(mode, dest, path)
    if mode == "candidate" and path.exists():
        preserve(path)
    elif mode != "candidate" and (path.exists() or (dest / "inputs").exists()):
        dest.rename(dest.with_name(f"{dest.name}-previous-{time.time_ns()}"))
    dest.mkdir(parents=True, exist_ok=True)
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

    review(mode, dest, path)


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
            if not checked_preview(EARLY, EARLY / "workprint.mp4") or not (EARLY / "inputs/engine.json").is_file():
                raise ValueError("preserve and review a workprint before rendering the candidate")
            committed(Path.cwd(), int(HERE.name[4:]))
        verification()
        writable()
        render(mode)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (CornerError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL movie: {exc}")
