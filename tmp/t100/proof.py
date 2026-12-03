#!/usr/bin/env python3
"""t100 checkpoint/resume proof on a 24-frame slice of the real t94 job.

Usage:
  python tmp/t100/proof.py run 24      # render the slice (interruptible)
  python tmp/t100/proof.py status
  python tmp/t100/proof.py check       # resume_done() count
  python tmp/t100/proof.py tamper      # corrupt checkpoint glb sha256
  python tmp/t100/proof.py restore <sha>
  python tmp/t100/proof.py pixelhash   # decoded-pixel sha of f_00000.png
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))

import blender_render  # noqa: E402

PROJ = ROOT / "tmp" / "t100" / "proj"
PROOF = (ROOT / "tmp" / "t100" / os.environ.get("T100_PROOF", "proof") /
         "proj").resolve()
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"
JOB = json.loads((PROJ / "scene" / "blender.json").read_text())
LOOK = "t100-proof"


def status() -> int:
    cp_p = PROOF / "frames" / "render.json"
    cp = json.loads(cp_p.read_text()) if cp_p.is_file() else {}
    pngs = sorted((PROOF / "frames").glob("f_*.png"))
    done = cp.get("done") or []
    print("STATUS doneCount=%s done=%s..%s files=%d glb=%s look=%s"
          % (cp.get("doneCount"), done[0] if done else "-",
             done[-1] if done else "-", len(pngs),
             str((cp.get("glb") or {}).get("sha256"))[:16], cp.get("lookHash")))
    return 0


def pixelhash() -> int:
    import cv2

    p = PROOF / "frames" / "f_00000.png"
    img = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    print("PIXELHASH f_00000 %s %s" % (
        hashlib.sha256(img.tobytes()).hexdigest()[:16],
        "shape=%s" % (img.shape,)))
    return 0


def main() -> int:
    PROOF.mkdir(parents=True, exist_ok=True)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t100" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    if mode == "status":
        return status()
    if mode == "pixelhash":
        return pixelhash()
    cp_p = PROOF / "frames" / "render.json"
    if mode == "check":
        shots = blender_render._shots_frames(JOB, PROOF, n)
        done = blender_render.resume_done(PROOF, shots, LOOK,
                                          (shots[0]["w"], shots[0]["h"]), 30)
        print("CHECK resume_done=%d of %d (lookHash, size/fps and GLB sha must match)"
              % (len(done), len(shots)))
        return 0 if len(done) == len(shots) else 1
    if mode == "tamper":
        cp = json.loads(cp_p.read_text())
        old = cp["glb"]["sha256"]
        cp["glb"]["sha256"] = "0" * 64
        cp_p.write_text(json.dumps(cp, indent=1))
        print("TAMPER glb.sha256 %s -> %s" % (old[:16], "0" * 16))
        return 0
    if mode == "restore":
        cp = json.loads(cp_p.read_text())
        cp["glb"]["sha256"] = sys.argv[2]
        cp_p.write_text(json.dumps(cp, indent=1))
        print("RESTORE glb.sha256 %s" % sys.argv[2][:16])
        return 0
    shots = blender_render._shots_frames(JOB, PROOF, n)
    workers = int(os.environ.get("T100_WORKERS") or 0)
    rc = blender_render.render(PROOF, JOB, shots, LOOK, stills=False,
                               workers=workers)
    print("PROOF rc=%d n=%d" % (rc, n))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
