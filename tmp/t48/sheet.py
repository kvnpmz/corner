#!/usr/bin/env python3
"""t48: contact sheet + rest-pose silhouette baseline for the pilot.

  /workspace/venv/bin/python tmp/t48/sheet.py
"""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tmp" / "t48" / "out"
REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
TIMES = [8.30, 9.87, 11.30]
ROWS = [("a_blocking", "a blocking (1 pose, root moves)"),
        ("b_3pose", "b 3-pose pose-to-pose (snapped)"),
        ("c_3pose_inbetween", "c 3-pose + linear in-betweens"),
        ("cplus_swing_key", "c+ 3-pose + one swing key")]


def ref_frame(t: float) -> np.ndarray:
    cap = cv2.VideoCapture(REF)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, im = cap.read()
    cap.release()
    return im


def rest_baseline() -> dict:
    im = cv2.imread(str(OUT / "rest_glb.png"))
    empty = cv2.imread(str(OUT / "rest_empty.png"))
    mask = (np.abs(im.astype(int) - empty.astype(int)).sum(axis=2) > 8).astype(np.uint8)
    ys, xs = np.nonzero(mask)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    h = hashlib.sha256(mask.tobytes()).hexdigest()
    return {"image": str(OUT / "rest_glb.png"), "bbox_px": bbox,
            "bbox_wh": [bbox[2] - bbox[0] + 1, bbox[3] - bbox[1] + 1],
            "area_px": int(mask.sum()), "mask_sha256": h,
            "mask_sha256_16": h[:16],
            "criterion": "a rigged GLB in REST pose must give this same mask "
                         "hash and the same bbox (same origin, same silhouette)"}


def main() -> int:
    base = rest_baseline()
    print("rest pose: bbox=%s area=%d sha=%s"
          % (base["bbox_px"], base["area_px"], base["mask_sha256_16"]))

    tiles = []
    for name, label in ROWS:
        row = []
        for t in TIMES:
            im = cv2.imread(str(OUT / ("%s_t%.2f.png" % (name, t))))
            row.append(cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA))
        tiles.append((label, row))
    ref_row = []
    for t in TIMES:
        im = ref_frame(t)
        ref_row.append(cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA))
    tiles.insert(0, ("reference @ %.2f/%.2f/%.2f s" % tuple(TIMES), ref_row))

    pad, top = 6, 22
    W = 3 * 360 + 4 * pad
    H = len(tiles) * (640 + top) + pad
    sheet = np.full((H, W, 3), 24, np.uint8)
    for i, (label, row) in enumerate(tiles):
        y = pad + i * (640 + top)
        cv2.putText(sheet, label, (pad + 2, y + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (240, 240, 240), 1,
                    cv2.LINE_AA)
        for j, im in enumerate(row):
            x = pad + j * (360 + pad)
            sheet[y + top:y + top + 640, x:x + 360] = im
    p = OUT / "sheet.png"
    cv2.imwrite(str(p), sheet)
    (OUT / "sheet.json").write_text(json.dumps(
        {"sheet": str(p), "times": TIMES,
         "rows": [r[0] for r in ROWS], "rest_pose": base}, indent=1))
    print("sheet", p, sheet.shape)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
