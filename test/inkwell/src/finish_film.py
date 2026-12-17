"""Rendered frames -> finished frames -> mp4.

  python finish_film.py [FRAMES_DIR] [OUT_MP4]
Defaults: out/frames -> out/final/f_####.png -> out/inkwell.mp4 (720x1280, 30 fps, H.264).
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import post

ROOT = Path(__file__).resolve().parents[1]
LOOK = dict(glow=0.12, glow_thresh=0.72, soften=0.6, grain=0.006, lift=0.0, warm=(1.02, 1.0, 0.965),
            sat=1.04, contrast=1.04, vignette=0.18, gain=0.80)


def one(args):
    src, dst, frame = args
    post.save(dst, post.finish(post.load(src), frame=frame, **LOOK))
    return frame


def main():
    frames = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/frames"
    out_mp4 = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "out/inkwell.mp4"
    final = frames.parent / "final"
    final.mkdir(parents=True, exist_ok=True)
    srcs = sorted(frames.glob("f_*.png"))
    jobs = [(s, final / s.name, int(s.stem[2:])) for s in srcs]
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(one, jobs))
    first = min(int(s.stem[2:]) for s in srcs)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(first),
                    "-i", str(final / "f_%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4)], check=True)
    print(out_mp4, len(srcs), "frames")


if __name__ == "__main__":
    main()
