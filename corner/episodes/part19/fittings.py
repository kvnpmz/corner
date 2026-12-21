"""Small, repeatable coverage tests, with the actual compiled performance."""
import sys
import numpy as np
from PIL import Image
import play,staging
from model import A
def run(w,rows):
    play.data();play.make_cast(reuse_maps=True);staging.stage(w,4 if w>=360 else 0)
    h=w*16//9; out=Image.new('RGB',(w*len(rows[0][0]),h*len(rows)))
    for i,(frames,lens) in enumerate(rows):
        for j,f in enumerate(frames):
            camera=(A(lens[:3]),A(lens[3:6]),lens[6]) if lens else play.lenses[f]
            im=Image.fromarray(staging.expose(f,play.prepare(f),camera))
            out.paste(im,(w*j,h*i))
    out.save(play.HERE/'work/detail/angles.jpg',quality=94)
if __name__=='__main__':
    run(180,[([132,150,217,233,237],[.124,.891,.148,.453,.762,-.017,56]),
             ([971,998,1018,1031,1041],[.45,1.216,.176,.776,1.072,.058,54]),
             ([1055,1065,1083,1095,1117],[.684,1.236,.09,.805,1.041,.02,73]),
             ([1163,1181,1198,1210,1234],[.23,.985,.201,.40,.765,-.02,53]),
             ([712,876,1100,1287,1538],None)])
