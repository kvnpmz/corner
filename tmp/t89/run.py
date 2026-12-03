#!/usr/bin/env python3
"""Render a subset of the 42 gate samples from a params file (worktree-local).

Usage: python tmp/t89/run.py <params.json> <outdir> [shots] [workers]
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tmp" / "t87"))
PROJ = ROOT / "tmp" / "t82" / "proj"


def main():
    params = Path(sys.argv[1]).resolve()
    outdir = (ROOT / "tmp" / "t89" / sys.argv[2]).resolve()
    want = set((sys.argv[3] if len(sys.argv) > 3 else "").split(",")) - {""}
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t89" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    import common
    import shot_samples

    job, _, rows = common.build(PROJ, params, anchor_u=True)
    if want:
        rows = [r for r in rows if r["shot"] in want]
    rc = shot_samples.render(PROJ, job, rows, outdir, workers=workers)
    if rc != 0:
        print("RENDER fail", rc)
        return 1
    shot_samples.write_manifest(rows, outdir, outdir / "samples.json")
    print("OK %d -> %s" % (len(rows), outdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
