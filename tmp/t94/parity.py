#!/usr/bin/env python3
"""Render the gate's 42 sample times through the frame path and compare pixels.

Parity target: the accepted t93 stills (`tmp/t93/final42b`, generated with the
same params/GLB/renderer).  The full render resolves a scene from the frame
time; this renders each exact gate time that way (not via a manifest's explicit
scene), so any frame-path/still-path divergence shows up as a pixel delta.

Outputs tmp/t94/parity/{samples.json,pairs.json} and prints one line per sample.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
sys.path.insert(0, str(ROOT / "tools" / "video-pass"))

import blender_render  # noqa: E402
import picture_gate as pg  # noqa: E402

PROJ = ROOT / "tmp" / "t94" / "proj"
OUT = ROOT / "tmp" / "t94" / "parity"
# The accepted t93 PNGs lived in the (now removed) kit-t93 worktree; the
# pinned config was re-rendered into tmp/t94/still42 and the frozen gate run on
# it.  The surviving t93 manifest is used only to prove the sample times match.
ACCEPTED = ROOT / "tmp" / "t94" / "still42" / "samples.json"
T93_MANIFEST = ROOT / "tmp" / "t93" / "final42b" / "samples.json"
GLB = ROOT / "shorts" / "kit3d" / "out" / "soldier.glb"


def scene_at(job: dict, t: float) -> dict:
    """The scene the full-frame path picks at time t (_shots_frames rule)."""
    scenes = sorted(job.get("scenes") or [], key=lambda s: float(s.get("t0") or 0))
    si = 0
    while si + 1 < len(scenes) and t >= float(scenes[si + 1].get("t0") or 0):
        si += 1
    return scenes[si]


def main() -> int:
    os.environ["BLENDER_SOLDIER_GLB"] = str(GLB)
    job = json.loads((PROJ / "scene" / "blender.json").read_text())
    look = json.loads((PROJ / "look.json").read_text())
    prov = json.loads((ROOT / "tmp" / "t94" / "provenance.json").read_text())
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    rows = prov["samples"]
    old = {(s["shot"], s["tag"]): float(s["ref_t"])
           for s in json.loads(T93_MANIFEST.read_text())["samples"]}
    drift = [(r["shot"], r["tag"], old[(r["shot"], r["tag"])], float(r["t"]))
             for r in rows
             if abs(old[(r["shot"], r["tag"])] - float(r["t"])) > 1e-9]
    if drift:
        print("PARITY fail sample times differ from t93 manifest:", drift[:3])
        return 1
    print("PARITY sample times identical to t93 manifest (%d)" % len(rows))
    OUT.mkdir(parents=True, exist_ok=True)
    shots = []
    picked = []
    for r in rows:
        t = float(r["t"])
        sc = scene_at(job, t)
        picked.append({"shot": r["shot"], "tag": r["tag"], "t": t,
                       "scene": str(sc.get("id")), "match": str(sc.get("id")) == r["shot"]})
        name = "%s_%s.png" % (r["shot"], r["tag"])
        out = OUT / name
        shots.append({"out": str(out), "time": t, "scene": sc, "w": w, "h": h})
        out.with_suffix(".json").write_text(json.dumps(
            {"t": t, "shot": r["shot"], "tag": r["tag"], "path": "frame"}, indent=1))
    bad = [p for p in picked if not p["match"]]
    if bad:
        print("PARITY fail scene selection differs:", bad[:3])
        return 1
    rc = blender_render.render(PROJ, job, shots, "", stills=True, workers=4)
    if rc != 0:
        return rc
    manifest = {"samples": [
        {"shot": r["shot"], "tag": r["tag"], "ref_t": float(r["t"]),
         "still": str(OUT / ("%s_%s.png" % (r["shot"], r["tag"])))}
        for r in rows]}
    (OUT / "samples.json").write_text(json.dumps(manifest, indent=1))

    import cv2
    import numpy as np
    acc = {(s["shot"], s["tag"]): s["still"]
           for s in json.loads(ACCEPTED.read_text())["samples"]}
    pairs = []
    for r in rows:
        key = (r["shot"], r["tag"])
        a = cv2.imread(str(OUT / ("%s_%s.png" % key)), cv2.IMREAD_COLOR)
        b = cv2.imread(str(acc[key]), cv2.IMREAD_COLOR)
        if a is None or b is None:
            raise SystemExit("cannot read pair %s" % (key,))
        delta = int(np.abs(a.astype(np.int16) - b.astype(np.int16)).max())
        ssim = round(float(pg.ssim(a, b)), 6)
        pairs.append({"shot": key[0], "tag": key[1], "t": float(r["t"]),
                      "ssim": ssim, "max_delta": delta,
                      "frame": str(OUT / ("%s_%s.png" % key)),
                      "accepted": acc[key]})
    (OUT / "pairs.json").write_text(json.dumps({"pairs": pairs}, indent=1))
    worst = sorted(pairs, key=lambda p: (p["ssim"], -p["max_delta"]))[:5]
    print("PARITY pairs=%d exact=%d" % (len(pairs),
          sum(1 for p in pairs if p["ssim"] == 1.0 and p["max_delta"] == 0)))
    for p in pairs:
        print("  %s/%s t=%.3f ssim=%.6f max_delta=%d"
              % (p["shot"], p["tag"], p["t"], p["ssim"], p["max_delta"]))
    print("WORST", [(p["shot"], p["tag"], p["ssim"], p["max_delta"]) for p in worst])
    return 0 if all(p["ssim"] == 1.0 and p["max_delta"] == 0 for p in pairs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
