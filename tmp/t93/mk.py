#!/usr/bin/env python3
"""Build candidate files for sweep_shot.py from a compact knob spec.

Usage: python tmp/t93/mk.py <params.json> <shot> <out.json> <spec.json>
Spec = JSON list of candidate dicts. Keys:
  name            label for the sweep report
  abs.{yaw,pitch,rad,lift}   absolute camera keys [start, mid, end]
  mult.{ch}:[m0,m1]          scale the params half-deltas (mid-start, end-mid)
  cam.{field}                absolute base camera field (az, az1, rad, rad1,
                             dy, dy1, fov, fov1, at)
  freeze_base: true          az1/rad1/dy1/fov1 := az/rad/dy/fov
  freeze_keys: true          last key := mid key on all four channels
  freeze_actors: true        actor move end := move mid
  blue/red: [[...]x3]        absolute actor move offsets (set units, metres)
Unspecified channels keep the starting params keys.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CH = ("yaw", "pitch", "rad", "lift")
BASE = ("az", "az1", "rad", "rad1", "dy", "dy1", "fov", "fov1")


def keys_for(old, half):
    a = float(old[0])
    return [round(a, 6), round(a + float(half[0]), 6),
            round(a + float(half[0]) + float(half[1]), 6)]


def main():
    params_path = Path(sys.argv[1])
    shot = sys.argv[2]
    out = Path(sys.argv[3])
    spec = json.loads(Path(sys.argv[4]).read_text())
    params = json.loads(params_path.read_text())
    entry = (params.get("shots") or {}).get(shot) or {}
    cur = entry.get("camera") or {}
    base_cur = (params.get("base") or {}).get(shot) or {}
    cands = []
    for item in spec:
        cam = dict(cur.get(ch) or [0, 0, 0] for ch in CH) if False else {
            ch: [float(v) for v in (cur.get(ch) or [0, 0, 0])] for ch in CH}
        mult = item.get("mult") or {}
        for ch in CH:
            if ch in mult:
                old = cam[ch]
                cam[ch] = keys_for(old, [mult[ch][0] * (old[1] - old[0]),
                                         mult[ch][1] * (old[2] - old[1])])
        for ch, val in (item.get("abs") or {}).items():
            cam[ch] = [round(float(v), 6) for v in val]
        if item.get("freeze_keys"):
            for ch in CH:
                cam[ch] = [cam[ch][0], cam[ch][1], cam[ch][1]]
        patch_cam = {"keys": {ch: cam[ch] for ch in CH}}
        base_patch = {}
        if item.get("freeze_base"):
            for src, dst in (("az", "az1"), ("rad", "rad1"), ("dy", "dy1"),
                             ("fov", "fov1")):
                base_patch[dst] = float(base_cur.get(src, 0.0))
        for field, val in (item.get("cam") or {}).items():
            if field in ("az", "az1", "rad", "rad1", "dy", "dy1", "fov", "fov1"):
                base_patch[field] = float(val)
            elif field == "at":
                base_patch["at"] = [float(v) for v in val]
        patch_cam.update(base_patch)
        cand = {"$name": item.get("name") or "cand", "camera": patch_cam}
        actors = {}
        for aid in ("blue", "red"):
            if aid in item:
                mv = [[float(v) for v in p] for p in item[aid]]
                actors[aid] = {"keys": {"move": mv}}
            elif item.get("freeze_actors"):
                st = ((params.get("shots", {}).get(shot) or {})
                      .get("actors") or {}).get(aid)
                if st:
                    mv = [list(p) for p in st]
                    mv[2] = list(mv[1])
                    actors[aid] = {"keys": {"move": mv}}
        if actors:
            cand["actor_states"] = actors
        cands.append(cand)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"candidates": cands}, indent=1), encoding="utf-8")
    print("wrote %d candidates -> %s" % (len(cands), out))


if __name__ == "__main__":
    main()
