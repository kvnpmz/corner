"""Check the new tux and stance independently of the edit."""
import play
from characters import perform, formal
from PIL import Image
import numpy as np
from model import A, Mesh
from readings import V
play.make_cast(reuse_maps=True)
play.open_stage(360,0)
man=formal.fit(play.cast['M'])
ims=[]
for i in range(3):
    p=perform.pose(perform.row(y=.99,seat=0,lx=.274,ly=.943,lz=.14,rx=-.276,ry=.943,rz=.14,yaw=-6),0)
    m=Mesh()
    man.draw(m,p)
    layer=dict(mesh=m.pack(),bind=man.bind,uniforms=dict(anchor=p["S"],speech=0))
    print(p["H"],p["S"],p["P"]["foot.L"])
    a=[([0,1.3,3],[0,1,.1],39),([.45,1.75,1.2],[0,1.61,.15],34),([.09,1,1.3],[0,.8,.15],36)][i]
    cams=(A(a[0]),A(a[1]),a[2])
    ims.append(play.scope.render([layer],cams,dict(cabin=2,mode=0,time=0)))
Image.fromarray(np.hstack(ims)).save(V/"fit.jpg",quality=95)
