#!/usr/bin/env python3
"""t100 input verification: pinned shas + committed t94 config reproducibility.

Checks, before any rendering:
  * renderer / production GLB / params_t93 shas and GLB byte size
  * committed baked scene sha (proj/scene/blender.json) and lookHash
  * re-bake from the committed pristine base (tmp/t94/base_scene.json) + the
    committed params, with the gate's own u anchors, and compare the result
    byte-for-byte (deep equal) with the committed baked scene
  * the 42 gate sample times match the t94 provenance and the t93 manifest

Exit 0 only if every check passes.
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

T100 = ROOT / "tmp" / "t100"
PROJ = T100 / "proj"
REBAKE = T100 / "rebake" / "proj"
PARAMS = ROOT / "tmp" / "t93" / "params_t93.json"
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"
RENDERER = ROOT / "shorts" / "scripts" / "blender_render.py"
BAKED = PROJ / "scene" / "blender.json"

PIN = {
    "renderer_sha256": "55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94",
    "glb_sha256": "715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a",
    "glb_bytes": 1529552,
    "params_sha256": "080cc1b8456f7ea23801310b08e3159548bf63a50bea2a4ac19fc22c58b59737",
    "baked_scene_sha256": "0b22a8eed28da22445fee400c4234a64d3edf3e7593d0358b8d6a89548010e36",
    "lookHash": "t94-7f47066812ad7b7bf28f8cd4",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    fails = []

    def check(name, got, want):
        ok = got == want
        print("%-24s %s %s%s" % (name, "ok " if ok else "FAIL", got,
                                 "" if ok else " != " + str(want)))
        if not ok:
            fails.append(name)

    check("renderer_sha256", sha256(RENDERER), PIN["renderer_sha256"])
    check("glb_sha256", sha256(GLB), PIN["glb_sha256"])
    check("glb_bytes", GLB.stat().st_size, PIN["glb_bytes"])
    check("params_sha256", sha256(PARAMS), PIN["params_sha256"])
    check("baked_scene_sha256", sha256(BAKED), PIN["baked_scene_sha256"])
    look = json.loads((PROJ / "look.json").read_text())
    check("lookHash", look.get("lookHash"), PIN["lookHash"])

    # Re-bake the committed pristine base with the committed params and the
    # gate's u anchors; it must reproduce the committed baked scene exactly.
    REBAKE.mkdir(parents=True, exist_ok=True)
    (REBAKE / "scene").mkdir(exist_ok=True)
    (REBAKE / "scene" / "blender.json").write_text(
        (ROOT / "tmp" / "t94" / "base_scene.json").read_text())
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    job, params, rows = common.build(REBAKE, PARAMS, anchor_u=True)
    baked = json.loads(BAKED.read_text())
    check("rebake_deep_equal", job == baked, True)
    scene_sha = hashlib.sha256(
        json.dumps(job, sort_keys=True).encode()).hexdigest()
    rebaked_hash = "t94-" + hashlib.sha256(
        ("%s|%s|%s|%s" % (scene_sha, sha256(PARAMS), sha256(GLB),
                          sha256(RENDERER))).encode()).hexdigest()[:24]
    check("rebake_scene_sha256", scene_sha,
          json.loads((T100 / "provenance_t94.json").read_text())["scene_sha256"])
    check("rebake_lookHash", rebaked_hash, PIN["lookHash"])

    prov = json.loads((T100 / "provenance_t94.json").read_text())
    want = [(s["shot"], s["tag"], round(float(s["t"]), 6))
            for s in prov["samples"]]
    got = [(r["shot"], r["tag"], round(float(r["time"]), 6)) for r in rows]
    check("gate_samples_42", len(rows), 42)
    check("gate_sample_times", got, want)
    old = {(s["shot"], s["tag"]): round(float(s["ref_t"]), 6)
           for s in json.loads((ROOT / "tmp" / "t93" / "final42b"
                                / "samples.json").read_text())["samples"]}
    check("gate_times_t93", {(r["shot"], r["tag"]): round(float(r["time"]), 6)
                             for r in rows}, old)

    print("VERIFY %s" % ("ok" if not fails else "FAIL " + ",".join(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
