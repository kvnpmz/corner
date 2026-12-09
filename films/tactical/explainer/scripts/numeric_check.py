#!/workspace/venv/bin/python
"""Numeric gate for final.mp4: 1080x1920, 39.000 s, 1170 frames."""
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "final.mp4"
OUT = ROOT / "frames" / "numeric.json"
W, H, FPS, N = 1080, 1920, 30, 1170
FRAME_BYTES = W * H * 3

def main():
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(VIDEO),
        "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    raw = p.stdout
    n = len(raw) // FRAME_BYTES
    remainder = len(raw) % FRAME_BYTES
    means, stds, diffs = [], [], []
    prev = None
    for i in range(n):
        a = np.frombuffer(raw[i * FRAME_BYTES:(i + 1) * FRAME_BYTES], dtype=np.uint8)
        g = a.reshape(H, W, 3)[:, :, :3].astype(np.float32) / 255.0
        lum = 0.2126 * g[:, :, 0] + 0.7152 * g[:, :, 1] + 0.0722 * g[:, :, 2]
        means.append(float(lum.mean()))
        stds.append(float(lum.std()))
        if prev is not None:
            diffs.append(float(np.abs(lum - prev).mean()))
        prev = lum
    checks = {
        "decoded_1170_frames": n == N and remainder == 0,
        "ffmpeg_exit_0": p.returncode == 0,
        "no_black_frames": sum(1 for m in means if m < 2.0 / 255.0) == 0,
        "no_blank_frames": sum(1 for m, s in zip(means, stds) if m < 2.0 / 255.0 or s < 2.0 / 255.0) == 0,
        "frame_mean_luma_floor_0_18": min(means) >= 0.18,
        "no_exact_duplicate_frames": sum(1 for d in diffs if d == 0.0) == 0,
        "no_flashy_frame_diffs": max(diffs) < 0.35 if diffs else False,
    }
    out = {
        "passed": all(checks.values()),
        "checks": checks,
        "decoded_frames": n,
        "min_mean_luma": round(min(means), 4) if means else None,
        "max_mean_luma": round(max(means), 4) if means else None,
        "min_diff": round(min(diffs), 5) if diffs else None,
        "max_diff": round(max(diffs), 5) if diffs else None,
        "ffmpeg_exit": p.returncode,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if out["passed"] else 1)

if __name__ == "__main__":
    main()
