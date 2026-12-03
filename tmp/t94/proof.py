#!/usr/bin/env python3
"""Checkpoint/resume proof on a 40-frame slice of the real t94 job.

Usage: python tmp/t94/proof.py run 40
       python tmp/t94/proof.py tamper          # corrupt checkpoint glb sha
       python tmp/t94/proof.py status
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))

import blender_render  # noqa: E402

JOB = json.loads((ROOT / "tmp" / "t94" / "proj" / "scene" / "blender.json").read_text())
PROOF = (ROOT / "tmp" / "t94" / os.environ.get("T94_PROOF", "proof")).resolve()
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"


def status() -> int:
    cp_p = PROOF / "frames" / "render.json"
    cp = json.loads(cp_p.read_text()) if cp_p.is_file() else {}
    pngs = sorted((PROOF / "frames").glob("f_*.png"))
    print("STATUS doneCount=%s done_range=%s..%s files=%d glb=%s look=%s"
          % (cp.get("doneCount"), (cp.get("done") or ["-"])[0],
             (cp.get("done") or ["-"])[-1], len(pngs),
             str((cp.get("glb") or {}).get("sha256"))[:16], cp.get("lookHash")))
    return 0


def main() -> int:
    PROOF.mkdir(parents=True, exist_ok=True)
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    if mode == "status":
        return status()
    if mode == "check":
        shots = blender_render._shots_frames(JOB, PROOF, n)
        look = "t94-proof"
        done = blender_render.resume_done(PROOF, shots, look,
                                          (shots[0]["w"], shots[0]["h"]), 30)
        print("CHECK resume_done=%d of %d (lookHash, size/fps and GLB sha must match)"
              % (len(done), len(shots)))
        return 0 if len(done) == len(shots) else 1
    if mode == "tamper":
        p = PROOF / "frames" / "render.json"
        cp = json.loads(p.read_text())
        old = cp["glb"]["sha256"]
        cp["glb"]["sha256"] = "0" * 64
        p.write_text(json.dumps(cp, indent=1))
        print("TAMPER glb.sha256 %s -> %s" % (old[:16], "0" * 16))
        return 0
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    if len(sys.argv) > 3:
        pass
    shots = blender_render._shots_frames(JOB, PROOF, n)
    rc = blender_render.render(PROOF, JOB, shots, "t94-proof", stills=False,
                               workers=4)
    print("PROOF rc=%d n=%d" % (rc, n))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
