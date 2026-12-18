"""Expressway in metres of arc length. Translate world coordinates to the car's local frame before upload."""
from functools import lru_cache
import numpy as np
from model import Mesh,ry,A
from motion import ease

def distance(f):
    t=f/30
    return 17.5*t+1.6*np.sin(.59*t)+4.8*np.logaddexp(0,1.3*(t-24))-4.8*np.logaddexp(0,1.3*(t-29))

def heading(d):
    return .28*np.sin((d-350)/68)

def steering(f):
    return np.degrees(np.arctan(2.425*.28/68*np.cos((distance(f)-350)/68)))

s=np.arange(-210,1500,.1)
a=heading(s+.05)
X,Z=np.cumsum(.1*np.sin(a)),np.cumsum(.1*np.cos(a))
def path(d):
    return A([np.interp(d,s+.1,X),0.,np.interp(d,s+.1,Z)])
def relative(f):
    d=distance(f)
    return path(d),ry(np.degrees(heading(d)))

def card(m,x,y,z,w,h,ang,tex,tint='ffffff'):
    with m.at(A([x,y,z]),ry(ang)):
        m.quad([[-w/2,0,0],[w/2,0,0],[w/2,h,0],[-w/2,h,0]],tint,tex,spec=-15)

@lru_cache(None)
def tile(i):
    m=Mesh()
    rng=np.random.default_rng(2027+i)
    for z in range(0,36,6):
        def lane(x1,x2,color,y=.0,length=6):
            m.quad([[x1,y,z],[x2,y,z],[x2,y,z+length],[x1,y,z+length]],color,'metal',tile=((x2-x1)*.34,length*.34),spec=-11)
        lane(-6,8,'686876')
        lane(-2.9,-2.74,'f9ecd4',.009)
        lane(5.83,6.0,'e7b848',.009)
        if z%12==0:lane(1.87,2.035,'fff7e2',.009,3.8)
        for side in (-1,1):
            x=-4 if side==-1 else 7
            m.box([x,.32,z+3],[.44,.68,5.996],'cdbdaa','plaster',spec=-12)
            m.box([x,.71,z+3],[.54,.12,6],'e1d3ac','metal',spec=-12)
            m.box([x-side*.24,.49,z+1],[.06,.115,.26],'ffb14d','metal',spec=-12)
            lane(x,x+side*35,'95a04e',-.12)
            if z%12==0:
                card(m,x+side*1,.05,z+6,12.12,2.0,90,'hedge')
                for j in [0,1]:
                    height=rng.uniform(5.4,9.3)*(1+j*.35)
                    xx=x+side*(rng.uniform(2.3,4.2)+j*9)
                    zz=z+3+5*j+rng.uniform(-2,2)
                    angle=rng.uniform(-58,-26)
                    for k in range(2):
                        card(m,xx,-.12,zz,height*.91,height,angle+k*90,'oak'+str((k+j+i+z//12)%3),['fef4bd','ccd4ac'][j])
        if z==12:
            m.box([-4,3.6,z],[.105,7.2,.105],'475268','metal',spec=-12)
            m.box([-3.12,7.13,z],[1.84,.11,.11],'474154','metal',spec=-12)
            m.box([-2.14,7.09,z],[.89,.16,.36],'d2b483','metal',spec=-12)
    for side in (-1,1):
        for j in range(3):
            x=side*rng.uniform(23,39)
            z=6+j*12
            h=rng.uniform(6,19)
            m.box([x,h/2-.2,z],[10,h,10],'ac9d89','plaster',spec=-12)
            for y in np.arange(3,h-1,2.4):
                m.box([x-side*5,y,z],[.1,1.5,9.9],'475777','metal',spec=-12)
            m.box([x,h,z],[10.5,.4,10.5],'cf9974','plaster',spec=-12)
    if i%4==0:
        m.box([18,12,16],[3,24,3],'f3d9b0','plaster',spec=-12)
        for y,w,h,c in [(20,6,.58,'846f68'),(22,5,3,'616979'),(23.6,6,.9,'fff6d8'),(25,.22,4,'484653')]:
            m.box([18,y,16],[w,h,w],c,'metal',spec=-12)
    parts=m.pack()
    for name,v in parts.items():
        # Project the paired planes as a single rigid object about their shared trunk.
        if name.startswith('oak'):
            for q in v.reshape(-1,6,12):
                z=float(q[:,2].mean())
                d=z+36*i
                basis=ry(np.degrees(heading(d)))
                q[:,:3]=(q[:,:3]-[0,0,z])@basis.T+path(d)
                q[:,3:6]=q[:,3:6]@basis.T
            continue
        u=v[:,2]+i*36
        theta=heading(u)
        x=v[:,0].copy()
        v[:,0]=np.interp(u,s+.1,X)+x*np.cos(theta)
        v[:,2]=np.interp(u,s+.1,Z)-x*np.sin(theta)
    return parts

def scene(f):
    p,R=relative(f)
    center=int(distance(f)//36)
    groups={}
    for i in range(center-3,center+4):
        for name,v in tile(i).items():
            groups.setdefault(name,[]).append(v)
    for name,blocks in groups.items():
        v=np.vstack(blocks)
        v[:,:3]=(v[:,:3]-p)@R
        v[:,3:6]=v[:,3:6]@R
        groups[name]=v
    return groups
