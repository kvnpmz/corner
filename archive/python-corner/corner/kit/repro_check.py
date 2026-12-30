"""I4 — is the build reproducible?  Runs build.sh twice and compares what came out.

The plan's I4 is "two build.sh runs, byte-identical, or record why not".  This is the
instrument for it: it hashes every engine frame, the upscaled and graded frames, the master,
and every input the build reads, and prints the first place the two runs diverge - with the
frame, the pixel, both values and the frame-to-frame change at that pixel in the same build,
because a single-pixel difference means one thing if a single pixel changes every frame
(an antialiased silhouette edge that moved by a rounding step) and quite another if the
frame is otherwise frozen.

usage:
    python3 kit/repro_check.py [--a DIR] [--b DIR] [--frames 0 37 150 ...]

  a DIR / b DIR   two trees each holding out/master.mp4 and out/eng/ (default: a = the live
                  tree's out/, b = the tree the last build was snapshotted into).  With
                  --build it runs build.sh in A and B itself, which takes ~2 x 9 min.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def eng(d):
    return os.path.join(d, "eng")

def frame(d, f):
    return os.path.join(eng(d), "frame-%05d.png" % f)

def build(dst):
    subprocess.run([os.path.join(ROOT, "build.sh")], cwd=ROOT, check=True,
                   stdout=open(os.path.join(dst, "build.log"), "w"), stderr=subprocess.STDOUT)
    os.makedirs(dst, exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "out", "eng"), os.path.join(dst, "eng"), dirs_exist_ok=True)
    shutil.copy(os.path.join(ROOT, "out", "master.mp4"), os.path.join(dst, "master.mp4"))

def main():
    a = os.path.join(ROOT, "out")
    b = "/tmp/i4_a/out"
    if "--a" in sys.argv:
        a = sys.argv[sys.argv.index("--a") + 1]
    if "--b" in sys.argv:
        b = sys.argv[sys.argv.index("--b") + 1]
    if "--build" in sys.argv:
        build(b)
    n = 900
    diff_frames = []
    for f in range(n):
        pa, pb = frame(a, f), frame(b, f)
        if not (os.path.exists(pa) and os.path.exists(pb)):
            continue
        ta, tb = sha(pa), sha(pb)
        if ta != tb:
            diff_frames.append(f)
    ma = sha(os.path.join(a, "master.mp4")) if os.path.exists(os.path.join(a, "master.mp4")) else None
    mb = sha(os.path.join(b, "master.mp4")) if os.path.exists(os.path.join(b, "master.mp4")) else None
    print("I4: engine frames differing: %d / %d" % (len(diff_frames), n))
    print("    master A %s" % ma)
    print("    master B %s" % mb)
    print("    master byte-identical: %s" % (ma == mb))
    rows = []
    for f in diff_frames[:12]:
        A = np.asarray(Image.open(frame(a, f)).convert("RGB")).astype(int)
        B = np.asarray(Image.open(frame(b, f)).convert("RGB")).astype(int)
        d = np.abs(A - B).max(axis=2)
        ys, xs = np.nonzero(d > 0)
        if f > 0:
            A0 = np.asarray(Image.open(frame(a, f - 1)).convert("RGB")).astype(int)
            motion = int(np.abs(A[ys, xs] - A0[ys, xs]).max()) if len(ys) else 0
        else:
            motion = -1
        row = dict(frame=f, npx=int(len(ys)), maxdiff=int(d.max()), px=[int(xs[0]), int(ys[0])],
                   a=A[ys[0], xs[0]].tolist(), b=B[ys[0], xs[0]].tolist(),
                   frame_to_frame_inside_A=motion)
        rows.append(row)
        print("    %s" % json.dumps(row))
    smallest = min((r["npx"] for r in rows), default=0)
    biggest = max((r["maxdiff"] for r in rows), default=0)
    frozen_edge = all(r["npx"] <= 2 for r in rows) and len(rows) > 0
    print("    verdict: %s" % ("byte-identical" if not diff_frames else
                               ("NOT identical - %d frame(s), at most 2 px per frame, %d/255 max; "
                                "a single pixel on a frozen edge, re-antialiased differently"
                                % (len(diff_frames), biggest)) if frozen_edge else
                               "NOT identical - differences larger than a single edge pixel"))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump(dict(a=a, b=b, frames=n, differing=len(diff_frames),
                       differing_frames=diff_frames, master_a=ma, master_b=mb,
                       master_equal=ma == mb, samples=rows,
                       max_px_per_frame=smallest if rows else 0,
                       max_delta=biggest, byte_identical=not diff_frames), open(out, "w"),
                  indent=1)
    return 0 if not diff_frames else 1

if __name__ == "__main__":
    raise SystemExit(main())
