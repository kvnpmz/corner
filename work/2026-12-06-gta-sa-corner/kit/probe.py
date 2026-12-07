"""probe.py - render a few frames the way the master is made, and measure them.

A full build is 900 frames; a look fix needs three.  This runs the same three steps the
master takes (raea at 540x960 -> lanczos 720x1280 -> the film's grade) on the frames asked
for, then prints the metric vector and the palette dE for each, so a change to a texture, a
palm or a camera is measured in seconds instead of minutes.

usage:
    python3 kit/probe.py [FRAME...]            (default: 60 400 700)
    python3 kit/probe.py --raw 60              (keep the un-graded frame too)
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import grade      # noqa: E402
import metrics    # noqa: E402
import palette    # noqa: E402
import composition  # noqa: E402

RAEA = "/workspace/tools/raea-dist/raea/bin/raea"


def one(frame):
    raw = os.path.join(ROOT, "stills", "probe", "raw-%04d.png" % frame)
    big = os.path.join(ROOT, "stills", "probe", "up-%04d.png" % frame)
    grd = os.path.join(ROOT, "stills", "probe", "gr-%04d.png" % frame)
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    subprocess.run([RAEA, "render", "edit.tsx", "-o", raw, "--w", "540", "--h", "960",
                    "--fps", "30", "--frame", str(frame), "--quality", "master"],
                   cwd=ROOT, capture_output=True)
    if not os.path.exists(raw):
        raise SystemExit("render produced no frame %d" % frame)
    Image.open(raw).convert("RGB").resize((720, 1280), Image.LANCZOS).save(big)
    Image.fromarray(grade.grade(np.asarray(Image.open(big).convert("RGB")))).save(grd)
    return grd


def report(path):
    v = metrics.vector(path)
    # composition comes from kit/composition.py: the subject is found by the cast's own declared
    # garment colours, so the number is reproducible and 0.0 means "no subject in frame".
    import numpy as np
    from PIL import Image as _I
    arr = np.asarray(_I.open(path).convert("RGB")).astype(np.float32)
    sh, sx, sw = composition.subject(arr)
    v["subj_h"], v["subj_x"] = round(sh, 3), round(sx, 3)
    v["horizon"] = round(composition.horizon_row(arr), 3)
    m = palette.measure(path)
    print("%-10s flat %.3f  sat %.3f  sky %s  steps %5.1f %s"
          % (os.path.basename(path), v["flat"], v["sat_mean"], v["sky"],
             v["sky_steps"], v["sky_slices"]))
    print("           subj_h %.3f  subj_x %.3f  horizon %.3f  p50 %.0f  hf %.1f"
          % (v["subj_h"], v["subj_x"], v["horizon"], v["p50"], v["hf"]))
    for name, key in (("sky_top", "sky_day_top"), ("asphalt", "asphalt"),
                      ("foliage", "foliage")):
        rgb = m[name]
        if rgb is None:
            print("           %-8s (not in frame)" % name)
            continue
        print("           %-8s %s  ref %s  dE %5.1f"
              % (name, palette.hexs(rgb), palette.target(key),
                 palette.dE(rgb, palette.C(palette.target(key)))))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    frames = [int(a) for a in args] or [60, 400, 700]
    for f in frames:
        report(one(f))


if __name__ == "__main__":
    main()
