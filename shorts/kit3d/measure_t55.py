"""Per-iteration measurement for the 2.15 s still (t55).

Decodes the render and the reference frame at t with the SAME instrument
(layout.classify: k-means into 10 clusters, each cluster labelled by the fixed
palette rules) and reports the six class sums plus their difference.

Frozen band: every class sum must stay within +-0.012 of the reference decode.

  /workspace/venv/bin/python shorts/kit3d/measure_t55.py \
      --still shorts/kit3d/out/t55/still_2p15.png \
      --json shorts/kit3d/out/t55/class_sums.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import layout  # noqa: E402

REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
CLASSES = ("tan", "white", "grey", "blue", "dark", "cobalt")
TOL = 0.012


def read_ref(t: float, width: int, height: int) -> np.ndarray:
    import subprocess
    cmd = ["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", REF,
           "-frames:v", "1", "-vf", "scale=%d:%d" % (width, height),
           "-f", "image2pipe", "-vcodec", "png", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise SystemExit("cannot read reference frame at %.2fs" % t)
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def shares(bgr: np.ndarray) -> dict:
    idx = layout.classify(bgr)
    return {name: round(float((idx == k).mean()), 5)
            for k, name in enumerate(("tan", "white", "grey", "blue",
                                      "cyan", "dark", "red", "cobalt"))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", required=True)
    ap.add_argument("--t", type=float, default=2.15)
    ap.add_argument("--json")
    a = ap.parse_args()
    still = cv2.imread(a.still, cv2.IMREAD_COLOR)
    if still is None:
        raise SystemExit("cannot read " + a.still)
    h, w = still.shape[:2]
    ref = read_ref(a.t, w, h)
    s, r = shares(still), shares(ref)
    rows, ok = {}, True
    print("%-6s %8s %8s %8s" % ("class", "render", "ref", "diff"))
    for c in CLASSES:
        d = round(s[c] - r[c], 5)
        bad = abs(d) > TOL
        ok = ok and not bad
        rows[c] = {"render": s[c], "ref": r[c], "diff": d, "ok": not bad}
        print("%-6s %8.5f %8.5f %+8.5f %s" % (c, s[c], r[c], d, "" if not bad else "FAIL"))
    print("CLASS_SUMS %s  size=%dx%d" % ("PASS" if ok else "FAIL", w, h))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"still": a.still, "t": a.t, "tol": TOL,
                       "classes": rows, "ok": ok}, fh, indent=2)
            fh.write("\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
