"""Fir swags, a small tree, the table service and the mantel."""
from math import sin,cos,pi
from model import ry,rx,rz
import play
import numpy as np

def decorate(m):
    rng=np.random.default_rng(118)
    for d in [0,180]:
        with m.at([0,0,0],ry(d)):
            for i in range(61):
                x=.067*(i-30)
                y=1.68+.22*cos(4.5*x+.85)
                m.ball([x,y,-1.94],[.069,.073,.071],rng.choice(["224a34","103927","386043"]),"grain",6,.46,33)
                if i%2==0:
                    m.ball([x,y-.046,-1.872],.018,"ffcb70","flat",6,.65,31)
                if i%5==1:
                    m.ball([x,y-.102,-1.918],.046,"c71e31" if i%3 else "eda951","metal",8,.45,32)
    for j in range(9):
        with m.at([-.91,.24+.20*j,-1.39]):
            rad=.59-.054*j
            m.lathe([0,0,0],[(-.065,.022),(-.045,rad),(.069,.91*rad),(.36,.43*rad),(.51,.015)],
                    ["245943","113b2d","204432"][j%3],"grain",14,.3,33)
            for i in range(13):
                t=i*.47+j*.73
                x,z=rad*sin(t),rad*cos(t)
                m.ball([x,.027,z],.019,"ffda84","flat",7,.53,31)
                if i%3==0:
                    m.ball([x,-.043,z],.05,"d11c32" if i%2 else "e69c3b","metal",8,.62,32)
    for k,at in play.B["stage"]["starts"].items():
        x,z,d=at["x"],at["z"],at["heading"]
        with m.at([x,0,z],ry(d)):
            m.lathe([0,.754,.438],[(.024,.138),(.024,.142)],"33776a","grain",32,.36,32)
            for i in range(9):
                a=i*2.4
                x,z=.06+.023*sin(a),.399+.022*cos(a)
                m.ball([x,.783+.009*(i%3),z],[.019,.014,.015],"709736","grain",7,.46,33)
            for i in range(5):
                m.ball([-.061+.012*sin(i),.784,.454+.013*i],[.026,.014,.011],"d67523","grain",7,.48,32)
            cup= -.253 if k=='C' else .219 if k=='D' else .286
            m.lathe([cup,.754,.534],[(0,.042),(.006,.041),(.014,.007),(.093,.006),(.12,.041),(.163,.051),(.191,.045),(.192,.042),(.172,.041),(.162,.001)],"ba7634","metal",14,.6,36)
            m.ball([cup,.918,.534],[.043,.004,.043],"521123","flat",16,.6,36)
            for y in [.007,.186]:
                m.lathe([cup,.754,.534],[(y,.046),(y+.004,.046)],"f0c178","metal",12,.55,32)
def carve(m):
    for j in range(3):
        with m.at([.011+.009*j,.777+.008*j,.491-.023*j],ry(-19)@rx(18)):
            m.ball([0,0,0],[.078,.014,.035],"8a3820","grain",12,.45,33)
            m.ball([.001,.004,0],[.073,.013,.031],"e59869","grain",12,.55,33)
            m.ball([0,.007,0],[.069,.012,.028],"c76742","grain",12,.55,33)
    for j in range(6):
        a=j*2.5
        m.ball([-.046+.021*sin(a),.776+.009*(j%2),.394+.018*cos(a)],.012,"921532","grain",8,.55,36)
    m.tube([[-.056,.816,.44],[.002,.82,.46],[.06,.809,.478]],.0017,"626522","grain",6,.47,33)
    for j in range(12):
        x,z=-.05+.009*j,.445+.0028*j
        m.tube([[x,.818,z],[x+.012,.821,z+.012*(-1)**j]],[.0039,.001],"5b752b","grain",5,.61,33)

def potato(m):
    m.lathe([0,0,0],[(.041,.099),(.041,.104)],"236b61","grain",28,.55,32)
    m.lathe([0,0,0],[(.0411,.094),(.0411,.096)],"aa6934","grain",28,.55,32)
    m.ball([0,.017,0],[.065,.002,.048],"bf7e39","grain",18,.56,32)
    with m.at([.002,.046,0],ry(23)@rz(-11)):
        m.lathe([0,0,0],[(-.026,.041,.028),(-.016,.056,.042),(.007,.057,.042),(.026,.048,.039),(.036,.034,.025),(.037,.001)],
                 "eba343","grain",11,.38,33,power=.8)
        rng=np.random.default_rng(58)
        for j in range(32):
            a=rng.uniform(0,6.28)
            x,z=.034*sin(a)*rng.random(),.026*cos(a)*rng.random()
            m.ball([x,.036,z],[rng.uniform(.002,.009),.0024,rng.uniform(.002,.007)],
                   rng.choice(["a45219","bd6919","f9c763","ea9335"]),"grain",6,.36,33)
        for i in range(3):
            a=2.09*i
            m.ball([.043*sin(a),.027,.028*cos(a)],[.009,.006,.008],"b15a1d","grain",7,.4,33)
    for i in range(3):
        m.ball([-.059+.013*i,.023,-.026-.011*i],.004,"6f8f32","grain",6,.34,33)
