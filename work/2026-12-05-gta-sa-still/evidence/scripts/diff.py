"""Compare a re-run with the master: how many pixels differ by more than 8/255 (REPRO-1)."""
import sys
import numpy as np
from PIL import Image

a = np.asarray(Image.open("final.png").convert("RGB")).astype(int)
b = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
if a.shape != b.shape:
    print("shape mismatch %s vs %s -> FAIL" % (a.shape, b.shape))
    sys.exit(1)
d = np.abs(a - b)
over = (d.max(axis=2) > 8).mean() * 100
txt = "\n".join([
    "REPRO-1  re-run of the documented chain into %s" % sys.argv[1],
    "  pixels                    %d" % (a.shape[0] * a.shape[1]),
    "  identical pixels          %.4f %%" % (100 * (d.max(axis=2) == 0).mean()),
    "  max channel difference    %d / 255" % d.max(),
    "  mean absolute difference  %.4f / 255" % d.mean(),
    "  pixels differing > 8/255  %.4f %%   (spec <= 1 %%)" % over,
    "  verdict                   %s" % ("PASS" if over <= 1.0 else "FAIL"),
])
print(txt)
open("repro/DIFF.txt", "w").write(txt + "\n")
