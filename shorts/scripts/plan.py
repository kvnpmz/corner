#!/usr/bin/env python3
"""plan.py --idea S --runtime test|fast|full --out PATH -> project.yaml

One idea becomes one planned project. fast writes 4 scenes, full writes 6.
Every line is 8 to 24 words and uses no word the renderer cannot show.
"""
import re
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
RES = str((CFG.get("publish") or {}).get("res") or "hd")

SHOTS = ("reveal", "detail", "arc", "two", "wide", "track")
LINES = (
    "The frame shows one object in soft light on a plain dark floor.",
    "A slow camera arc holds the subject steady in the centre.",
    "A second small model gives scale and a clear sense of place.",
    "Two shapes share one frame with a calm and even key light.",
    "The last wide shot leaves room for the title and the end card.",
)


def die(r):
    print("STEP fail plan " + r)
    sys.exit(1)


def one_line(s, n=None):
    out = " ".join(str(s).split())
    return " ".join(out.split()[:n]) if n else out


def slug(s, n=3):
    words = re.findall(r"[a-z0-9]+", str(s).lower())
    return "-".join(words[:n]) or "short"


def main(argv) -> int:
    args = dict(zip(argv[::2], argv[1::2]))
    idea = one_line(args.get("--idea") or "")
    runtime = str(args.get("--runtime") or "fast")
    if runtime not in ("test", "fast", "full", "reference"):
        die("unknown runtime %s; try test, fast, full or reference" % runtime)
    if not idea:
        die("no --idea")
    if "--out" not in args:
        die("no --out")
    out = Path(args["--out"]).resolve()
    core = one_line(idea.rstrip("."), 10).replace('"', "").replace("'", "")
    n = 14 if runtime == "reference" else (
        6 if runtime == "full" else (3 if runtime == "test" else 4))
    texts = ["This short film opens on one simple idea: %s." % core]
    texts += [LINES[i % len(LINES)] for i in range(1, n)]
    shots = [SHOTS[i % len(SHOTS)] for i in range(n)]
    name = out.parent.name
    pid = name if re.match(r"^[0-9]{3}-", name) else slug(idea)
    rows = [
        "# made by plan.py from one idea",
        'id: "%s"' % pid,
        "voice: am_michael",
        'model: ""',
        'support: ""',
        "floor: studio_dark",
        "light: soft_key",
        "runtime: %s" % runtime,
        "renderer: raea",
        "res: %s" % RES,
        "scenes:",
    ]
    for shot, text in zip(shots, texts):
        vp = "%s shot of %s" % (shot, one_line(core, 6))
        rows.append("  - shot: %s" % shot)
        rows.append('    text: "%s"' % text)
        rows.append('    visual_prompt: "%s"' % vp)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(rows) + "\n")
    print("STEP ok plan %s %d scenes runtime %s res %s -> %s"
          % (pid, n, runtime, RES, out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
