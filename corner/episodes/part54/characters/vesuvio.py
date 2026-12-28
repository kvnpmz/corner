"""The Don in a claret dinner jacket and three regulars in their Sunday best."""
import numpy as np
from ensemble import men, formal, marv, gus
from ensemble.men import pose,build
from model import ry
men.SEED.update(B=5401,E=5402,A=5403,D=5404)

def paint(k):
    suits=dict(B=("552436","693b43"),E=("202132","373045"),A=("252834","333540"),D=("161926","292333"))
    mat=(gus if k=="B" else marv).paint(k)
    cloth,stripe=suits[k]
    men.wear(k,dict(formal.DUTY,cloth=cloth,stripe=stripe,shirt="ffedce",wing="fff7e4",collar="17101e"))
    if k=="B":
        men.LIBRARY["Blocks"]=men.LIBRARY["Blocks"].mean(2)[:,:,None]*[1.46,1.50,1.56]
    else:
        men.LIBRARY[k+"locks"]=men.LIBRARY["locks"]*dict(E=[.36,.45,.63],D=[.42,.56,.65],A=[1.27,.88,.58])[k]
    return mat

def cast(k,mat):
    model=gus if k=="B" else marv
    design=dict(model.DESIGN,maps=dict(model.DESIGN["maps"],hair=k+"locks",coat=k+"front",legs=k+"weave"))
    if k=="B":
        design.update(hand="b87553", hair=dict(gus.HAIR,sweep=None,
            rings=[(86,58,104,0),(84,76,102,2),(70,95,89,3),(48,108,63,5),(21,117,33,4),(0,119,0,0)],
            locks=[([(s*x,y,z) for x,y,z in [(76,-6,32),(86,18,24),(89,41,-18),(76,42,-54)]],[3,8,10,4]) for s in (-1,1)]
                 +[([(-66,53,58),(-52,80,73),(-9,94,77),(38,97,66),(66,76,49)],[4,11,14,10,3])]))
    man=men.cut(k,mat,design,model.CROWN,-1.)
    man.design.update(crown=None,tie=formal.bow if k=="B" else man.tie.draw)
    face=man.d["base"].copy()
    x,y,z=face.copy().T
    jaw=np.clip((-y-.015)/.06,0,1)
    face[:,0]*=1+dict(B=.17,E=.10,A=-.09,D=.18)[k]*jaw
    if k=="B":
        face[:,2]+=.011*np.exp(-((y+.039)/.021)**2-(x/.018)**2)*np.clip(z*16,0,1)
        face[:,1]-=.005*jaw
    man.d["base"]=face
    return man

def hat(m):
    m.lathe([0,0,0],[(0,.156,.175),(.009,.158,.176),(.016,.111,.124),(.086,.099,.111),(.099,.083,.098),(.085,0)],"201c2a","cloth",18,.46)
    m.lathe([0,0,0],[(.018,.112,.125),(.042,.109,.122)],"993629","rib",18,.3)
    m.box([-.11,.03,0],[.006,.026,.05],"ce5637","cloth")

def dress(m,man,p):
    man.dress(m,p)
    k=man.key
    with m.at(p["H"],p["R"]["head"]):
        if k=="B":
            for s in [-1,1]:
                m.tube([[s*x,y,z] for x,y,z in [(.001,-.056,.107),(.014,-.058,.111),(.034,-.062,.098),(.051,-.069,.083),(.058,-.079,.076)]],[.005,.012,.015,.009,.002],"fff3dc","Blocks",8,.5,-14)
                m.tube([[s*.008,-.054,.11],[s*.021,-.055,.111],[s*.041,-.063,.094],[s*.053,-.072,.084]],[.002,.004,.003,.0005],"e9e5da","grain",5,.4,-14)
                with m.at([s*.036,-.013,.105],ry(s*10)):
                    circle=[[.032*np.cos(a),.024*np.sin(a),0] for a in np.linspace(0,2*np.pi,19)]
                    m.tube(circle,.0024,"a96b30","metal",6,.4,-16,cap=False)
                    m.tube(circle[2:7],.00265,"ffe9a0","metal",5,.4,-16,cap=False)
                m.tube([[s*.067,-.013,.099],[s*.081,.001,.073],[s*.091,-.002,-.006]],.002,"cc8840","metal",5,.45,-16)
            m.tube([[-.008,-.009,.11],[0,-.004,.116],[.008,-.009,.11]],.0025,"ffdc81","metal",5,.4,-16)
        if k=="D":
            for s in [-1,1]:
                m.ball([.038*s,-.003,.103],[.039,.026,.009],"161422","metal",10,.33,-16)
            m.box([0,0,.105],[.17,.006,.006],"aa8754","metal",spec=-16)
        if k=="A":
            m.tube([[-.039,-.055,.093],[-.019,-.052,.105],[.019,-.052,.105],[.039,-.055,.093]],[.002,.007,.007,.002],"713227","grain",6,.4,-14)
    if k=="B":
        with m.at(p["S"],p["C"]):
            m.ball([.112,-.053,.151],[.028,.026,.016],"aa0b29","cloth",10,spec=-16)
            m.ball([.11,-.052,.166],.014,"eb2736","cloth",8,spec=-16)
