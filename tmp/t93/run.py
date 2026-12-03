#!/usr/bin/env python3
"""Render gate samples for a params file into tmp/t93/<outdir> (worktree-local).

Usage: python tmp/t93/run.py <params.json> <outdir> [shots] [workers]
Pins the production soldier GLB and records its sha in the outdir.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tmp" / "t87"))
PROJ = ROOT / "tmp" / "t82" / "proj"
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    params = Path(sys.argv[1]).resolve()
    outdir = (ROOT / "tmp" / "t93" / sys.argv[2]).resolve()
    want = set((sys.argv[3] if len(sys.argv) > 3 else "").split(",")) - {""}
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    outdir.mkdir(parents=True, exist_ok=True)
    if not GLB.exists():
        raise SystemExit("missing production GLB: %s" % GLB)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t93" / "bpy"))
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
    (outdir / "provenance.json").write_text(json.dumps({
        "glb": str(GLB), "glb_sha": sha256(GLB),
        "glb_bytes": GLB.stat().st_size,
        "params": str(params), "params_sha": sha256(params),
        "renderer": str(ROOT / "shorts" / "scripts" / "blender_render.py"),
        "renderer_sha": sha256(ROOT / "shorts" / "scripts" / "blender_render.py"),
        "samples": len(rows),
    }, indent=1), encoding="utf-8")
    print("OK %d -> %s" % (len(rows), outdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
