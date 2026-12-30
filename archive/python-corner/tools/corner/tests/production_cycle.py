"""Opt-in real production benchmark on a private copy of a directed-v1 archive.

Run with the workspace Python and an archived episode number. Never approve,
publish, modify the archive, or use live production locks.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from common import TOOLS
from cornerctl.repository import source

WORKSPACE = TOOLS.parents[1]


def transcriber(module):
    """The lines of today's sound module that ask the speech model. An archived one asks an earlier model."""
    wanted = {"hearer", "listener", "hear"}
    names = lambda node: {node.name} if isinstance(node, ast.FunctionDef) else {
        x.id for x in getattr(node, "targets", ()) if isinstance(x, ast.Name)}
    parts = {name: ast.get_source_segment(module, node) for node in ast.parse(module).body for name in names(node) & wanted}
    if parts.keys() != wanted:
        raise ValueError("engine/sound.py no longer has " + ", ".join(sorted(wanted - parts.keys())))
    return "".join("\n\n" + part + "\n" for part in parts.values())


def rehearse(folder, n, rebuilt=None, *, current_sound=False):
    root = folder / "corner"
    base = root / f"episodes/part{n}"
    archive = WORKSPACE / f"archive/corner/part{n}"
    if not (archive / "contract.toml").is_file() or archive.resolve() != archive:
        raise ValueError("choose a directed-v1 archive")
    tool = folder / "tools/corner"
    shutil.copytree(TOOLS, tool, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("video_check.py", "video_check.requirements.txt"):
        shutil.copy2(TOOLS.parent/name, tool.parent/name)
    for name in ("engine", "kit", "library"):
        shutil.copytree(WORKSPACE/"corner"/name, root/name, ignore=shutil.ignore_patterns("__pycache__"))
    if (WORKSPACE/"corner/audio/music").is_dir():
        shutil.copytree(WORKSPACE/"corner/audio/music", root/"audio/music")
    (root/"films").mkdir()
    shutil.copy2(WORKSPACE/"corner/.gitignore", root)
    shutil.copytree(archive, base, ignore=shutil.ignore_patterns(
        "checks", "work", "versions", "audio", "candidate.sha256", "__pycache__"))
    shutil.copytree(archive/"checks/night", base/"checks/night")
    (base/"EPISODE.md").write_text(f"# Part {n}\n")
    for path in rebuilt.iterdir() if rebuilt else ():
        shutil.copy2(path, base)
    config = tool/"corner.toml"
    config.write_text(config.read_text().replace("/workspace/archive/python-corner/corner", str(root))
                      .replace("/workspace/archive/python-corner/tools/corner", str(tool))
                      .replace("/dev/shm/corner-", str(folder/"corner-")))
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(CORNER_CONFIG=str(config), OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    approval = json.loads((WORKSPACE/f"corner/films/part{n}.checks.json").read_bytes())["approval"]
    commit = source(WORKSPACE/"corner", approval["commit"])
    trim = subprocess.run(["git", "show", commit + ":corner/engine/sound.py"],
                          cwd=WORKSPACE, env=env, check=True, capture_output=True).stdout
    if hashlib.sha256(trim).hexdigest() != json.loads((base/"direction.json").read_bytes())["inputs"]["engine/sound.py"]:
        raise ValueError("archive and source trim module disagree")
    if not current_sound:
        module = root/"engine/sound.py"
        module.write_text(trim.decode() + transcriber(module.read_text()))
    for args in (["init","-q"], ["config","user.name","Rehearsal"], ["config","user.email","test@localhost"],
                 ["add","tools","corner/.gitignore","corner/engine","corner/kit","corner/library"],
                 ["commit","-qm","Private rehearsal"]):
        subprocess.run(["git", *args], cwd=folder, env=env, check=True)

    def run(name, *args):
        start = time.monotonic()
        while True:
            proc = subprocess.run([tool/"corner", name, str(n), *args, "--json"], cwd=root,
                                  text=True, capture_output=True, env=env)
            if not proc.stdout:
                raise RuntimeError(proc.stderr)
            info = json.loads(proc.stdout)
            print(*info["summary"], sep="\n", flush=True)
            if proc.returncode == 5 and info.get("result") == "running":
                continue
            if proc.returncode:
                if info.get("log"):
                    print(Path(info["log"]).read_text()[-2000:])
                proc.check_returncode()
            if " is running" not in info["summary"][0]:
                break
        print(f"{name} {' '.join(args)} elapsed {time.monotonic()-start:.2f}s", flush=True)
        return info

    run("prepare")
    run("build", "workprint")
    run("build", "candidate")
    outputs = [base/"candidate.mp4", base/"candidate.sha256", base/"checks/evidence-index.json"]
    def identity():
        return [(p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in outputs]
    before = identity()
    run("prepare", "--candidate")
    verify = run("verify")["verify"]
    if before != identity() or verify["reused"] != verify["passed"] - 2:
        raise RuntimeError("unchanged production outputs were rewritten or lost verified checks")
    print("PASS unchanged movie, sidecar and verification record", before[0][1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=int)
    parser.add_argument("--with", dest="rebuilt", type=Path, metavar="FOLDER",
                        help="lay this folder's files over the episode first, to rehearse a rebuilt version of it")
    parser.add_argument("--current-sound", action="store_true",
                        help="exercise the current sound implementation instead of restoring the archived trim module")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="corner-cycle-", dir="/var/tmp") as tmp:
        rehearse(Path(tmp), args.episode, args.rebuilt, current_sound=args.current_sound)
