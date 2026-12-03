#!/usr/bin/env python3
"""Bake the accepted t93 gate config (base + per-shot params) into a render job.

The 42-still gate anchored the per-shot camera keys at the gate's own sample
times ("u").  A normal full render has no gate rows, so the same params must be
baked here with the identical anchors; otherwise the frame path and the still
path interpolate differently and parity would be impossible by construction.

Outputs (all worktree-local, under tmp/t94):
  proj/scene/blender.json  baked job (pristine base -> base merge -> params)
  proj/look.json           lookHash over baked scene + params/GLB/renderer shas
  proj/project.yaml        renderer: blender
  proj/reference.json      analysis path rewritten to this worktree
  provenance.json          pinned shas and sample times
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
RENDERER = ROOT / "shorts" / "scripts" / "blender_render.py"
PARAMS = ROOT / "tmp" / "t93" / "params_t93.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if not GLB.is_file():
        raise SystemExit("missing production GLB: %s" % GLB)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    # Restore the pristine base scene before baking, so re-running is stable.
    (PROJ / "scene" / "blender.json").write_text(
        (ROOT / "tmp" / "t94" / "base_scene.json").read_text())
    job, params, rows = common.build(PROJ, PARAMS, anchor_u=True)

    ref = json.loads((PROJ / "reference.json").read_text())
    ref["analysis"] = str(PROJ / "analysis")
    (PROJ / "reference.json").write_text(json.dumps(ref, indent=1))

    fmt = job.get("format") or {}
    scene_sha = hashlib.sha256(json.dumps(job, sort_keys=True).encode()).hexdigest()
    look_hash = "t94-" + hashlib.sha256(
        ("%s|%s|%s|%s" % (scene_sha, sha256(PARAMS), sha256(GLB),
                          sha256(RENDERER))).encode()).hexdigest()[:24]
    (PROJ / "scene" / "blender.json").write_text(json.dumps(job, indent=1))
    (PROJ / "look.json").write_text(json.dumps({
        "lookHash": look_hash,
        "format": {"width": int(fmt.get("width") or 720),
                   "height": int(fmt.get("height") or 1280),
                   "fps": int(fmt.get("fps") or 30),
                   "dur": float(fmt.get("dur") or 40.4)},
        "beats": [{"t0": float(s.get("t0") or 0),
                   "t1": float(s.get("t1") or 0)} for s in job["scenes"]],
    }, indent=1))
    (PROJ / "project.yaml").write_text("renderer: blender\n")
    prov = {
        "lookHash": look_hash,
        "scene_sha256": scene_sha,
        "params": str(PARAMS), "params_sha256": sha256(PARAMS),
        "glb": str(GLB), "glb_sha256": sha256(GLB),
        "glb_bytes": GLB.stat().st_size,
        "renderer": str(RENDERER), "renderer_sha256": sha256(RENDERER),
        "samples": [{"shot": r["shot"], "tag": r["tag"], "t": r["time"]}
                    for r in rows],
        "frames": int(round(float(fmt.get("dur") or 0) * int(fmt.get("fps") or 30))),
    }
    (ROOT / "tmp" / "t94" / "provenance.json").write_text(json.dumps(prov, indent=1))
    print("lookHash", look_hash)
    print("params", prov["params_sha256"])
    print("glb   ", prov["glb_sha256"], prov["glb_bytes"])
    print("renderer", prov["renderer_sha256"])
    print("frames", prov["frames"], "samples", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
