"""After hours at the Vesuvio."""
import numpy as np
import play, business
from directions import when
from ensemble import men as palette, studio
from model import Mesh, ry, rx, rz
from motion import ease, keys

def phone(m, white=False):
    edge,face=("125bcc","fffcec") if white else ("0c101e","202231")
    m.box([0,0,0],[.086,.171,.014],edge,"metal",5)
    m.box([0,0,.007],[.073,.157,.003],face,"grain",5,spec=-1 if white else 0)
    m.box([0,0,-.007],[.076,.16,.002],"25344c","metal",6)
    m.box([.014,.054,.009],[.04,.041,.003],"131a29","metal",5)
    for x,y in [(.023,.062),(.006,.045)]:
        for i,(r,c) in enumerate([(.009,"b6a98e"),(.007,"0c1222"),(.003,"6182ae")]):
            z=.011+.001*i
            m.tube([(x,y,z),(x,y,z+.001)],r,c,"metal",10,.45,-1)
    m.ball((.007,.064,.011),.004,"fff0a0",sides=6,spec=-1)
    m.box([-.043,.02,0],[.002,.026,.006],"bea366","metal",6)
    
PROPS={"black":lambda m,f:phone(m),"white":lambda m,f:phone(m,True)}

def wall(m):
    m.box([0,1.55,-2.6],[7,3.5,.12],"ad593a","plaster",.59)
    m.box([0,.475,-2.5],[7,.95,.14],"522627","elm")
    for y in [.08,.85,.925,.98,2.88,2.97]:
        m.box([0,y,-2.40],[7,.046,.09],"884625" if y!=.98 else "d29b5a","elm")
    for i in range(-7,8):
        m.box([.45*i,.46,-2.41],[.053,.75,.043],"703129","elm")
    for x in (-2.25,0,2.25):
        m.box([x,1.87,-2.5],[1.28,1.65,.15],"291b25","elm")
        m.box([x,1.87,-2.41],[1.17,1.56,.03],"323457","grain",spec=-1)
        for i in range(22):
            m.box([x,1.15+i*.068,-2.36],[1.16,.061,.03],"642631","elm",rot=rx(-24))
        for s in [-1,1]:
            m.box([x+s*.4,1.865,-2.325],[.015,1.5,.012],"af7754","grain")
            m.box([x+s*.61,1.865,-2.365],[.065,1.63,.1],"964221","elm")

import dining
PROPS.update(bolt=dining.bolt,iron=dining.iron,fork=dining.fork)

def room():
    m=Mesh()
    wall(m)
    dining.lamps(m)
    with m.at([0,0,2.84],ry(180)):
        wall(m)
        dining.lamps(m)
    for side in [-1,1]:
        with m.at([.49*side,0,1.36],ry(-90*side)):
            wall(m)
            dining.lamps(m)
    m.box([0,3.18,1.38],[7,.11,9],"642c26","plaster")
    dining.gate(m)
    dining.tablelamps(m)
    for x,z in [(-.498,.949),(.492,1.691)]:
        with m.at([x,.763,z],rx(-90)):phone(m)
    m.box([0,-.05,1],[7,.1,9],"754131","elm")
    m.box([0,.71,1.47],[1.29,.08,2.4],"ebcdad","grain",2)
    m.box([0,.75,1.47],[.32,.004,2.4],"aa2430","grain")
    dining.dress(m)
    return m

lamps=dict(studio.LIGHTS["inside"],cool=(.57,.48,.5),warm=(.6,.49,.34),sun=(-.43,.86,.36))

import depart

def pose(k,f):
    if play.cut[f]["set"]=="street":return depart.people(k,f)
    p=business.pose(k,f)
    if k=="E" and f>when("shot.free.start"):
        from ensemble import hands
        pos,R=hatpose(p,f)
        grasp=hands.touching("R",pos+R@[-.117,.008,.079],[-1,-.52,-.6],R@[.43,.11,1],R@[.8,-.42,-.32],"hold","pinch")
        hands.repose(p,{"R":grasp})
    return p

def hatpose(p,f):
    h=ease(f,when("shot.hats.start+3"),when("shot.hats.start+21"))
    return p["H"]+p["R"]["head"]@[-.096*h,.094+.165*h,.173*h],p["R"]["head"]@rz(6+15*h)@rx(21*h)

def details(k,m,p):
    if k=="E":
        from characters.vesuvio import hat
        pos,R=hatpose(p,p["frame"])
        with m.at(pos,R):hat(m)

    if play.cut[p["frame"]]["set"]=="street":
        depart.fittings.belt(m,p,1 if k=="G" else -1)

def white(m,f):
    phone(m,True)
    if f>=1355:
        a=ease(f,1355,1365)
        with m.at([.062*(1-a),-.039,.017+.158*(1-a)],rz(12)):
            depart.cloth(m,.112,.121)
PROPS.update(white=white)

def moving(m,f):
    if play.cut[f]["set"]=="street": depart.props(m,f)

from via import street
night=dict(studio.LIGHTS["night"],cool=(.42,.42,.63),warm=(.66,.42,.20),car=(1,.83,1))
stage,prepare,draw=studio.scene({"room":room,"street":street},light={"room":lamps,"street":night},
        moving=moving,car=depart.coupe)
