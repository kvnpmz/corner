#!/workspace/venv/bin/python
"""Numeric gate over all 900 decoded frames of final.mp4 (v1 method, v2 thresholds)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "final.mp4"
OUTPUT = ROOT / "frames" / "numeric.json"
W, H, FPS, N = 720, 1280, 30, 900
FRAME_BYTES = W * H * 3
BLACK_MEAN = 2.0
BLANK_MEAN = 2.0
BLANK_STD = 2.0
NEAR_DIFF = 0.10
LUMA_FLOOR = 0.18
BG_FLOOR = 0.12
MIN_STOP_LUMA = 0.5 * (2 ** -2.5)


def main():
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(VIDEO),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-vcodec", "rawvideo", "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    means, stds, bg_means, p01s = [], [], [], []
    exact_dups, near_dups = 0, 0
    diffs = []
    prev = None
    decoded = 0
    ffmpeg_stderr = ""
    try:
        while decoded < N:
            buf = proc.stdout.read(FRAME_BYTES)
            if len(buf) < FRAME_BYTES:
                break
            rgb = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3).astype(np.float32)
            y = (0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]) / 255.0
            means.append(float(y.mean()))
            stds.append(float(y.std()))
            bg_means.append(float(y[: int(H * 0.45)].mean()))
            p01s.append(float(np.percentile(y, 1)))
            if prev is not None:
                d = float(np.abs(rgb - prev).mean())
                diffs.append(d)
                if d == 0.0:
                    exact_dups += 1
                if d < NEAR_DIFF:
                    near_dups += 1
            prev = rgb
            decoded += 1
        remainder = proc.stdout.read()
        proc.stdout.close()
        ffmpeg_stderr = proc.stderr.read().decode("utf-8", "replace")
        proc.wait()
    finally:
        if proc.poll() is None:
            proc.kill()

    checks = {
        "decoded_900_frames": decoded == N and len(remainder) == 0,
        "ffmpeg_exit_0": proc.returncode == 0,
        "no_black_frames": sum(1 for m in means if m * 255 < BLACK_MEAN) == 0,
        "no_blank_frames": sum(1 for m, s in zip(means, stds) if m * 255 < BLANK_MEAN or s * 255 < BLANK_STD) == 0,
        "no_exact_duplicate_frames": exact_dups == 0,
        "frame_mean_luma_floor_0_18": min(means) >= LUMA_FLOOR if means else False,
        "background_mean_luma_floor_0_12": min(bg_means) >= BG_FLOOR if bg_means else False,
        "exposure_minus_2_5_stops_floor": min(p01s) >= MIN_STOP_LUMA if p01s else False,
        "no_frame_below_min_exposure": min(p01s) >= MIN_STOP_LUMA if p01s else False,
    }
    report = {
        "decoded_frames": decoded,
        "ffmpeg_exit": proc.returncode,
        "ffmpeg_stderr": ffmpeg_stderr,
        "black_frames": sum(1 for m in means if m * 255 < BLACK_MEAN),
        "blank_frames": sum(1 for m, s in zip(means, stds) if m * 255 < BLANK_MEAN or s * 255 < BLANK_STD),
        "exact_duplicate_pairs": exact_dups,
        "near_duplicate_pairs_mean_diff_lt_0_10": near_dups,
        "min_frame_mean_luma": round(min(means), 4) if means else None,
        "max_frame_mean_luma": round(max(means), 4) if means else None,
        "min_background_mean_luma": round(min(bg_means), 4) if bg_means else None,
        "min_p01_luma": round(min(p01s), 4) if p01s else None,
        "min_diff": round(min(diffs), 6) if diffs else None,
        "max_diff": round(max(diffs), 4) if diffs else None,
        "mean_diff": round(float(np.mean(diffs)), 4) if diffs else None,
        "thresholds": {
            "black_mean_255": BLACK_MEAN,
            "blank_std_255": BLANK_STD,
            "near_diff": NEAR_DIFF,
            "frame_mean_luma_floor": LUMA_FLOOR,
            "background_mean_luma_floor": BG_FLOOR,
            "minus_2_5_stop_luma": round(MIN_STOP_LUMA, 4),
        },
        "checks": checks,
        "passed": all(checks.values()),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "passed": report["passed"],
        "failed": [k for k, v in checks.items() if not v],
        "decoded_frames": decoded,
        "min_frame_mean_luma": report["min_frame_mean_luma"],
        "min_background_mean_luma": report["min_background_mean_luma"],
        "min_p01_luma": report["min_p01_luma"],
        "black_frames": report["black_frames"],
        "blank_frames": report["blank_frames"],
        "exact_duplicate_pairs": exact_dups,
        "near_duplicate_pairs": near_dups,
        "evidence": str(OUTPUT.relative_to(ROOT)),
    }, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
