"""Dinner guests. Couples marking half time behind the conversations."""
from functools import lru_cache
from math import sin, cos, tau
import numpy as np
from model import Mesh, O, ry, rz

SILK = ("1b817a","b56938","704e91","8a3b61","ce9440")
TAILS = ("1d2133","34243b","172b34","2d2437","171b2c")
SKIN = ("a86750","b37b59","814032","ca865b","8b574b")
HAIR = ("352231","1b1520","905530","c68f51","3b1c1c")
GOLD = "f1ba63"


def guest(m, idx, gown, drink):
    tone = SKIN[idx%5]
    hair = HAIR[(idx+gown)%5]
    cloth = (SILK if gown else TAILS)[idx%5]
    def ball(p,r,c,mat="grain",tag=31):
        m.ball(p,r,c,mat,7,.65,tag)
    def tube(p,r,c,mat="cloth"):
        m.tube(p,r,c,mat,7,.53,31)
    for s in (-1,1):
        ball([s*.104,.055,.043],[.068,.055,.14],"1a1522")
        if not gown:
            tube([[s*.117,.08,0],[s*.104,.55,.06],[s*.093,1,0]],[.069,.08,.101],cloth)
    if gown:
        m.lathe(O,[(.065,.293,.211),(.42,.225,.175),(.925,.187,.133),(1.11,.132,.113),
             (1.31,.178,.137),(1.42,.177,.115),(1.445,.081)],cloth,"cloth",12,.6,31)
        m.lathe(O,[(1.084,.142,.123),(1.13,.143,.118)],GOLD,"metal",10,.49,31)
        m.lathe(O,[(.093,.293,.215),(.105,.293,.215)],GOLD,"metal",10,.47,31)
        tube([[-.125,1.425,.089],[0,1.332,.143],[.125,1.425,.089]],.008,GOLD,"metal")
        ball([0,1.33,.143],[.017,.027,.016],"fff2bf")
    else:
        m.lathe(O,[(.82,.213,.153),(1.16,.183,.141),(1.404,.241,.137),(1.47,.195,.108),
                   (1.51,.055)],cloth,"cloth",10,.44,31,power=.67)
        for s in (-1,1):
            m.quad([[0,1.13,.149],[s*.097,1.44,.129],[s*.075,1.49,.102],[0,1.48,.115]],
                   "f9dfc1","cloth",spec=31)
            m.quad([[0,1.13,.15],[s*.097,1.44,.13],[s*.148,1.39,.136],[s*.015,1.12,.154]],
                   "090e24","cloth",spec=31)
            ball([s*.03,1.435,.148],[.044,.034,.015],"100f20")
    tube([[0,1.415,0],[0,1.60,.014]],.063,tone,"grain")
    ball([0,1.626,.037],[.11,.145,.112],tone)
    ball([0,1.689,-.005],[.122,.115,.126],hair,"elm")
    if gown:
        ball([0,1.75,-.089],[.088,.084,.09],hair,"elm")
    ball([0,1.615,.141],[.02,.021,.027],tone)
    ball([0,1.565,.139],[.028,.005,.008],"6a2531")
    for s in (-1,1):
        ball([s*.043,1.635,.132],[.022,.008,.009],"241723")
        if gown:
            ball([s*.104,1.567,.038],[.012,.024,.009],GOLD)
        wrist = [.143*s,1.20,.265] if s==1 or not drink else [s*.255,.87,.064]
        if drink and s==1:
            wrist = [.159,1.295,.255]
            tube([wrist,[.159,1.37,.255]],.008,"eed7a2","metal")
            m.lathe([.159,1.36,.255],[(0,.015),(.035,.04),(.115,.05)],"efa94a","metal",7,.4,31)
        tube([[s*.142,1.417,.008],[s*.193,1.382,.016],[s*.245,1.102,.117],wrist],
             [.062,.063,.049,.035],tone if gown else cloth)
        ball(wrist,[.041,.057,.048],tone)


@lru_cache(None)
def company(drive):
    if drive:
        places=[(-1.8,-4.45,30),(1.87,-4.73,125),(-.57,-5.74,177),(.57,-5.97,213),
                (-2.86,-.66,38),(2.9,-1.06,173)]
    else:
        places=[(-.69,-3.42,76),(-2.91,-2.75,25),(3.41,-2.62,-25),
                (3.82,.07,146),(-4.17,-1.17,69),(-1.86,-4.62,112),(2.42,-4.45,75)]
    groups=[]
    for n,(x,z,angle) in enumerate(places):
        m = Mesh()
        for s in (-1,1):
            g = s == (-1)**n
            size = (.964 if g else 1.02) + .035*sin(n*7+s)
            with m.at([x,0,z],ry(angle)):
                with m.at([0,0,s*(.432 if drive else .324)],ry(180 if s==1 else 0)*size):
                    guest(m,(n+(s+1))%5,g,drive or n%3==1)
        groups.append((np.array([x,0,z]),m.pack()))
    return groups


def dancers(f,drive):
    mesh = Mesh()
    for n,(base,pack) in enumerate(company(drive)):
        a = tau*(f-120)*118/3600+n*1.13
        social = drive or n%3==1
        tilt = (.57 if social else 2.9)*sin(a)
        turn = (2.4 if social else 8.4)*sin(a*.5)
        rot = ry(turn) @ rz(tilt)
        for tex,v in pack.items():
            q = v.copy()
            # Feet stay at the painted marks, with the turn taken up in the waist.
            weight = np.clip((q[:,1:2]-.44)/.69,0,1)
            q[:,:3] += (v[:,:3]-base-[0,.62,0]) @ (rot.T-np.eye(3))*weight
            q[:,1] -= (.004 if social else .028)*weight[:,0]*(.5+.5*cos(a*2))
            q[:,3:6] = v[:,3:6] @ rot.T
            mesh.batches[tex].append(q)
    return mesh.pack()
