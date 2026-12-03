#!/usr/bin/env python3
"""Regenerate the accepted 42 gate stills from the committed t94 config.

Inputs are the committed t94 baked scene (tmp/t100/proj/scene/blender.json),
the committed params tmp/t93/params_t93.json, the production GLB pinned via
BLENDER_SOLDIER_GLB and the pinned renderer.  Same call shape as t94's
tmp/t94/render_still42.py (build with the gate's own u anchors, then render),
so the output is the accepted still set, regenerated rather than copied.

Usage: python tmp/t100/render_still42.py [outdir-name]
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tmp" / "t87"))
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))

import common  # noqa: E402
import shot_samples  # noqa: E402

PROJ = ROOT / "tmp" / "t100" / "proj"
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"
PARAMS = ROOT / "tmp" / "t93" / "params_t93.json"
RENDERER = ROOT / "shorts" / "scripts" / "blender_render.py"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    outdir = (ROOT / "tmp" / "t100" / (sys.argv[1] if len(sys.argv) > 1
                                       else "still42")).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t100" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    job, _, rows = common.build(PROJ, PARAMS, anchor_u=True)
    if len(rows) != 42:
        print("STILL42 fail expected 42 samples, got %d" % len(rows))
        return 1
    rc = shot_samples.render(PROJ, job, rows, outdir, workers=4)
    if rc != 0:
        print("RENDER fail", rc)
        return 1
    shot_samples.write_manifest(rows, outdir, outdir / "samples.json")
    (outdir / "provenance.json").write_text(json.dumps({
        "glb": str(GLB), "glb_sha": sha256(GLB), "glb_bytes": GLB.stat().st_size,
        "params": str(PARAMS), "params": sha256(PARAMS),
        "renderer": str(RENDERER), "renderer": sha256(RENDERER),
        "scene": str(PROJ / "scene" / "blender.json"),
        "scene_sha": sha256(PROJ / "scene" / "blender.json"),
        "lookHash": json.loads((PROJ / "look.json").read_text())["lookHash"],
        "samples": len(rows),
    }, indent=1))
    print("OK %d -> %s" % (len(rows), outdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
