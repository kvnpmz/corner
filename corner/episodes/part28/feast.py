"""Fir swags, a small tree, the table service and the mantel."""
from math import sin,cos,pi
from model import ry,rx,rz
from blocking import PLACES
import numpy as np

def decorate(m):
    rng=np.random.default_rng(118)
    for d in [0,180,270]:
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
    for k,(x,z,d) in PLACES.items():
        with m.at([x,0,z],ry(d)):
            m.lathe([0,.754,.438],[(.024,.138),(.024,.142)],"33776a","grain",32,.36,32)
            for i in range(9):
                a=i*2.4
                x,z=.06+.023*sin(a),.399+.022*cos(a)
                m.ball([x,.783+.009*(i%3),z],[.019,.014,.015],"709736","grain",7,.46,33)
            for i in range(5):
                m.ball([-.061+.012*sin(i),.784,.454+.013*i],[.026,.014,.011],"d67523","grain",7,.48,32)
            m.lathe([.245,.754,.54],[(0,.042),(.006,.041),(.014,.007),(.093,.006),(.12,.041),(.163,.051),(.191,.045),(.192,.042),(.172,.041),(.165,.001)],"aa602a","metal",12,.6,32)
            for y in [.007,.186]:
                m.lathe([.245,.754,.54],[(y,.046),(y+.004,.046)],"f0c178","metal",12,.55,32)
