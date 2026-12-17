"""Measure V5's delivered frames against V4's before the encoder, frame by frame.

Inputs are the raw 720 x 1280 RGB frames two audits handed to the encoder: the V5 copy at V4's
size (every frame hash equals the V4 reference audit) and the V5 copy at its own size.
Writes results/quality.json.  Run with the workspace Python: numpy and scipy only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

LAB = Path(__file__).resolve().parents[1]
W, H, N = 720, 1280, 300
V5_ROOT = LAB / "v5/out/part15/verification/v5"
V4_RUN, V5_RUN = "a_v4size_r2", "a_fast_r2"
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def frames(run):
    data = np.memmap(V5_ROOT / run / "frames.rgb", np.uint8, "r")
    assert data.size == N * H * W * 3
    return data.reshape(N, H, W, 3)


def psnr(mse):
    return float("inf") if mse == 0 else float(10 * np.log10(255.0**2 / mse))


def main():
    v4, v5 = frames(V4_RUN), frames(V5_RUN)
    reference = json.loads((LAB / "v4/out/part15/verification/speed/reference/result.json").read_text())["frames"]
    audit5 = json.loads((V5_ROOT / V5_RUN / "result.json").read_text())
    shots = json.loads((LAB / "v5/part15/shots.json").read_text())["shots"]
    shot_of = [s["id"] for s in shots for _ in range(s["start"], s["end"])][:N]
    rows = []
    total_sq = np.zeros(3)
    total_signed = np.zeros(3)
    edge_sq = edge_px = 0.0
    previous = None
    for i in range(N):
        a8, b8 = np.asarray(v4[i]), np.asarray(v5[i])
        assert hashlib.sha256(a8.tobytes()).hexdigest() == reference[i]["rgb"], f"V4 frame {i}"
        assert hashlib.sha256(b8.tobytes()).hexdigest() == audit5["frames"][i]["rgb"], f"V5 frame {i}"
        a, b = a8.astype(np.float32), b8.astype(np.float32)
        d = b - a
        sq = d * d
        worst = np.abs(d).max(axis=2)
        ya, yb = a @ LUMA, b @ LUMA
        grad = np.hypot(ndimage.sobel(ya, 0), ndimage.sobel(ya, 1)) / 8
        edges = ndimage.binary_dilation(grad > 12, iterations=2)
        blocks = d.reshape(H // 40, 40, W // 40, 40, 3).mean(axis=(1, 3))
        row = dict(
            f=i,
            shot=shot_of[i],
            psnr=psnr(sq.mean()),
            psnr_luma=psnr(((yb - ya) ** 2).mean()),
            mean_abs=float(np.abs(d).mean()),
            max_abs=int(worst.max()),
            share_over={str(t): float((worst > t).mean()) for t in (0, 2, 4, 8, 16, 32)},
            signed_mean=[float(x) for x in d.mean(axis=(0, 1))],
            block40_max_abs=float(np.abs(blocks).max()),
            block40_p99_abs=float(np.percentile(np.abs(blocks), 99)),
            edge_share_of_frame=float(edges.mean()),
            edge_share_of_error=float(sq[edges].sum() / max(sq.sum(), 1e-9)),
            sharp_v4=float(np.abs(ndimage.laplace(ya)).mean()),
            sharp_v5=float(np.abs(ndimage.laplace(yb)).mean()),
            gradient_v4=float(grad.mean()),
            gradient_v5=float((np.hypot(ndimage.sobel(yb, 0), ndimage.sobel(yb, 1)) / 8).mean()),
            luma_min_v4=reference[i]["luma"],
            luma_min_v5=audit5["frames"][i]["luma"],
        )
        if previous is not None and shot_of[i] == shot_of[i - 1]:
            pa, pb = previous
            ta, tb = np.abs(a - pa).max(axis=2), np.abs(b - pb).max(axis=2)
            still4, still5 = ta <= 1, tb <= 1
            row["temporal"] = dict(
                mean_v4=float(ta.mean()),
                mean_v5=float(tb.mean()),
                v5_moves_where_v4_still=float((tb[still4] > 3).mean()) if still4.any() else 0.0,
                v4_moves_where_v5_still=float((ta[still5] > 3).mean()) if still5.any() else 0.0,
                still_share_v4=float(still4.mean()),
                still_share_v5=float(still5.mean()),
            )
        previous = (a, b)
        total_sq += sq.sum(axis=(0, 1))
        total_signed += d.sum(axis=(0, 1))
        edge_sq += float(sq[edges].sum())
        edge_px += float(edges.sum())
        rows.append(row)
        if i % 50 == 0:
            print(i, round(row["psnr"], 2), flush=True)
    pixels = N * H * W
    by_shot = {}
    for s in dict.fromkeys(shot_of):
        part = [r for r in rows if r["shot"] == s]
        by_shot[s] = dict(
            frames=len(part),
            psnr_mean=float(np.mean([r["psnr"] for r in part])),
            psnr_min=float(min(r["psnr"] for r in part)),
            worst_frame=min(part, key=lambda r: r["psnr"])["f"],
            share_over_8=float(np.mean([r["share_over"]["8"] for r in part])),
        )
    moving = [r["temporal"] for r in rows if "temporal" in r]
    summary = dict(
        frames=N,
        psnr_overall=psnr(total_sq.sum() / (pixels * 3)),
        psnr_frame_mean=float(np.mean([r["psnr"] for r in rows])),
        psnr_frame_min=float(min(r["psnr"] for r in rows)),
        psnr_frame_max=float(max(r["psnr"] for r in rows)),
        psnr_luma_mean=float(np.mean([r["psnr_luma"] for r in rows])),
        worst_frames=[r["f"] for r in sorted(rows, key=lambda r: r["psnr"])[:8]],
        mean_abs=float(np.mean([r["mean_abs"] for r in rows])),
        max_abs=max(r["max_abs"] for r in rows),
        share_over={t: float(np.mean([r["share_over"][t] for r in rows])) for t in ("0", "2", "4", "8", "16", "32")},
        signed_mean_rgb=[float(x / pixels) for x in total_signed],
        block40_max_abs=max(r["block40_max_abs"] for r in rows),
        block40_p99_abs_mean=float(np.mean([r["block40_p99_abs"] for r in rows])),
        edge_share_of_frame=edge_px / pixels,
        edge_share_of_error=edge_sq / float(total_sq.sum()),
        sharpness_laplacian=dict(v4=float(np.mean([r["sharp_v4"] for r in rows])), v5=float(np.mean([r["sharp_v5"] for r in rows]))),
        gradient=dict(v4=float(np.mean([r["gradient_v4"] for r in rows])), v5=float(np.mean([r["gradient_v5"] for r in rows]))),
        luma_min_frames_differing=sum(r["luma_min_v4"] != r["luma_min_v5"] for r in rows),
        luma_min_largest_change=max(abs(r["luma_min_v4"] - r["luma_min_v5"]) for r in rows),
        temporal=dict(
            pairs=len(moving),
            mean_change_v4=float(np.mean([t["mean_v4"] for t in moving])),
            mean_change_v5=float(np.mean([t["mean_v5"] for t in moving])),
            v5_moves_where_v4_still=float(np.mean([t["v5_moves_where_v4_still"] for t in moving])),
            v4_moves_where_v5_still=float(np.mean([t["v4_moves_where_v5_still"] for t in moving])),
            still_share_v4=float(np.mean([t["still_share_v4"] for t in moving])),
            still_share_v5=float(np.mean([t["still_share_v5"] for t in moving])),
        ),
        by_shot=by_shot,
    )
    (LAB / "results/quality.json").write_text(json.dumps(dict(summary=summary, frames=rows), indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    sys.exit(main())
