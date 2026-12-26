"""Dinner whites, silver brush and walrus whiskers, adapted from the resident in Part 23."""
import numpy as np
from ensemble import formal, gus, men, suit
from ensemble.men import build, pose
from model import rz

KEY = "D"
men.SEED[KEY] = 4217
DESIGN = dict(gus.DESIGN, maps=dict(gus.DESIGN["maps"], head="Dhead", hair="Dlocks",
              legs="Dlegs", coat="Dfront"), hand="885136", hair=dict(gus.HAIR,
              rings=[(90,58,101,0),(90,78,101,1),(79,97,92,3),(55,110,69,5),(22,117,36,3),(0,118,0,0)],
              sweep=None, locks=[([(s*x,y,z) for x,y,z in [(78,14,29),(85,45,24),(85,62,-15),(69,53,-58)]],
                                 [7,9,10,2]) for s in [-1,1]] +
                [([(i,70,81-abs(i)*.38),(i+9,96,68-abs(i)*.32),(i+16,108,39),(i+21,107,6)],
                  [4,10,11,3]) for i in (-54,-34,-14,6,26)]))


def paint(key):
    result = gus.paint(key)
    men.LIBRARY["Dlegs"] = men.LIBRARY["Dweave"]
    men.wear(key, dict(formal.DINNER, cloth="fff6e0", stripe="fcf2e4", lapel=.10))
    men.LIBRARY["Dlocks"] = men.LIBRARY["Dlocks"].mean(2)[:,:,None] * [1.54,1.63,1.79]
    return result


def cast(key, materials):
    man = men.cut(key, materials, DESIGN, gus.CROWN, -1.)
    man.design.update(crown=None, tie=formal.bow, cuffs=suit.cuffs("fff7ec"))
    face = man.d["base"].copy()
    x,y,z = face.copy().T
    jowl = np.exp(-((y+.081)/.048)**2)
    face[:,0] += x*.28*jowl
    face[:,2] += .016*np.exp(-((y+.039)/.024)**2-(x/.022)**2)*np.clip(z*15,0,1)
    face[:,1] -= .005*jowl
    man.d["base"] = face
    return man


def dress(m, man, p):
    man.dress(m,p)
    with m.at(p["H"],p["R"]["head"]):
        for s in (-1,1):
            with m.at([0,-.061,.0],rz(13*s if p.get("proud") else 0)):
                with m.at([0,.061,0]):
                    m.tube([[s*x,y,z] for x,y,z in [(0,-.062,.109),(.018,-.062,.112),(.04,-.067,.101),
                                                     (.054,-.075,.093),(.059,-.09,.082)]],[.010,.014,.015,.012,.002],"ffefd8","Dlocks",9,.57)
                    m.tube([[s*.006,-.055,.121],[s*.027,-.057,.12],[s*.046,-.063,.107],[s*.056,-.08,.092]],
                           [.002,.004,.004,.0005],"fffadd","grain",6,.35)
            m.tube([[s*.01,.012,.1],[s*.033,.021,.094],[s*.051,.023,.085],[s*.063,.016,.073]],
                   [.003,.006,.005,.001],"aca49b","Dlocks",7,.6)
