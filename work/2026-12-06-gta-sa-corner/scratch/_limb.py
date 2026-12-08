
import numpy as np
from PIL import Image
def crop(p, box=(150,80,390,760)):
    a=Image.open(p).convert("RGB").crop(box)
    return np.asarray(a).astype(np.int16)
base="out/p_nothing/frame-00000.png"
for case in ["p_fix_all","p_joints_sibling","p_fix_joints_sib"]:
    for fr in [0,9,18,27]:
        a=crop("out/%s/frame-%05d.png"%(case,fr))
        b=crop(base)
        d=np.abs(a-b)
        print("%-16s f%-2d vs rest: changed px=%6d (%.2f%%) max=%3d"%(case,fr,int((d.sum(2)>0).sum()),100*(d.sum(2)>0).mean(),d.max()))
    print()
