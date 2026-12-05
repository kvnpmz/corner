#!/workspace/venv/bin/python
"""Numeric gate for a delivered film: declared size, duration, fps and frame count.

Usage: numeric_check.py PROJECT

Reads film.json (width, height, fps, duration) and decodes final.mp4, then checks the decode is clean:
declared frames, no black or blank frames, a minimum mean luma, no duplicate frames, no flash-sized
jumps. No film shape is assumed: the numbers come from the film, not from the gate.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    film = json.loads((root / "film.json").read_text())
    video = root / "final.mp4"
    W, H = int(film.get("width", 1080)), int(film.get("height", 1920))
    FPS = int(film.get("fps", 30))
    N = int(round(float(film["duration"]) * FPS))
    OUT = root / "frames" / "numeric.json"

    cmd = ["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    raw = p.stdout
    frame_bytes = W * H * 3
    n = len(raw) // frame_bytes
    remainder = len(raw) % frame_bytes
    means, stds, diffs = [], [], []
    prev = None
    for i in range(n):
        a = np.frombuffer(raw[i * frame_bytes:(i + 1) * frame_bytes], dtype=np.uint8)
        g = a.reshape(H, W, 3).astype(np.float32) / 255.0
        lum = 0.2126 * g[:, :, 0] + 0.7152 * g[:, :, 1] + 0.0722 * g[:, :, 2]
        means.append(float(lum.mean()))
        stds.append(float(lum.std()))
        if prev is not None:
            diffs.append(float(np.abs(lum - prev).mean()))
        prev = lum
    checks = {
        "decoded_declared_frames": n == N and remainder == 0,
        "ffmpeg_exit_0": p.returncode == 0,
        "no_black_frames": sum(1 for m in means if m < 2.0 / 255.0) == 0,
        "no_blank_frames": sum(1 for m, s in zip(means, stds) if m < 2.0 / 255.0 or s < 2.0 / 255.0) == 0,
        "frame_mean_luma_floor_0_18": (min(means) >= 0.18) if means else False,
        "no_exact_duplicate_frames": sum(1 for d in diffs if d == 0.0) == 0,
        "no_flashy_frame_diffs": (max(diffs) < 0.35) if diffs else False,
    }
    out = {
        "passed": all(checks.values()),
        "checks": checks,
        "declared_frames": N,
        "decoded_frames": n,
        "min_mean_luma": round(min(means), 4) if means else None,
        "max_mean_luma": round(max(means), 4) if means else None,
        "min_diff": round(min(diffs), 5) if diffs else None,
        "max_diff": round(max(diffs), 5) if diffs else None,
        "ffmpeg_exit": p.returncode,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if out["passed"] else 1)


if __name__ == "__main__":
    main()
