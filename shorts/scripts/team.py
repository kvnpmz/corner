#!/usr/bin/env python3
"""Start one frozen pilot from one idea.

  team.py --project <abs> --idea "<sentence>" [--runtime test|fast|full] [--dry-run]

Steps: plan (when project.yaml is missing), reset, brief, freeze, board, and
one launch each for w (watchdog), b (words) and c (picture). Prints STEP lines.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIR = Path.home() / ".config/goose/recipes/pair"
BRIEF = HERE / "brief_video.md"
REPO = HERE.parents[1]
FILES = ["project.yaml", "frames", "story.json", "edit", "vo", "out", "subs",
         "run", "seal.json"]


def die(step: str, reason: str) -> None:
    print("STEP fail team %s %s" % (step, reason))
    sys.exit(1)


def py(script: Path) -> list:
    return [sys.executable, str(script)]


def run(step: str, args: list, env=None) -> str:
    r = subprocess.run(args, capture_output=True, text=True, env=env)
    out = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        lines = out.splitlines()
        last = lines[-1] if lines else "no output"
        die(step, last.replace("STEP fail ", ""))
    return out


def parse_id(args: list, key: str) -> str:
    for a in args:
        if a.startswith(key + "="):
            return a.split("=", 1)[1]
    return "?"


def main() -> int:
    a = sys.argv[1:]
    dry = "--dry-run" in a
    runtime = a[a.index("--runtime") + 1] if "--runtime" in a else "fast"
    idea = a[a.index("--idea") + 1] if "--idea" in a else ""
    if "--project" not in a:
        die("args", "no --project")
    if not idea.strip():
        die("args", "no --idea")
    if runtime not in ("test", "fast", "full", "reference"):
        die("args", "runtime %s is not test, fast, full or reference" % runtime)
    proj = Path(a[a.index("--project") + 1]).resolve()
    pilot = proj / "pilot"
    plan = proj / "project.yaml"

    brief = (BRIEF.read_text(encoding="utf-8")
             .replace("{project}", str(proj)).replace("{pilot}", str(pilot)))
    sha = hashlib.sha256(brief.encode("utf-8")).hexdigest()
    words, picture = FILES[0::2], FILES[1::2]
    launch = [
        ("w", ["w", "--cycles", "6", "--stall", "600"]),
        ("b", ["b", "--repo", str(REPO)]),
        ("c", ["c", "--repo", str(REPO)]),
    ]

    if dry:
        if not plan.exists():
            print("DRY plan --idea %s --runtime %s --out %s" % (idea, runtime, plan))
        print("DRY reset %s" % pilot)
        print("DRY freeze sha=%s bytes=%d brief=%s"
              % (sha[:12], len(brief.encode("utf-8")), BRIEF))
        print("DRY board t-b worker=b files=%s" % ",".join(words))
        print("DRY board t-c worker=c files=%s" % ",".join(picture))
        print("DRY board tickets=2 mode=union eval=none")
        for role, extra in launch:
            print("DRY launch role=%s cmd=%s %s %s"
                  % (role, sys.executable, PAIR / "launch.py",
                     " ".join([str(pilot)] + extra)))
        return 0

    if not plan.exists():
        run("plan", py(HERE / "plan.py") +
            ["--idea", idea, "--runtime", runtime, "--out", str(plan)])

    pilot.mkdir(parents=True, exist_ok=True)
    run("reset", py(PAIR / "reset.py") + [str(pilot)])
    (pilot / "brief.md").write_text(brief, encoding="utf-8")
    run("freeze", py(PAIR / "freeze.py") + [str(pilot)])
    frozen = (pilot / "brief.sha").read_text(encoding="utf-8").strip()[:8]
    print("STEP ok team project=%s pilot=%s frozen=%s" % (proj, pilot, frozen))

    run("board", py(PAIR / "board.py") + ["init", str(pilot), "--eval", "none",
                                         "--files"] + FILES)
    print("STEP ok team board tickets=2 mode=union")

    env = dict(os.environ, PAIR_MAX_TURNS="200")
    for role, extra in launch:
        out = run("launch", py(PAIR / "launch.py") + [str(pilot)] + extra, env)
        head = out.splitlines()[-1] if out else ""
        m = re.search(r"pid=(\d+)", head)
        if not m:
            die("launch", "role=%s gave no pid" % role)
        print("STEP ok team launch role=%s pid=%s" % (role, m.group(1)))

    time.sleep(3)
    for role, _ in launch:
        meta = pilot / "meta" / (role + ".json")
        log = pilot / "log" / (role + ".log")
        try:
            pid = int(json.loads(meta.read_text())["pid"])
            os.kill(pid, 0)
        except Exception:
            die("launch", "role=%s died at start; see %s" % (role, log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
