"""scratch/_seatprobe7.py - addendum: where each owned bone's vertices really go (Y-up, +z fwd).

_seatprobe6 read the head's 'lo/hi' as (head y .. hip y) because a nearby stem holds the hip's
min and another holds the head's max.  This prints, per bone, the owned box in the pose, before and
after the hip drop, so the knee/foot/head placement can be read line by line.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "kit"))
from _seatprobe import SPECS
from _seatprobe5 import owner_stats
from _seatprobe6 import CAND
from cast import Figure

if __name__ == "__main__":
    for who in ("driver", "carl"):
        f = Figure(**SPECS[who])
        for nm, a in CAND.items():
            V, s = owner_stats(f, a)
            dz = 0.27 - 0.92
            print("== %s %s  (dz %+.3f)" % (who, nm, dz))
            for b in ("head", "spine", "thigh.L", "shin.L", "foot.L"):
                if b not in s:
                    print("   %-8s (no owned verts)" % b)
                    continue
                lo, hi = s[b]["lo"], s[b]["hi"]
                print("   %-8s y %+.3f..%+.3f  z %+.3f..%+.3f   (dropped y %+.3f..%+.3f)"
                      % (b, lo[1], hi[1], lo[2], hi[2], lo[1] + dz, hi[1] + dz))
