"""The wall and the personal monitor have one clock. The hole is physical."""
from directions import when,COLUMNS
from motion import ease, mix, pulse
from model import A,rx,ry,rz
import numpy as np
import marv_pistol

MON=A([-.20,1.021,1.02])
TARGET=MON+A([-.55*550/1200,.55*402/1200,0])
GRIP=A([-.163,.055,.03])
REST=A([-.167,.77,.522])
KEYS=(1706,1714,1720,1731,1737,1745,1752,1765)
CHANGE=(315,768,899,1167,1550)

def inputs():
    return marv_pistol.inputs()+["library/vehicles/pink_coupe/v1/"+n+".glsl" for n in ("actors","coupe")]

def profile(f):
    return "4321HF"[sum(f>=i for i in CHANGE)]

def distance(f):
    return 1.8*(max(0,f-1495)/30)**2

def door(f):
    return 61*(1-ease(f,1459,1478))

def camera(f,shot):
    if shot["id"]=="wall":
        a=ease(f,6,60)
        return mix([0,3.81,-.16],[0,2.66,1.58],a),mix([0,3.57,-6],[0,3.042,-6],a),66-4*a
    if shot["id"]=="ride":
        d=distance(f)
        return [-.25,1.436,5.99+.479*d],[.01,1.015,d],34
    u=ease(f,1369,1420)
    return [.1,1.38,2.76+.52*u],[.015,1.2+.153*u,1.28*u],48

def prop(name,f):
    # The grip is fixed to the wrist through the draw. Align the bore, not the thumb.
    if name!="pistol": raise KeyError(name)
    R0=ry(-102)@rx(-90)
    if not 673<f<729:return REST,R0
    u=ease(f,673,699)
    snap=ease(f,709,711)-ease(f,711,720)
    wrist=A([-.017,1.107,.36])
    p=TARGET-wrist
    b=A(marv_pistol.MUZZLE)-GRIP
    az=np.degrees(np.arctan2(-p[2],p[0])+np.arcsin(b[2]/np.linalg.norm(p[[0,2]])))
    el=np.degrees(np.arctan2(p[1],(ry(az).T@p)[0])-np.arcsin(b[1]/np.sqrt(p@p-b[2]**2)))
    R=ry(-102+(az+102)*u)@rz(el*u+12*snap)@rx(-90*(1-u))
    at=mix(REST+R0@GRIP,wrist,u)+A([.025,.085,-.077])*np.sin(u*np.pi)-.047*snap*R[:,0]
    return at-R@GRIP,R
