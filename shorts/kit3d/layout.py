"""Decode one reference frame into colour-region polygons for the set builder.

Uses OpenCV (run with rea-video's venv), writes JSON that bunker.py reads
inside Blender. Colours are fixed to the project palette so the decode is
deterministic.

  /workspace/rea-video/.venv/bin/python shorts/kit3d/layout.py \
      --ref <video> --t 5.8 --out shorts/kit3d/out/layout_bunker.json
"""
from __future__ import annotations

import argparse
import json
import subprocess

import cv2
import numpy as np

# name, BGR palette colour. "cobalt" is the blue soldier, rebuilt with the GLB.
# name -> BGR. Several entries per family so shadows don't fall into grey.
PALETTE = {
    "tan": (106, 167, 200),
    "sand": (84, 126, 150),
    "tan_dark": (57, 75, 96),
    "white": (210, 226, 232),
    "grey": (138, 128, 119),
    "blue": (168, 111, 46),
    "blue_light": (218, 147, 105),
    "cyan": (255, 216, 127),
    "dark": (52, 56, 58),
    "red": (43, 57, 192),
    "cobalt": (216, 87, 36),
}
MERGE = {"sand": "tan", "tan_dark": "tan", "blue_light": "blue"}
COBALT_RULE = "cobalt"
SOLDIER = "cobalt"


def frame(video: str, t: float, width: int, height: int):
    cmd = ["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", video,
           "-frames:v", "1", "-vf", "scale=%d:%d" % (width, height),
           "-f", "image2pipe", "-vcodec", "png", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise SystemExit("cannot read reference frame at %.2fs" % t)
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def _class_of(rgb) -> str:
    r, g, b = (float(x) for x in rgb)
    mx, mn = max(r, g, b), min(r, g, b)
    if mx < 80:
        return "dark"
    if b > 190 and b - r > 150:
        return "cobalt"
    if r > 120 and r - g > 50 and r - b > 70:
        return "red"
    if b - r > 55:
        return "blue"
    if b > 150 and b - r > 25 and g > r:
        return "blue"
    if mx - mn < 32 and mx > 172:
        return "white"
    if mx - mn < 32 and mx > 78:
        return "grey"
    if r - b > 15 and r >= g:
        return "tan"
    return "dark"


def classify(bgr: np.ndarray) -> np.ndarray:
    """K-means the frame into flat colour clusters, then label each cluster.

    Clusters (not pixels) are labelled so shading inside one material stays
    together; the result is the flat low-poly decode the set is rebuilt from.
    """
    h, w = bgr.shape[:2]
    cv2.setRNGSeed(0)
    z = bgr.reshape(-1, 3).astype(np.float32)
    k = 10
    _, lab, cen = cv2.kmeans(z, k, None,
                             (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0),
                             5, cv2.KMEANS_PP_CENTERS)
    names = ["tan", "white", "grey", "blue", "cyan", "dark", "red", "cobalt"]
    table = {n: i for i, n in enumerate(names)}
    remap = np.array([table[_class_of(c[::-1])] for c in cen], np.uint8)
    return remap[lab.reshape(h, w)]


def decode(bgr: np.ndarray, min_share: float = 0.0025):
    h, w = bgr.shape[:2]
    idx = classify(bgr)
    names = ["tan", "white", "grey", "blue", "cyan", "dark", "red", "cobalt"]
    out, soldier = [], None
    for i, name in enumerate(names):
        mask = (idx == i).astype(np.uint8) * 255
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        if name == SOLDIER:
            if mask.any():
                ys, xs = np.nonzero(mask)
                soldier = {"bbox": [float(xs.min()) / w, float(ys.min()) / h,
                                    float((xs.max() + 1) / w), float((ys.max() + 1) / h)],
                           "centre": [float(xs.mean()) / w, float(ys.mean()) / h],
                           "share": float(mask.mean()) / 255.0}
            continue
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            area = cv2.contourArea(c)
            if area < min_share * h * w:
                continue
            ap = cv2.approxPolyDP(c, 2.5, True)
            if len(ap) < 3:
                continue
            poly = [[round(float(p[0][0]) / w, 5), round(float(p[0][1]) / h, 5)] for p in ap]
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
            sel = np.zeros((h, w), np.uint8)
            cv2.drawContours(sel, [c], -1, 255, -1)
            mean = bgr[sel > 0].mean(axis=0)
            out.append({"name": name, "poly": poly,
                        "bbox": [min(xs), min(ys), max(xs), max(ys)],
                        "rgb": [int(round(v)) for v in mean[::-1]],
                        "area": round(float(area) / (h * w), 5)})
    out.sort(key=lambda r: -r["area"])

    # The toy soldier is the one small blue patch that sits inside the frame
    # instead of running along the sky; re-label it so the set builder leaves
    # a hole there and bunker.py places the GLB in it.
    if soldier is None:
        inner = [r for r in out if r["name"] == "blue" and 0.004 < r["area"] < 0.05
                 and r["bbox"][0] > 0.02 and r["bbox"][2] < 0.98
                 and r["bbox"][1] > 0.06 and r["bbox"][3] < 0.94]
        if inner:
            c = max(inner, key=lambda r: r["area"])
            c["name"] = SOLDIER
            x0, y0, x1, y1 = c["bbox"]
            soldier = {"bbox": c["bbox"], "centre": [(x0 + x1) / 2.0, (y0 + y1) / 2.0],
                       "share": c["area"]}
    return {"regions": out, "soldier": soldier}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--t", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    a = ap.parse_args()
    data = decode(frame(a.ref, a.t, a.width, a.height))
    data.update({"ref": a.ref, "t": a.t, "width": a.width, "height": a.height})
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("STEP ok layout %s regions=%d soldier=%s"
          % (a.out, len(data["regions"]), bool(data["soldier"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
