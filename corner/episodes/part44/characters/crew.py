"""Two tired men in rolled balaclavas and heavy ribbed jumpers."""
import numpy as np
from ensemble import men, marv, formal, suit
from ensemble.men import build, pose
from model import A, col, ry, rz

men.SEED.update(A=4401,B=4402)
DESIGN = marv.DESIGN
DYE = {"A":"38445a", "B":"532f39"}


def paint(key):
    men.shared()
    men.wear(key,dict(formal.DUTY,cloth="222332",stripe="302f40",collar="202736",shirt="25303c"))
    rng=np.random.default_rng(men.SEED[key])
    y,x=np.mgrid[:256,:512]
    rib=.91+.065*np.sin(x*.94+y*.03)+.036*np.cos(y*2.05)
    men.LIBRARY[key+"front"]=col(DYE[key])*(rib+rng.normal(0,.064,x.shape))[:,:,None]
    return dict(eye=men.series_eye("D"),bind=dict(portrait="paint",cloth=key+"weave",skin="flesh",key=key+"key"))


def cast(key,materials):
    maps=dict(marv.DESIGN["maps"],coat=key+"front",legs=key+"weave")
    man=men.cut(key,materials,dict(marv.DESIGN,maps=maps),marv.CROWN,1)
    man.design.update(crown=None,tie=None,ring=False,cuffs=suit.cuffs(DYE[key]),
                      band=dict(man.design["band"],colour=DYE[key]))
    man.hair=lambda m,t:None
    face=man.d["base"].copy()
    x,y,z=face.copy().T
    face[:,0]*=1+(.14 if key=="A" else -.06)*np.exp(-((y+.066)/.045)**2)
    face[:,2]+=(.006 if key=="A" else .012)*np.exp(-((y+.039)/.021)**2-(x/.019)**2)*np.clip(z*16,0,1)
    man.d["base"]=face
    return man


def dress(m,man,p):
    man.dress(m,p)
    a=man.key=="A"
    with m.at(p["H"],p["R"]["head"]):
        t=np.arange(40)*np.pi/20
        def wool(rows,c):
            rings=[np.stack([w*np.sin(t),t*0+y,d*np.cos(t)-7],1) for w,y,d in rows]
            m.rings(A(rings)*.001,c,"rib",.58,63,(2.6,.86))
        wool([(98,24,112),(104,60,121),(96,104,113),(76,133,90),(40,155,52),(1,160,1)],"232636" if a else "292331")
        wool([(96,29,108),(110,34,125),(111,62,126),(106,70,122),(102,72,117)],"343849" if a else "382e3d")
        # Empty eye holes, turned up above the eyebrows.
        for s in (-1,1):
            with m.at([.038*s,.094,.100],ry(22*s)):
                m.ball([0,0,0],[.031,.014,.005],"130f19","grain",10,spec=63)
            if a:
                m.tube([[s*x,y,z] for x,y,z in [(.001,-.054,.108),(.018,-.058,.109),(.035,-.059,.099),(.046,-.073,.083)]],
                       [.008,.012,.012,.005],"52322a","grain",8,spec=63)
            else:
                m.tube([[s*.058,-.02,.076],[s*.049,-.022,.082],[s*.035,-.022,.089]],.002,"714130","grain",6,spec=63)
    with m.at(p["S"],p["C"]):
        m.tube([[0,-.056,.146],[0,-.148,.178],[0,-.244,.17]],.003,"a38b79","metal",6,spec=63)
        m.box([0,-.126,.18],[.013,.035,.009],"d2a275","metal",4,63)
