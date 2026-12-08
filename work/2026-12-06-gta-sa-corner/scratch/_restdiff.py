
import sys, numpy as np
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)
import glob
base = "out/p_nothing/frame-00000.png"
b = load(base)
for t in ["p_nothing","p_ibm_identity","p_joints_sibling","p_fix_joints","p_fix_joints_sib","carl_none"]:
    try:
        a = load("out/%s/frame-00000.png" % t)
        d = np.abs(a-b)
        print("%-20s frame0 vs p_nothing: max=%3d  differing=%6d (%.3f%%)" % (t, d.max(), int((d.sum(2)>0).sum()), 100*(d.sum(2)>0).mean()))
    except Exception as e: print(t, e)
