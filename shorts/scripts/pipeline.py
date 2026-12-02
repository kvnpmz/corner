#!/usr/bin/env python3
"""driver: run the stages for one project. --only words|picture|all"""
import json, subprocess, sys, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORDS = ["doctor", "compile", "clauses", "vo", "retime", "facts", "textcheck", "subs", "seal"]
PICTURE = ["doctor", "guard", "propsgate", "frames", "verify", "edit", "export", "check"]


def main() -> int:
    a = sys.argv[1:]
    if "--draft" in a:
        os.environ["DRAFT"] = "true"
    proj = Path(a[a.index("--project") + 1]).resolve()
    only = a[a.index("--only") + 1] if "--only" in a else "all"
    words = list(WORDS)
    story_p = proj / "story.json"
    if story_p.exists():
        try:
            runtime = str(json.loads(story_p.read_text()).get("runtime") or "")
        except Exception:
            runtime = ""
        if runtime == "reference":
            words = [s for s in words if s != "retime"]
    stages = {"words": words, "picture": PICTURE}.get(
        only, ["doctor"] + words + PICTURE[1:])
    if "--stage" in a:
        stages = [a[a.index("--stage") + 1]]
    for s in stages:
        r = subprocess.run([sys.executable, str(HERE / (s + ".py")),
                            "--project", str(proj)], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        print(out[-1] if out else "STEP fail %s no output" % s)
        if r.returncode != 0:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
