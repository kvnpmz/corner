"""Paint broken silhouettes at texel scale, on transparent cards."""
from PIL import Image,ImageDraw
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
import moderngl as gl
from model import A

@lru_cache(None)
def paint(seed):
    tree=seed!=0
    w,h=(384,448) if tree else (768,128)
    img=Image.new('RGBA',(w,h))
    pen=ImageDraw.Draw(img)
    rng=np.random.default_rng(815+seed)
    u=rng.uniform
    patches=[]
    def limb(p,q,r):
        x,y=p
        a,b=q
        pen.polygon([(x-r,y),(x+r,y),(a+r*.55,b),(a-r*.57,b)],'#48312d')
        pen.polygon([(x+r*.1,y),(x+r*.8,y),(a+r*.51,b),(a,b)],'#986a40')
    if tree:
        limb((192,455),(190,242),14)
        limb((190,254),(201,139),8)
        for j in range(13):
            x=(j%2*2-1)*u(52,137)
            y=65+abs(x)*.68+u(-14,88)
            mid=(192+x*.52,y+u(8,45))
            limb((191,min(y+u(70,110),321)),mid,u(4,8))
            limb(mid,(192+x,y),4)
            for _ in range(6):
                patches.append((192+x+u(-20,20),y+u(-31,11),u(22,46)))
        for _ in range(74):
            x=u(-106,106)
            patches.append((192+x,u(59,184)+abs(x)*.28,u(21,46)))
    else:
        for i in range(-4,70):
            for level in range(4):
                patches.append((i*12,level*30+u(39,51)+5*np.sin(i*.61),u(20,32)))
    colors=A([[41,56,35],[60,79,41],[86,107,48],[123,141,54],[161,171,69],[201,194,88]])
    for x,y,r in sorted(patches,key=lambda v:-v[1]):
        k=int(rng.integers(0,3))
        pen.ellipse([x-.74*r,y-.5*r,x+.76*r,y+.57*r],fill=tuple(colors[k]))
        for _ in range(92):
            dx,dy=u(-1,1,2)
            if dx*dx+dy*dy>1:continue
            px,py=x+dx*r,y+dy*r*.76
            level=int(np.clip(k+u(-.75,2)-dy*1.52+dx*.42,0,5))
            l=u(3,10)
            a=u(-2.8,.4)
            vx,vy=np.cos(a)*l,np.sin(a)*l
            pen.polygon([(px,py),(px+.49*vx-.28*vy,py+.49*vy+.28*vx),(px+vx,py+vy),(px+.35*vx+.23*vy,py+.35*vy-.23*vx)],fill=tuple(colors[level]))
    v=np.array(img)
    mask=v[:,:,3]==0
    indices=distance_transform_edt(mask,return_distances=False,return_indices=True)
    rgb=v[tuple(indices)][:,:,:3].astype(float)
    v[:,:,:3]=np.clip(.76*rgb+.24*gaussian_filter(rgb,(1.6,1.6,0))+rng.normal(0,3,(h,w,1)),0,255)
    return v

def upload(scope):
    for i,name in enumerate(('hedge','oak0','oak1','oak2')):
        v=paint(i)
        tex=scope.ctx.texture(v.shape[1::-1],4,v[::-1].copy().tobytes())
        tex.repeat_x=tex.repeat_y=False
        scope._store(name,tex,(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR))
