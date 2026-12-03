#!/usr/bin/env python3
"""Regenerate the accepted 42 gate stills with the pinned t93 config.

The t93 worktree (which held `tmp/t93/final42b/*.png`) is gone; only its
sidecar manifest survives, so the stills are rebuilt deterministically from the
same scene + params + GLB + renderer shas.  The frozen gate is then run on the
result to prove this is the accepted configuration (14/14 two_time).

Usage: python tmp/t94/render_still42.py <outdir>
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

PROJ = ROOT / "tmp" / "t94" / "proj"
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
    outdir = (ROOT / "tmp" / "t94" / sys.argv[1]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t94" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    job, _, rows = common.build(PROJ, PARAMS, anchor_u=True)
    rc = shot_samples.render(PROJ, job, rows, outdir, workers=4)
    if rc != 0:
        print("RENDER fail", rc)
        return 1
    shot_samples.write_manifest(rows, outdir, outdir / "samples.json")
    (outdir / "provenance.json").write_text(json.dumps({
        "glb": str(GLB), "glb_sha": sha256(GLB), "glb_bytes": GLB.stat().st_size,
        "params": str(PARAMS), "params_sha": sha256(PARAMS),
        "renderer": str(RENDERER), "renderer_sha": sha256(RENDERER),
        "samples": len(rows),
    }, indent=1))
    print("OK %d -> %s" % (len(rows), outdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
