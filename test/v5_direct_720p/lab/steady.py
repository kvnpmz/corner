"""How steady an encode is: each delivered movie against the frames it was made from.

Usage: steady.py LABEL=MOVIE.mp4=FRAMES.rgb [LABEL=MOVIE.mp4=FRAMES.rgb ...]   (workspace Python)

The frames are converted to yuv420p as the engine's encoder command does, and the luma of each
decoded frame is set against it.  An encoder that flickers leaves an error that changes from
frame to frame, or a quality that steps between picture types.  Changes are taken inside shots.
"""
import subprocess as sp
import sys

import numpy as np

N, H, W = 300, 1280, 720
SHOTS = [0, 26, 67, 114, 156, 208, 268, 300]
PAIRS = [t for a, b in zip(SHOTS, SHOTS[1:]) for t in range(a + 1, b)]


def luma(*source):
    raw = sp.run(["ffmpeg", "-v", "error", *source, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                 capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(N, H * W * 3 // 2)[:, :H * W].reshape(N, H, W)


def kinds(path):
    out = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=pict_type",
                  "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.split()
    return [k.strip(",") for k in out]


for item in sys.argv[1:]:
    label, movie, frames = item.split("=")
    shown = luma("-i", movie)
    given = luma("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", frames,
                 "-vf", "scale=out_color_matrix=bt709,format=yuv420p")
    error = [shown[t].astype(np.float32) - given[t] for t in range(N)]
    psnr = np.array([10 * np.log10(255 ** 2 / (e ** 2).mean()) for e in error])
    size = np.mean([np.abs(e).mean() for e in error])
    moves = np.mean([np.abs(error[t] - error[t - 1]).mean() for t in PAIRS])
    step = np.abs(np.diff(psnr))[[t - 1 for t in PAIRS]]
    types = kinds(movie)
    by = " ".join(f"{k} {psnr[[i for i, x in enumerate(types) if x == k]].mean():.2f}" for k in "IPB")
    print(f"{label:28s} error {size:.3f} levels, changing {moves:.3f} from frame to frame.  PSNR-Y {psnr.mean():.2f} dB, "
          f"lowest {psnr.min():.2f}, by picture type {by}, mean step between frames {step.mean():.2f} dB")
