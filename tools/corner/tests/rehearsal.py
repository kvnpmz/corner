"""Opt-in real wrapper rehearsal. Only create fresh projects below a private /tmp directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib

from four_stars import populate

TOOLS = Path(__file__).resolve().parents[1]
WORKSPACE = TOOLS.parents[1]


def safe(path):
    if path.resolve() != path or any(p.is_symlink() for p in path.rglob("*")):
        raise ValueError(f"refusing linked tree {path}")
    return path


def configure(folder, name):
    root = folder / name
    config = folder / f"{name}.toml"
    text = (TOOLS / "corner.toml").read_text()
    text = text.replace('root = "/workspace/corner"', f'root = "{root}"')
    text = text.replace('/dev/shm/corner-', f'{folder}/{name}-')
    text = text.replace('/workspace/tools/corner/metrics/', f'{folder}/metrics/').replace('/root/', f'{folder}/empty/')
    cfg = tomllib.loads(text)
    if cfg["project"]["root"] != str(root) or any(
            not Path(cfg["limits"][key+"_dir"]).resolve().is_relative_to(folder)
            for key in ("lock", "log", "cache")):
        raise ValueError("check project and job paths")
    with config.open("x") as stream:
        stream.write(text)
    os.environ.update(CORNER_CONFIG=str(config), OPENBLAS_NUM_THREADS="1", TMPDIR=str(folder),
                      XDG_CACHE_HOME=str(folder / f"{name}-cache"), PYTHONDONTWRITEBYTECODE="1",
                      HYPOTHESIS_STORAGE_DIRECTORY=str(folder / f"{name}-hypothesis"),
                      PATH="/workspace/venv/bin:" + os.environ["PATH"])
    return root


def cli(*args):
    while True:
        proc = subprocess.run([TOOLS / "corner", *args, "--json"], text=True, stdout=subprocess.PIPE)
        info = json.loads(proc.stdout)
        print(*info["summary"], sep="\n", flush=True)
        proc.check_returncode()
        if " running " not in info["summary"][0]:
            return info


def fresh(folder, name):
    root = configure(folder, name)
    root.mkdir()
    (root / "films").mkdir()
    for item in ("engine", "library", "kit"):
        shutil.copytree(safe(WORKSPACE / "corner" / item), root / item)
    shutil.copy2(WORKSPACE / "corner/.gitignore", root)
    src = (folder / "control-source" if name in ("original", "legacy-delay")
           else folder / "archive/corner/part17")
    if not src.exists():
        shutil.copytree(safe(WORKSPACE / "archive/corner/part17"), src)
    os.chdir(safe(root))
    ep = root / "next"
    if name in ("original", "legacy-delay"):
        shutil.copytree(safe(src), ep, ignore=shutil.ignore_patterns("checks", "versions", "work"))
        (ep / "checks/night").mkdir(parents=True)
        shutil.copy2(src / "checks/night/options.json", ep / "checks/night")
        (ep / "EPISODE.md").write_text("# Part 17\n")
        if name == "original":
            cli("build", "17", "prep")
        if name == "legacy-delay":
            # Old control. Move the same gap plus all twelve absolute reaction marks.
            delay_line(ep)
            path = ep / "acting.py"
            shifted, count = re.subn(r"\b15(?:25|33|42|49|50|56|57|58|76|77)\b",
                                     lambda m: str(int(m[0]) + 6), path.read_text())
            assert count == 12
            path.write_text(shifted)
            cli("build", "17", "prep")
        return
    cli("fork", "917", "--from", "17", "--dry-run")
    assert not ep.exists()
    if name == "preserved":
        # A session put the previous serial renderer in place before the fork.
        ep.mkdir()
        shutil.copy2(src / "table_render.py", ep / "table_render.py")
    cli("fork", "917", "--from", "17")
    populate(root, short=name == "short")
    cli("build", "917", "voices")
    cli("build", "917", "approve")
    if name == "delay":
        delay_line(ep)
    before = {p:p.read_bytes() for p in ep.iterdir() if p.is_file()}
    cli("fork", "917", "--from", "17")
    assert before == {p:p.read_bytes() for p in ep.iterdir() if p.is_file()}
    cli("build", "917", "prep")


def delay_line(ep):
    if (ep/"voices.json").exists():
        spec = json.loads((ep/"voices.json").read_text())
        spec["lines"]["stop"]["gap"] += 6
        (ep/"voices.json").write_text(json.dumps(spec))
        return
    path = ep / "readings.py"
    text = path.read_text()
    assert text.count(",15,25]") == 1
    path.write_text(text.replace(",15,25]", ",15,31]"))


def rebuild(folder):
    """Replay a local source revision using only recorded files and archived inputs."""
    root = configure(folder, "rebuild")
    source = safe(folder / "full")
    ep = source / "next"
    receipt = json.loads((ep / "direction.json").read_text())
    assert not root.exists() and not (source / ".git").exists()
    assert ep.joinpath("prepared.json").is_file() and not (ep / "checks/release").exists()
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    git = ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false"]
    for args in (["init", "-q"], ["add", ".gitignore", "engine", "kit", "next", "library/cast"],
                 ["-c", "user.name=Fixture", "-c", "user.email=fixture@localhost",
                  "commit", "-qm", "Isolated Four Stars rehearsal"],
                 ["clone", "--no-local", "-q", str(source), str(root)]):
        subprocess.run([*git, *args], cwd=source, env=env, check=True)
    os.chdir(safe(root))
    Path("films").mkdir()
    shutil.copytree(ep / "media", "next/media")
    # No voice cache or check tree is copied. Recover the approved inputs from prep.
    assert not Path("library/vo").exists() and not Path("next/checks").exists()
    for name in receipt["saved"]:
        sha = receipt["inputs"][name]
        dst = root / name
        assert dst.resolve() == dst and dst.is_relative_to(root) and ".git" not in dst.parts
        assert len(sha) == 64 and all(c in "0123456789abcdef" for c in sha)
        data = (ep / "checks/direction-inputs" / sha).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha
        if dst.exists():
            assert dst.read_bytes() == data
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open("xb") as stream:
                stream.write(data)
    cli("build", "917", "prep")
    for name in [*receipt["outputs"], "direction.json", "prepared.json", "audio/mix.wav"]:
        assert (ep / name).read_bytes() == Path("next", name).read_bytes(), name
    print("PASS checkout, restored inputs, exact manifests, receipts, captions and mix", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["original", "short", "full", "delay", "legacy-delay", "rebuild", "preserved"])
    parser.add_argument("--folder", type=Path)
    args = parser.parse_args()
    folder = args.folder or Path(tempfile.mkdtemp(dir="/tmp", prefix="corner-rehearsal-"))
    if (not __debug__ or folder.parent != Path("/tmp") or not folder.name.startswith("corner-")
            or folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077):
        raise ValueError("use a private /tmp/corner-* directory with Python assertions enabled")
    print("Sandbox", folder, flush=True)
    if args.name == "rebuild":
        rebuild(safe(folder))
    else:
        fresh(safe(folder), args.name)
    legacy = args.name in ("original", "legacy-delay")
    cli("verify", "17" if legacy else "917", "--only", "standard,episode")
    if args.name == "short":
        subprocess.run(["python3", "-B", TOOLS / "tests/beat_edit.py"], check=True)
    elif args.name == "preserved":
        old = (folder / "archive/corner/part17/table_render.py").read_bytes()
        assert b"presets.encode(play.render" in old and Path("next/table_render.py").read_bytes() == old
        cli("build", "917", "look")
        report = json.loads(Path("next/work/look/render.json").read_bytes())
        pipeline = report["pipeline"]
        assert pipeline["encodedFrames"] == report["frames"] == 1577
        assert pipeline["meshWorkers"] == pipeline["readbacks"] == 3 and pipeline["nativeBatches"] > 0
        assert Path("next/table_render.py").read_bytes() == old and not Path("next/candidate.mp4").exists()
        print("PASS preserved serial renderer skipped", pipeline)
    else:
        subprocess.run(["sh", "next/run", TOOLS / "tests/windshield.py", "frames",
                        "6" if args.name.endswith("delay") else "0"], check=True)


if __name__ == "__main__":
    main()
