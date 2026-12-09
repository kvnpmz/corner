"""grade_dir.py - apply the film's #FFB877 soft-light grade at 12 % to every PNG in a
folder.  Same maths as src/grade.py, batched over a process pool so the 900-frame master is
one pass in well under a minute.

usage: python3 src/grade_dir.py IN_DIR OUT_DIR [WORKERS]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

TINT = np.array([242.0, 234.0, 224.0]) / 255.0
A = 0.05

def softlight(v, g):
    d = np.where(v < 0.25, ((16 * v - 12) * v + 4) * v, np.sqrt(np.clip(v, 0, None)))
    return np.where(g <= 0.5, v - (1 - 2 * g) * v * (1 - v), v + (2 * g - 1) * (d - v))

# shot 4 (the bonnet-cam dialogue) is a brighter shot, graded brighter to taste (owner,
# 2026-12-08), not to the gate's p50/flat numbers: a gamma lift and a little more of the warm tint
LIFT = {"dialogue": (0.90, 0.08)}

def grade(arr, shot=None):
    v = arr / 255.0
    gamma, a = LIFT.get(shot, (1.0, A))
    v = v ** gamma
    out = (1 - a) * v + a * softlight(v, TINT.reshape((1, 1, 3)))
    return np.clip(np.round(out * 255), 0, 255).astype(np.uint8)

def shot_of():
    """frame file fNNNN (1-based) -> shot name, from blocking.json's shot boundaries"""
    b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blocking.json")))
    return {f + 1: s["name"] for s in b["shots"] for f in range(s["from"], s["from"] + s["dur"])}

SHOT = shot_of()

def one(job):
    src, dst = job
    img = np.asarray(Image.open(src).convert("RGB"))
    n = os.path.basename(src)
    shot = SHOT.get(int(n[1:5])) if n[:1] == "f" and n[1:5].isdigit() else None
    Image.fromarray(grade(img, shot)).save(dst, "PNG")
    return os.path.basename(dst)

def main():
    src, dst = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else (os.cpu_count() or 4)
    os.makedirs(dst, exist_ok=True)
    names = sorted(n for n in os.listdir(src) if n.endswith(".png"))
    jobs = [(os.path.join(src, n), os.path.join(dst, n)) for n in names]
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
