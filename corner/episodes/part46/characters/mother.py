"""The lady in the front pew from Part 32, this time accompanied by her son."""
import numpy as np
from ensemble import men, women, gus, formal
from ensemble.men import build, pose
from ensemble.women import DESIGN
import art
from characters.thursday import veil, cloth

men.SEED["P"] = 3213


def paint(key):
    mat = women.paint(key)
    men.wear(key,dict(formal.DUTY,cloth="241f33",stripe="342f42",shirt="efe2d0"))
    locks = gus.locks(art.Painter(men.SEED[key]))
    men.LIBRARY[key+"locks"] = np.mean(locks,axis=2,keepdims=True)*[1.77,1.64,1.57]
    return mat


def cast(key,materials):
    man = women.cast(key,materials)
    man.design.update(fit=women.bob,crown=None,hand="bc7d59",ring=False,tie=None,
                      band=dict(colour="f4eddc",tile=(2,.7)))
    return man


def dress(m,man,p):
    man.dress(m,p)
    cloth(m,"P",p,39)
    veil(m,p,mom=True)
    with m.at(p["H"],p["R"]["head"]):
        hair = "Plocks"
        for s in (-1,1):
            m.ball([s*.09,-.055,.012],.01,"fceac6","metal",8,.75,32)
        for s in (-1,1):
            m.tube([[s*.066,.095,.063],[s*.079,.06,.05],[s*.083,.017,.041],[s*.076,-.023,.058]],
                   [.021,.016,.01,.002],'eadbcc',hair,7,.65,3)
            pts=[[s*.041+.033*np.cos(a),.022*np.sin(a)-.007,.1-s*.009*np.cos(a)] for a in np.linspace(0,2*np.pi,15)]
            m.tube(pts,.00265,'e3a945','metal',6,.6,32)
            m.tube([[s*.074,0,.09],[s*.087,.008,-.017]],.00265,'be893c','metal',6,.62,32)
        m.tube([[-.009,-.005,.103],[0,.001,.109],[.009,-.005,.103]],.00265,'d0984b','metal',6,.6,32)
    with m.at(p['S'],p['C']):
        for a in np.linspace(-1.32,1.32,21):
            m.ball([.111*np.sin(a),.003-.114*np.cos(a),.097+.106*np.cos(a)],.0102,'f7ebcf','metal',7,.63,32)
