"""grade_dir.py - apply the film's #FFB877 soft-light grade at 12 % to every PNG in a
folder.  Same maths as src/grade.py, batched over a process pool so the 900-frame master is
one pass in well under a minute.

usage: python3 src/grade_dir.py IN_DIR OUT_DIR [WORKERS]
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

TINT = np.array([242.0, 234.0, 224.0]) / 255.0  # #F2EAE0 (neutral-warm, overcast)
A = 0.05


def softlight(v, g):
    d = np.where(v < 0.25, ((16 * v - 12) * v + 4) * v, np.sqrt(np.clip(v, 0, None)))
    return np.where(g <= 0.5, v - (1 - 2 * g) * v * (1 - v), v + (2 * g - 1) * (d - v))


def grade(arr):
    v = arr / 255.0
    out = (1 - A) * v + A * softlight(v, TINT.reshape((1, 1, 3)))
    return np.clip(np.round(out * 255), 0, 255).astype(np.uint8)


def one(job):
    src, dst = job
    img = np.asarray(Image.open(src).convert("RGB"))
    Image.fromarray(grade(img)).save(dst, "PNG")
    return os.path.basename(dst)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else (os.cpu_count() or 4)
    os.makedirs(dst, exist_ok=True)
    names = sorted(n for n in os.listdir(src) if n.endswith(".png"))
    jobs = [(os.path.join(src, n), os.path.join(dst, n)) for n in names]
    # Re-grade EVERY frame, every build.  This used to skip outputs that already existed so an
    # interrupted run could resume, and the cost of that was a silently stale master: the
    # upscale step deletes and rewrites out/up/*, but this step saw 900 files already in
    # out/graded and graded none of them, so the encode shipped a grade from an earlier build.
    # It presented exactly as a look fix "not working" - the probe (which writes its own
    # graded stills) measured the new grade while the master measured the old one, and the gate
    # numbers disagreed with each other by 20 points of dE.  A resume optimisation is not worth
    # a build that can lie; a full pass is ~30 s.
    stale = [d for _, d in jobs if os.path.exists(d)]
    if stale:
        print(f"replacing {len(stale)} previously graded frames", flush=True)
    print(f"grading {len(jobs)} frames with {workers} workers", flush=True)
    with Pool(workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(one, jobs, chunksize=8), 1):
            if i % 200 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)
    total = len([n for n in os.listdir(dst) if n.endswith(".png")])
    if total != len(jobs):
        raise SystemExit(f"graded {total} frames, expected {len(jobs)}")
    print(f"graded: {total} frames in {dst}")


if __name__ == "__main__":
    main()
