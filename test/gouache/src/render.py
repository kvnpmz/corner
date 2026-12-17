"""Render stills or the full shot.

Usage:
  python src/render.py 540 0 60 120     # preview stills at width 540
  python src/render.py                  # full 165-frame clip at 1080 -> 720x1280
"""
import subprocess
import sys
import time
from pathlib import Path

import cv2 as cv

import stage

ROOT = Path(__file__).resolve().parents[1]


def main():
    start = time.monotonic()
    proof = ROOT / "proof"
    proof.mkdir(exist_ok=True)
    if len(sys.argv) > 1:
        w = int(sys.argv[1])
        draw = stage.build(w)
        for a in sys.argv[2:]:
            f = int(a)
            im = draw(f)
            cv.imwrite(str(proof / f"f{w}_{f:03d}.png"), im[:, :, ::-1])
            print(f, round(time.monotonic() - start, 2), flush=True)
        return

    draw = stage.build(1080)
    target = ROOT / "Hearthlight.mp4"
    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "720x1280", "-framerate", "30",
        "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-threads", "4",
        "-movflags", "+faststart", str(target),
    ]
    n = 165
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for f in range(n):
            frame = draw(f)
            pipe.stdin.write(frame.tobytes())
            if f % 15 == 0:
                print(f, round(time.monotonic() - start, 2), flush=True)
        pipe.stdin.close()
        if pipe.returncode:
            raise SystemExit(pipe.returncode)
    print(target, round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    main()
