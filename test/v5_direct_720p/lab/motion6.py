"""Two delivered movies compared as they play: difference, frame-to-frame change and sharpness.

Usage: motion6.py A.mp4 B.mp4   (workspace Python, needs numpy)

Frame-to-frame change is the mean absolute difference between consecutive frames.  More of it
in B than in A, with the same motion, would mean B shimmers.  Sharpness is the mean absolute
difference between horizontal and vertical neighbours.
"""
import subprocess as sp
import sys

import numpy as np

W, H = 720, 1280


def frames(path):
    raw = sp.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                 capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def measures(movie):
    change = np.mean([np.abs(movie[i + 1].astype(np.int16) - movie[i]).mean() for i in range(len(movie) - 1)])
    sharp = np.mean([(np.abs(np.diff(f.astype(np.int16), axis=0)).mean()
                      + np.abs(np.diff(f.astype(np.int16), axis=1)).mean()) / 2 for f in movie])
    return float(change), float(sharp)


a, b = frames(sys.argv[1]), frames(sys.argv[2])
assert a.shape == b.shape
mse = np.mean([((y.astype(np.float64) - x) ** 2).mean() for x, y in zip(a, b)])
(ca, sa), (cb, sb) = measures(a), measures(b)
print(f"frames {len(a)}  psnr between them {10 * np.log10(255 ** 2 / mse):.2f} dB")
print(f"frame-to-frame change  A {ca:.4f}  B {cb:.4f}  B against A {100 * (cb / ca - 1):+.2f}%")
print(f"sharpness              A {sa:.4f}  B {sb:.4f}  B against A {100 * (sb / sa - 1):+.2f}%")
