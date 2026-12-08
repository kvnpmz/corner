
import numpy as np
from PIL import Image
def L(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)
pairs = [("p_joints_sibling",0,"oracle_t00"),("p_joints_sibling",9,"oracle_t09"),
         ("p_joints_sibling",18,"oracle_t18"),("p_joints_sibling",27,"oracle_t27"),
         ("p_fix_joints_sib",0,"oracle_t00"),("p_fix_joints_sib",9,"oracle_t09"),
         ("p_fix_joints_sib",18,"oracle_t18"),("p_fix_joints_sib",27,"oracle_t27")]
for case, fr, orc in pairs:
    a = L("out/%s/frame-%05d.png" % (case, fr)); b = L("out/%s/frame-00000.png" % orc)
    d = np.abs(a-b)
    print("%-18s f%-2d vs %-12s  max=%3d  differing=%6d (%.3f%%)" % (case, fr, orc, d.max(), int((d.sum(2)>0).sum()), 100*(d.sum(2)>0).mean()))
print()
for orc in ["oracle_t00","oracle_t09","oracle_t18","oracle_t27"]:
    a = L("out/%s/frame-00000.png" % orc); b = L("out/p_nothing/frame-00000.png")
    d=np.abs(a-b); print("%-12s vs rest: differing=%6d (%.3f%%) max=%d" % (orc, int((d.sum(2)>0).sum()), 100*(d.sum(2)>0).mean(), d.max()))
