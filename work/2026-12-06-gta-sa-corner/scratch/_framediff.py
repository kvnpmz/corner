
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob(sys.argv[1] + "/frame-*.png"))
a0 = np.asarray(Image.open(files[0]).convert("RGB")).astype(np.int16)
print("frame 0 vs each later frame: max|diff| and count of differing pixels (of %d)" % a0.size)
for f in files[1:]:
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.int16)
    d = np.abs(a - a0)
    print("  %-18s max=%3d  differing=%7d  frac=%.4f" % (f.split("/")[-1], d.max(), int((d.sum(axis=2)>0).sum()), (d.sum(axis=2)>0).mean()))
