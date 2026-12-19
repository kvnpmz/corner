"""Shared production entry point for directed movies and beat previews."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import directed
import movie
import presets
import sound

HERE = Path("next")
ENGINE = Path("engine")


def writable():
    heading = (HERE / "EPISODE.md").read_text().splitlines()[0]
    match = re.match(r"^# Part ([1-9][0-9]*)\b", heading)
    if not match or int(match[1]) < 18:
        raise ValueError("use the active directed episode card")
    if (Path("films") / f"part{match[1]}.mp4").exists():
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
    for name in directed.inputs():
        path = Path(name)
        target = root / path.relative_to(HERE) if path.is_relative_to(HERE) else root / "external" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(path, target)
    shutil.copytree(ENGINE, root / "engine")
    sound.dump(root / "engine.json", engine)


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

    checks = dest if mode == "candidate" else dest / "checks"
    subprocess.run(["sh", "next/run", "engine/check.py", "next", path,
                    *(["--draft"] if draft else []), "--dest", checks], check=True)
    subprocess.run(["sh", "next/run", "next/listen.py", path], check=True)
    if mode == "candidate":
        writable()
        directed.main("candidate")
        sidecar = HERE / "candidate.sha256"
        directed.publish(HERE, {sidecar.name: subprocess.check_output(["sha256sum", path])})
        subprocess.run(["sha256sum", "-c", sidecar], check=True)


def main(mode, *args):
    if mode not in ("beat", "workprint", "look", "candidate") or len(args) != int(mode == "beat"):
        raise ValueError("use workprint, look, candidate or beat ID")
    for module in (directed, movie, presets, sound):
        if Path(module.__file__).resolve().parent != Path.cwd() / ENGINE:
            raise ValueError(f"restore live engine import for {module.__name__}")
    writable()
    # Preserve the inherited storage, roster and episode-specific setup checks.
    # The wrapper never selects or performs a movie encode for this command.
    subprocess.run(["bash", "next/build.sh", "movie-setup"], check=True)
    if mode == "beat":
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9-]*", args[0]):
            raise ValueError("choose a cue or shot ID")
        if subprocess.run(["sh", "next/run", "next/prepare.py", "ready"],
                          stderr=subprocess.DEVNULL).returncode:
            subprocess.run(["bash", "next/build.sh", "prep"], check=True)
    writable()
    directed.main("ready")
    if mode == "beat":
        directed.main("preview", args[0])
    else:
        render(mode)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL movie: {exc}")
