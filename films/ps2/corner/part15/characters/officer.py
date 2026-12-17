"""Duty officer. A narrower jaw, swept auburn hair, a high knot and a headset."""
import numpy as np
from model import A, ease, col
from characters import gus, men, suit, formal
from characters.men import build, pose, dress
KEY="O"

def paint(key):
    import paint as series
    men.shared()
    painter=men.wear(key,formal.DUTY)
    men.LIBRARY["Opaint"]=gus.portrait(painter)
    men.LIBRARY["Ohead"]=gus.headmap(np.random.default_rng(905))
    men.LIBRARY["Olocks"]=gus.locks(painter)*[.43,.24,.31]
    men.PLAIN["eyeO"]=np.asarray(series.eyes("D")).copy()
    return dict(eye="eyeO",bind=dict(portrait="Opaint",cloth="Oweave",skin="flesh",key="Okey"))

def shape(p,x,y,z,brow):
    p[:,0]*=1-.19*ease((-y-.03)/.065)*ease((z+.035)/.085)
    p[:,2]-=.007*ease((z-.093)/.023)*np.exp(-((y+.037)/.019)**2)
    p[:,1]+=.008*ease((-y-.076)/.041)+.005*np.exp(-((y-.021)/.015)**2)
    p[:,1]+=.002*brow*np.exp(-((x+.03)/.025)**2)

def hair(m,p):
    with m.at(p["H"],p["R"]["head"]):
        m.ball([0,.086,-.108],[.086,.082,.073],"c88473","Olocks",14,.8,3)
        # Temple locks falling in front of the cups.
        for i in [-1,1]:
            m.tube([[.029*i,.12,.064],[.063*i,.096,.073],[.079*i,.055,.064],[.078*i,.011,.061],[.073*i,-.041,.064],[.081*i,-.093,.052]],[.015,.02,.017,.012,.008,.001],"a8786a","Olocks",8,.64,3)
        for i in [-1,1]:
            m.tube([[.032*i,.122,.05],[.069*i,.101,.063],[.089*i,.078,.034],
                     [.086*i,.029,.028],[.072*i,-.044,.048]],[.018,.021,.017,.008,.001],
                     "d79a87","Olocks",7,.51,3)
            m.ball([.075*i,-.073,.024],.008,"fff1ac","metal",8,.64,8)
    formal.cans(m,p)
def cast(key,materials):
    maps=dict(gus.DESIGN["maps"],head="Ohead",hair="Olocks",coat="Ofront",legs="Oweave")
    design=dict(gus.DESIGN,maps=maps,fit=shape,face=11,hand="9d5740")
    officer=men.cut(key,materials,design,gus.CROWN,1.)
    officer.design.update(crown=hair,tie=None)
    return officer
