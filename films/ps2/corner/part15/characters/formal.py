"""Black tie, communication gear and the operations desk uniform."""
import numpy as np
from model import A, rx, ry, rz
from characters import men, suit

DINNER=dict(suit.MARV, cloth="efdcb7",stripe="efdbb7",lapel=.135,collar="191827",
            shirt="fff4da",wing="fff4de",icing=False, gold="af1926")
DUTY=dict(suit.MARV, cloth="263953",stripe="293950",lapel=1.38,collar="16263c",
          shirt="cad5cc",wing="e7eee8",icing=False,gold="e4b575")

def bow(m,p):
    with m.at(p["S"]+p["C"]@[-.004,.012,.16],p["C"]@rz(-3)):
        for s in (-1,1):
            with m.at([s*.039,0,-.006],ry(15*s)):
                m.ball([0,0,0],[.037,.031,.013],"15131d","cloth",8,.37,8)
                for k in (-1,1):
                    m.tube([[-.028*s,.003*k,.01],[.018*s,k*.016,.011]],.003,"353342","cloth",5,.2,8)
        m.ball([0,0,.006],[.019,.02,.016],"201c23","cloth",8,.4,8)

def coms(m,p):
    with m.at(p["H"],p["R"]["head"]):
        m.ball([.087,-.018,.007],[.014,.021,.015],"161b28","metal",10,.63,8)
        m.ball([.099,-.016,.009],[.004,.009,.009],"b78d59","metal",10,.5,8)
        m.ball([.103,-.015,.009],.0035,"43e9ff","flat",6,.3,-1)
        m.tube([[.089,-.014,.014],[.092,.014,-.012],[.074,.003,-.051],
                [.067,-.069,-.051],[.04,-.108,-.046]],.0028,"c4aa7e","metal",6,.51,8)
def cans(m,p):
    with m.at(p["H"],p["R"]["head"]):
        for s in (-1,1):
            m.ball([.10*s,-.012,0],[.027,.058,.052],"121522","cloth",12,.7,8)
            m.ball([.118*s,-.012,0],[.019,.05,.046],"42505c","metal",12,.55,8)
            m.ball([.127*s,-.012,0],[.013,.044,.038],"111423","metal",12,.55,8)
            m.box([.141*s,-.012,.003],[.003,.008,.023],"abe5ce","flat",spec=-1)
        a=np.linspace(0,np.pi,15)
        m.tube(np.stack([.114*np.cos(a),.171*np.sin(a),np.zeros_like(a)],1),.012,"1b1b2b","cloth",8,.4,8)
        m.tube([[.12,-.031,.02],[.109,-.067,.095],[.066,-.076,.134],[.04,-.074,.139]],.004,"959ca6","metal",7,.51,8)
        m.ball([.039,-.074,.14],[.024,.012,.011],"121420","cloth",9,.4,8)

def fit(man):
    dinner=man.key=="M"
    man.design.update(crown=coms if dinner else cans,tie=bow if dinner else None)
    if dinner: man.design["band"]=dict(man.design["band"],colour="fff4de")
    return man
