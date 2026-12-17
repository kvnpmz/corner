"""Measure one version's frames against another's before the encoder, frame by frame.

Usage (workspace Python, numpy and scipy):  quality6.py A.rgb B.rgb OUT.json

A and B are the raw 720 x 1280 RGB frames, 300 each, that two versions handed to the encoder.
The measures are those of quality.py, with B set against A.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

LAB = Path(__file__).resolve().parents[1]
W, H, N = 720, 1280, 300
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def frames(path):
    data = np.memmap(path, np.uint8, "r")
    assert data.size == N * H * W * 3, path
    return data.reshape(N, H, W, 3)


def psnr(mse):
    return float("inf") if mse == 0 else float(10 * np.log10(255.0**2 / mse))


def main():
    first, second = frames(sys.argv[1]), frames(sys.argv[2])
    shots = json.loads((LAB / "v5/part15/shots.json").read_text())["shots"]
    shot_of = [s["id"] for s in shots for _ in range(s["start"], s["end"])][:N]
    rows, total_sq, total_signed = [], np.zeros(3), np.zeros(3)
    edge_sq = edge_px = 0.0
    previous = None
    for i in range(N):
        a, b = np.asarray(first[i]).astype(np.float32), np.asarray(second[i]).astype(np.float32)
        d = b - a
        sq = d * d
        worst = np.abs(d).max(axis=2)
        ya, yb = a @ LUMA, b @ LUMA
        grad_a = np.hypot(ndimage.sobel(ya, 0), ndimage.sobel(ya, 1)) / 8
        grad_b = np.hypot(ndimage.sobel(yb, 0), ndimage.sobel(yb, 1)) / 8
        edges = ndimage.binary_dilation(grad_a > 12, iterations=2)
        blocks = d.reshape(H // 40, 40, W // 40, 40, 3).mean(axis=(1, 3))
        row = dict(f=i, shot=shot_of[i], psnr=psnr(sq.mean()), mean_abs=float(np.abs(d).mean()),
                   max_abs=int(worst.max()),
                   share_over={str(t): float((worst > t).mean()) for t in (0, 2, 8, 16, 32)},
                   block40_max_abs=float(np.abs(blocks).max()),
                   sharp=[float(np.abs(ndimage.laplace(ya)).mean()), float(np.abs(ndimage.laplace(yb)).mean())],
                   gradient=[float(grad_a.mean()), float(grad_b.mean())])
        if previous is not None and shot_of[i] == shot_of[i - 1]:
            row["change"] = [float(np.abs(a - previous[0]).max(axis=2).mean()),
                             float(np.abs(b - previous[1]).max(axis=2).mean())]
        previous = (a, b)
        total_sq += sq.sum(axis=(0, 1))
        total_signed += d.sum(axis=(0, 1))
        edge_sq += float(sq[edges].sum())
        edge_px += float(edges.sum())
        rows.append(row)
    pixels = N * H * W
    by_shot = {}
    for s in dict.fromkeys(shot_of):
        part = [r for r in rows if r["shot"] == s]
        by_shot[s] = dict(frames=len(part), psnr_mean=float(np.mean([r["psnr"] for r in part])),
                          psnr_min=float(min(r["psnr"] for r in part)))
    moving = [r["change"] for r in rows if "change" in r]
    mean = lambda key, k: float(np.mean([r[key][k] for r in rows]))
    summary = dict(
        frames=N, psnr_overall=psnr(total_sq.sum() / (pixels * 3)),
        psnr_frame_min=float(min(r["psnr"] for r in rows)),
        worst_frames=[r["f"] for r in sorted(rows, key=lambda r: r["psnr"])[:8]],
        mean_abs=float(np.mean([r["mean_abs"] for r in rows])), max_abs=max(r["max_abs"] for r in rows),
        share_over={t: float(np.mean([r["share_over"][t] for r in rows])) for t in ("0", "2", "8", "16", "32")},
        signed_mean_rgb=[float(x / pixels) for x in total_signed],
        block40_max_abs=max(r["block40_max_abs"] for r in rows),
        edge_share_of_frame=edge_px / pixels, edge_share_of_error=edge_sq / float(total_sq.sum()),
        sharpness_laplacian=[mean("sharp", 0), mean("sharp", 1)],
        gradient=[mean("gradient", 0), mean("gradient", 1)],
        frame_to_frame_change=[float(np.mean([m[0] for m in moving])), float(np.mean([m[1] for m in moving]))],
        by_shot=by_shot)
    Path(sys.argv[3]).write_text(json.dumps(dict(first=sys.argv[1], second=sys.argv[2], summary=summary, frames=rows), indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    sys.exit(main())
