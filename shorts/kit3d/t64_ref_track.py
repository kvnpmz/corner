"""Decompose the reference track the Option C gate compares against.

The t40 instrument scores a generated start/mid/end track against the reference
frames at the same times.  For shot 1 of fs-ytP2dzZs that reference track is not
pure picture motion:

* two of the three samples carry burned-in subtitle text (t = 0.05 and 4.10),
  which moves the gradient centroid on its own;
* the end sample (t1 - 0.05 = 4.25 s) lands inside the shot's 0.1 s whip
  transition (beats: element out 4.2, mid-transition 4.267), which is
  motion-blurred.

This script measures both effects so the gate's verdict can name them.  It
never changes the gate: ``picture_gate`` is imported and used as-is.

    /workspace/venv/bin/python shorts/kit3d/t64_ref_track.py \
        --json shorts/kit3d/out/t64/ref_track.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import picture_gate as pg  # noqa: E402

REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
TIMELINE = "/workspace/shorts/ref/fs-ytP2dzZs/analysis/packaging/timeline.json"
TRIPLE = (0.05, 2.15, 4.25)       # the instrument's default sample times
INTERIOR = (0.05, 2.15, 4.10)     # shot picture, before the whip starts


def _texts(t: float) -> list[str]:
    tl = json.load(open(TIMELINE, encoding="utf-8"))
    return [e["text"] for e in tl["text"] if e["t0"] - 1e-6 <= t <= e["t1"] + 1e-6]


def _boxes(t: float) -> list[tuple[float, float, float, float]]:
    tl = json.load(open(TIMELINE, encoding="utf-8"))
    return [tuple(e["bbox"]) for e in tl["text"]
            if e["t0"] - 1e-6 <= t <= e["t1"] + 1e-6]


def masked(im: np.ndarray, t: float, pad: int = 4) -> np.ndarray:
    """Fill each overlay box with its border median colour (no reference pixels
    are added: the fill is a constant sampled from the box border)."""
    out = im.copy()
    h, w = im.shape[:2]
    for x, y, bw, bh in _boxes(t):
        x0, y0 = max(0, int(x * w) - pad), max(0, int(y * h) - pad)
        x1, y1 = min(w, int((x + bw) * w) + pad), min(h, int((y + bh) * h) + pad)
        ring = out[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2].reshape(-1, 3)
        out[y0:y1, x0:x1] = int(np.median(ring[:, 0]))
    return out


def _delta(rows) -> list[dict]:
    out = []
    for i in range(2):
        for k, name in enumerate(("coverage", "cx", "cy")):
            out.append({"interval": "%d->%d" % (i, i + 1), "metric": name,
                        "delta": round(rows[i + 1][k] - rows[i][k], 4)})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args(argv)

    plain, clean = {}, {}
    for t in sorted(set(TRIPLE + INTERIOR)):
        im = pg.ref_frame(REF, t)
        plain[t] = pg.descriptor(im)
        clean[t] = pg.descriptor(masked(im, t))
    blur = {}
    for t in (3.90, 4.05, 4.10, 4.15, 4.20, 4.25, 4.30):
        g = cv2.cvtColor(pg.ref_frame(REF, t), cv2.COLOR_BGR2GRAY).astype(np.float64)
        gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, 3)
        gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, 3)
        blur[t] = {"gx_over_gy": round(float(np.abs(gx).mean()
                                            / max(1e-9, np.abs(gy).mean())), 3),
                   "laplacian_var": round(float(cv2.Laplacian(g, cv2.CV_64F, 3).var()), 1)}

    rep = {
        "ref": REF,
        "triple_times": list(TRIPLE),
        "interior_times": list(INTERIOR),
        "tolerance": {"coverage": pg.TWO_TIME_TOL[0], "cx": pg.TWO_TIME_TOL[1],
                      "cy": pg.TWO_TIME_TOL[2]},
        "descriptor_plain": {str(k): [round(x, 4) for x in v] for k, v in plain.items()},
        "descriptor_text_masked": {str(k): [round(x, 4) for x in v] for k, v in clean.items()},
        "text_at_sample": {str(t): _texts(t) for t in sorted(set(TRIPLE + INTERIOR))},
        "deltas_plain_triple": _delta([plain[t] for t in TRIPLE]),
        "deltas_masked_triple": _delta([clean[t] for t in TRIPLE]),
        "deltas_plain_interior": _delta([plain[t] for t in INTERIOR]),
        "deltas_masked_interior": _delta([clean[t] for t in INTERIOR]),
        "blur_sweep": {str(k): v for k, v in blur.items()},
    }
    print(json.dumps(rep, indent=2))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=2)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
