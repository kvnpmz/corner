#!/usr/bin/env python3
"""preflight.py: doctor, compile, facts. Print STEP lines and the runtime window.

compile runs only when look.json is missing or older than project.yaml, so a
checked look.json from a test is never overwritten. exit 1 on a failed step.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ("doctor", "compile", "facts")


def die(r):
    print("STEP fail preflight " + r)
    sys.exit(1)


def run(stage, proj):
    r = subprocess.run([sys.executable, str(HERE / (stage + ".py")),
                        "--project", str(proj)],
                       capture_output=True, text=True)
    lines = (r.stdout + r.stderr).strip().splitlines()
    print(lines[-1] if lines else "STEP fail %s no output" % stage)
    return r.returncode


def age(p):
    return p.stat().st_mtime if p.exists() else -1.0


def main(proj: Path) -> int:
    pj, sj, lj = proj / "project.yaml", proj / "story.json", proj / "look.json"
    if not proj.is_dir():
        die("no project dir " + str(proj))
    if not pj.exists() and not lj.exists():
        die("no project.yaml in " + str(proj))
    if run("doctor", proj) != 0:
        die("doctor failed")
    if pj.exists() and age(pj) > age(lj):
        if run("compile", proj) != 0:
            die("compile failed")
    else:
        print("STEP ok compile skipped, look.json is current")
    if not (sj.exists() and lj.exists()):
        die("compile did not write story.json and look.json")
    if run("facts", proj) != 0:
        die("facts failed")
    look = json.loads(lj.read_text())
    story = json.loads(sj.read_text())
    rt = look.get("runtime") or {}
    lo = float(rt.get("min", story.get("min_dur", 55.0)))
    hi = float(rt.get("max", story.get("max_dur", 60.0)))
    dur = float(story.get("dur") or 0)
    name = str(rt.get("name") or story.get("runtime") or "full")
    beats = len(look.get("beats") or [])
    print("STEP ok preflight runtime %s %.0f-%.0f s, est %.1f s, %d beats"
          % (name, lo, hi, dur, beats))
    if not lo <= dur <= hi:
        print("STEP warn preflight est %.1f s is outside %.0f-%.0f s; "
              "edit project.yaml text" % (dur, lo, hi))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--project" not in a:
        print("STEP fail preflight no --project")
        sys.exit(1)
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
