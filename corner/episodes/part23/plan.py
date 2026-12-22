"""Plan study. Metres, apartment negative Z. The bright stitch leads the foot."""
import numpy as np
from PIL import Image,ImageDraw
def board(yaw,x,z):
    im=Image.new("RGB",(340,480),"#283841")
    d=ImageDraw.Draw(im)
    t=np.radians(yaw)
    def point(u,v):
        return (170+212*(x+np.cos(t)*u+np.sin(t)*v),96-212*(z+np.cos(t)*v-np.sin(t)*u))
    for s in [1,-1]:
        d.rectangle(sorted([(170+s*.47*212,80),(170+s*212,112)],key=lambda p:p[0]) if s>0 else (0,80,70,112),'#ede3c8')
    for a,b,c,e,col in [(-.43,-1.16,.43,1.16,'#983038'),(-.42,-1.16,-.18,1.16,'#671e28'),(-.21,.9,.43,1.16,'#be5141'),(.37,.96,.455,1.03,'#351a17'),(.40,1.07,.43,1.09,'#ffda23')]:
        d.polygon([point(i,j) for i,j in [(a,b),(a,e),(c,e),(c,b)]],col)
    return im
if __name__=='__main__':
    Image.fromarray(np.hstack([np.asarray(board(*a)) for a in [(4,-.03,-1.1),(4,-.03,-1.075),(0,0,-1.25),(0,0,-.86)]])).save('work/detail/plan.jpg')
