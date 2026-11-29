#!/usr/bin/env python3
"""Check the seal written by seal.py. Exit 1 means the words moved after locking.

Agent b runs this first and check.py runs it again at the end, so a late edit by
either side is caught.
"""
import hashlib
import json
import sys
from pathlib import Path


def die(r):
    print("STEP fail guard " + r)
    sys.exit(1)


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main(proj: Path) -> int:
    sp = proj / "seal.json"
    if not sp.exists():
        die("no seal.json; run --only words first")
    seal = json.loads(sp.read_text()).get("files") or {}
    if not seal:
        die("seal.json is empty")
    bad = []
    for rel, want in seal.items():
        p = proj / rel
        if not p.exists():
            bad.append(rel + " is gone")
        elif digest(p) != want:
            bad.append(rel + " changed after the seal")
    if bad:
        print("STEP fail guard " + "; ".join(bad[:3]))
        return 1
    print("STEP ok guard %d files match the seal" % len(seal))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
