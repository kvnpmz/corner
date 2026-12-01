#!/usr/bin/env python3
"""Lock the words half. Hash every file agent a owns -> seal.json.

Agent b runs guard.py before and after its work. If any of these files change,
b stops, so b can never build a video on words that no longer match.
"""
import hashlib
import json
import sys
from pathlib import Path

OWNED = ["project.yaml", "story.json", "look.json", "facts.json",
         "subs/subs.ass", "subs/subs.srt", "vo/vo.json"]


def die(r):
    print("STEP fail seal " + r)
    sys.exit(1)


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main(proj: Path) -> int:
    if not (proj / "story.json").exists():
        die("no story.json")
    if not (proj / "vo" / "vo.json").exists():
        die("no vo/vo.json")
    files = {}
    for rel in OWNED:
        p = proj / rel
        if p.exists():
            files[rel] = digest(p)
    for wav in sorted((proj / "vo").glob("*.wav")):
        files["vo/" + wav.name] = digest(wav)
    if "project.yaml" not in files:
        die("no project.yaml")
    (proj / "seal.json").write_text(json.dumps(
        {"files": files, "count": len(files)}, indent=1))
    print("STEP ok seal %d files" % len(files))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
