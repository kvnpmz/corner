"""Small moving test. Retain the first pass before revising the skeleton."""
import numpy as np
import cv2
from model import Mesh, A
import look, tabby
from pathlib import Path

def study():
    root=Path(__file__).parent/'work/detail'
    root.mkdir(parents=True,exist_ok=True)
    l=look.Look(270)
    l.map('grain',np.ones((8,8,3)))
    cv2.setNumThreads(1)
    seq=[]
    for f in range(38):
        m=Mesh()
        tabby.cat(m,f,tabby.s(f,32,36))
        m.box([0,-.01,0],[4,.02,3],'bb9876')
        m.lathe([.333,0,.082],[(0,.088),(.067,.114),(.067,.096),(.01,.065),(.01,0)],'ffefcb',sides=24)
        imgs=[]
        for eye,target,fov in [([0,.29,2.08],[0,.54,0],46),([-.9,.65,.84],[-.19,.53,0],66)]:
            img=l.render([dict(mesh=m.pack())],(eye,target,fov))
            imgs.append(img[238:415, :, ::-1])
        seq.append(np.vstack(imgs))
    v=cv2.VideoWriter(str(root/'speedB.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),30,(270,354))
    for im in seq:v.write(im)
    v.release()
    print('triangles',sum(len(v) for v in m.pack().values())//3)
if __name__=='__main__':study()
