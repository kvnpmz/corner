"""Senator in blue worsted, a flag pin and gilt half rims. He's here on business."""
import numpy as np
import art
from model import ease, ry, rz
from ensemble import men, women, gus, formal
from ensemble.men import pose, build

DESIGN=women.DESIGN
men.SEED.update(S=4916)

def paint(key):
    mat=women.paint(key)
    men.wear(key,dict(formal.DUTY,cloth="243451",stripe="374966",shirt="f4e5cc",collar="19233a"))
    hair=gus.locks(art.Painter(men.SEED[key]))
    men.LIBRARY[key+"locks"]=np.mean(hair,axis=2,keepdims=True)*[1.59,1.55,1.5]
    men.LIBRARY[key+"tie"]=men.LIBRARY[key+"weave"]*[2.25,.65,.72]
    return mat

def jowls(p,x,y,z,brow):
    p[:,0]*=1+.19*ease((-y-.002)/.049)
    p[:,2]+=.012*ease((z-.091)/.02)*np.exp(-((y+.032)/.021)**2)
    p[:,1]+=.006*ease((-y-.06)/.052)

def cast(key,materials):
    man=women.cast(key,materials)
    man.design.update(fit=jowls,crown=None,hand="bc7d59",ring=False)
    man.tie.tex=key+"tie"
    return man

def dress(m,man,p):
    man.dress(m,p)
    with m.at(p["H"],p["R"]["head"]):
        for s in (-1,1):
            for j in range(4):
                m.tube([[.043,.098+j*.005,.073],[s*.045,.105+j*.006,.077],
                        [s*.077,.068+j*.006,.052],[s*.085,.036+j*.003,.015],[s*.068,.03,-.069]],
                       [.009,.02,.023,.019,.009],"fff8e8","Slocks",8,.7,3)
            m.tube([[s*.083,.045,.047],[s*.085,.023,.038],[s*.081,-.009,.043]],
                   [.021,.018,.008],"e0d6c6","Slocks",7,.6,3)
            pts=[[s*.042+.034*np.cos(a),.022*np.sin(a)-.012,.102-s*.009*np.cos(a)] for a in np.linspace(0,2*np.pi,17)]
            m.tube(pts,.0024,"daa453","metal",6,.6,32)
            m.tube([[s*.074,0,.093],[s*.089,.003,-.019]],.003,"b98037","metal",6,.6,32)
        m.tube([[-.01,-.009,.11],[0,-.004,.115],[.01,-.009,.11]],.0026,"eab862","metal",6,.6,32)
    with m.at(p["S"],p["C"]):
        with m.at([.104,-.058,.162],ry(19)@rz(-8)):
            m.box([0,0,0],[.045,.031,.006],"f4c172","metal",4,32)
            m.box([0,0,.003],[.04,.026,.003],"d93f35","cloth",4,31)
            for j in range(3):
                m.box([0,-.008+j*.008,.005],[.04,.004,.001],"fff0dc","cloth",3,31)
            m.box([-.01,.006,.006],[.02,.015,.002],"234477","cloth",3,31)
