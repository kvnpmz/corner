#!/usr/bin/env python3
"""Render all 42 gate samples with the t83/t84 base merge + shot keys.

Usage: python tmp/t87/render42.py <params.json> <outdir>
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
    outdir = (ROOT / "tmp" / "t87" / sys.argv[2]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))
    import common
    import shot_samples
    import blender_render

    job, _, rows = common.build(PROJ, params, anchor_u=True)
    rc = shot_samples.render(PROJ, job, rows, outdir, workers=6)
    if rc != 0:
        print("RENDER fail", rc)
        return 1
    shot_samples.write_manifest(rows, outdir, outdir / "samples.json")
    print("OK 42 ->", outdir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
