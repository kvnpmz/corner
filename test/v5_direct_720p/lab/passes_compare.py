"""Compare the passes kept by lab/passes.py for V5 and for V4's size, frame by frame.

V4's 1080 x 1920 arrays are reduced to 720 x 1280 by the same area average the engine uses.
Differences are reported in eight-bit levels (float x 255) as block means over 40 x 40 pixels,
which ignores edge placement and keeps broad tone.
"""
import sys
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB / "v5/out/part15/verification/v5"


def reduce(image):
    """Exact 3:2 area average."""
    if image.shape[1] == 720:
        return image.astype(np.float64)
    big = image.astype(np.float64).repeat(2, axis=0).repeat(2, axis=1)
    h, w = big.shape[0] // 3, big.shape[1] // 3
    return big.reshape(h, 3, w, 3, -1).mean(axis=(1, 3))


def blocks(image):
    h, w = image.shape[:2]
    return image.reshape(h // 40, 40, w // 40, 40, -1).mean(axis=(1, 3))


def main():
    v5_name, v4_name, *frames = sys.argv[1:]
    for f in map(int, frames):
        a = np.load(ROOT / v4_name / f"{f:03d}.npz")
        b = np.load(ROOT / v5_name / f"{f:03d}.npz")
        print(f"frame {f}")
        for key in ("paint", "lit", "finished"):
            scale = 1.0 if key == "finished" else 255.0
            d = blocks(reduce(b[key]) * scale) - blocks(reduce(a[key]) * scale)
            mag = np.abs(d).max(axis=2)
            by, bx = np.unravel_index(np.argmax(mag), mag.shape)
            print(f"  {key:9s} block means: mean |d| {np.abs(d).mean():.3f}  p99 {np.percentile(np.abs(d), 99):.2f}  "
                  f"max {mag.max():.2f} at x={bx * 40} y={by * 40}  rgb {[round(float(v), 2) for v in d[by, bx]]}")
        pa, pb = reduce(a["paint"]), reduce(b["paint"])
        la, lb = reduce(a["lit"]), reduce(b["lit"])
        ok = (pa.sum(axis=2) > 0.05) & (pb.sum(axis=2) > 0.05)
        ca = np.where(ok, la.sum(axis=2) / np.maximum(pa.sum(axis=2), 1e-6), 1.0)
        cb = np.where(ok, lb.sum(axis=2) / np.maximum(pb.sum(axis=2), 1e-6), 1.0)
        shaded = (ca < 0.98) | (cb < 0.98)
        dc = blocks((cb - ca)[..., None])[..., 0]
        by, bx = np.unravel_index(np.argmax(np.abs(dc)), dc.shape)
        print(f"  contact factor: shaded share v4 {np.mean(ca < 0.98):.3f} v5 {np.mean(cb < 0.98):.3f}  "
              f"mean factor v4 {ca.mean():.4f} v5 {cb.mean():.4f}  largest block change {dc[by, bx]:+.4f} at x={bx * 40} y={by * 40}  "
              f"mean |change| where shaded {np.abs(cb - ca)[shaded].mean():.4f}")


if __name__ == "__main__":
    main()
