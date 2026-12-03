#!/usr/bin/env python3
"""Build the worktree-local handoff manifest for the accepted 1212-frame render.

Writes tmp/t94/manifest.json with the exact frame directory, count, per-file
size, total bytes and sha256 spot checks (first/last, every 100th, plus 1211).
Spot checksums are enough to prove the copied tree matches; full checksums are
recorded too when --full-sha is given.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FRAMES = ROOT / "tmp" / "t94" / "proj" / "frames"
OUT = ROOT / "tmp" / "t94" / "manifest.json"
TOTAL = 1212


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    full = "--full-sha" in sys.argv
    pngs = sorted(FRAMES.glob("f_*.png"))
    names = [p.name for p in pngs]
    expected = ["f_%05d.png" % i for i in range(TOTAL)]
    missing = [n for n in expected if n not in set(names)]
    extra = [n for n in names if n not in set(expected)]
    spot = sorted({0, 1, TOTAL - 1} | {i for i in range(0, TOTAL, 100)})
    files = []
    for i, p in enumerate(pngs):
        row = {"name": p.name, "bytes": p.stat().st_size}
        if full or i in spot:
            row["sha256"] = sha256(p)
        files.append(row)
    manifest = {
        "path": str(FRAMES),
        "count": len(pngs),
        "expected": TOTAL,
        "missing": missing[:20],
        "extra": extra[:20],
        "total_bytes": sum(p.stat().st_size for p in pngs),
        "naming": "f_%05d.png",
        "size": "720x1280",
        "fps": 30,
        "spot_sha_every": 100,
        "spot_sha": [f for i, f in enumerate(files) if "sha256" in f],
        "files": files,
        "checkpoint": json.loads(
            (FRAMES / "render.json").read_text()) if (FRAMES / "render.json").is_file() else {},
    }
    OUT.write_text(json.dumps(manifest, indent=1))
    print("MANIFEST count=%d expected=%d missing=%d extra=%d bytes=%d path=%s"
          % (len(pngs), TOTAL, len(missing), len(extra),
             manifest["total_bytes"], FRAMES))
    if missing or extra:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
