"""Lookout Point. Stone turnout, a tiled city below, cypresses and a row of laurel."""
import numpy as np
from model import Mesh, rx, ry, rz
import pink_coupe
from business_set import rose

def roofs(m,rng):
    for i in range(4):
        with m.at([0,0,0],ry(i*90)):
            for j in range(5):
                z = -7.8-6.6*j
                for k in range(-5-3*j,6+3*j):
                    x=k*1.68+rng.uniform(-.23,.23)
                    h=rng.uniform(-4.5,-1.2)+j*.35
                    w=rng.uniform(1.28,1.94)
                    wall=rng.choice(['9b6d64','c69772','9e746b','cf8759','966c5a','ceaf81'])
                    with m.at([x,h,z+rng.uniform(-1.3,1.3)],ry(rng.uniform(-14,14))):
                        m.box([0,-3,0],[w,6,1.74],wall,'plaster',1,61)
                        for s in (-1,1):
                            m.box([0,.22,s*.465],[w+.17,.1,1.08],'6c3641','elm',2,61,rot=rx(s*25))
                        m.box([.33,.43,.36],[.18,.53,.2],'735058','elm',1,61)
                        for ii in range(3):
                            for jj in range(3):
                                lit = rng.random()<.34
                                m.box([w*(ii-1)*.311,-.39-.793*jj,.88],[.205,.388,.025],
                                      'ffbf60' if lit else '291e3c','grain',2,62 if lit else 61)
            for x,h,z in [(-6.3,.93,-18),(2,1.77,-26),(9,2.56,-29),(-14,1.58,-30),(18,.82,-33)]:
                m.box([x,h-4,z],[.83,8,.9],'bf8c78','plaster',3,61)
                for dy in (0,-.17,-1.11):
                    m.box([x,h+dy,z],[.99,.093,1.07],'683841','elm',2,61)
                for dx in (-.18,.18):
                    m.box([x+dx,h-.6,z+.46],[.19,.55,.03],'ffca63','grain',2,62)
                m.tube([[x,h,z],[x,h+1.1,z],[x,h+1.6,z]],[.71,.13,.04],'463e54','elm',6,spec=61)
                m.ball([x,h+1.59,z],.088,'ffbb47','grain',7,spec=62)


def hedges():
    rng=np.random.default_rng(319)
    m=Mesh()
    for i in range(12):
        x=-4.51+i*.298
        z=-1.11+.12*np.sin(i*1.81)
        h=1.27+.095*np.cos(i*1.73)
        m.ball([x,.43,z],[.44,.62,.4],'172539','plaster',9,.21,63)
        for j in range(21):
            a=rng.uniform(0,6.28)
            y=rng.uniform(.33,h)
            r=.31*np.sqrt(1-(max(0,y-.88)/.64)**2)
            p=np.array([x+r*np.cos(a),y,z+r*np.sin(a)])
            m.ball(p,rng.uniform([.167,.125,.141],[.346,.25,.26]),
                   rng.choice(['344936','293e36','3e5639','172f30','43543c']),'plaster',6,.18,63)
            if p[2]>z or y>1.08:
                for v in range(5):
                    c=rng.choice(['74803b','456732','5c6c32','768749','344836'])
                    with m.at(p+rng.uniform([-.18,.03,.09],[.19,.17,.21]),rz(rng.uniform(-75,75))@rx(rng.uniform(-60,60))):
                        m.quad([[0,0,0],[.033,.063,0],[0,.138,.02],[-.031,.066,-.01]],c,'plaster',spec=63)
    return m.pack()


def lookout():
    rng=np.random.default_rng(50)
    m=Mesh()
    m.box([0,0,0],[108,108,108],'ffffff','grain',.4,60)
    roofs(m,rng)
    m.box([-3.78,-.41,1.74],[8.45,.82,6.69],'987061','plaster',1.6,30)
    m.box([.797,-.417,2.57],[.77,.829,4.9],'987061','plaster',1.6,30)
    for i in range(9):
        m.box([-4.51+i*.596,.081,-1.51],[.579,.166,.235],'916555','plaster',2.3,32)
    for i in range(8):
        m.box([1.121,.052,.4+.61*i],[.184,.117,.6],'785353','plaster',2,32)
    for x,z,h in ((-4,-.51,3.61),(-3.77,-.89,2.89),(-3.3,-1.29,3.46),(-2.83,-1.491,2.29),(-5,1,5.66)):
        m.tube([[x,0,z],[x,h,z]], [.102,.05],'522d33','elm',8,spec=32)
        for j in range(8):
            m.ball([x+rng.uniform(-.12,.12),h*(.51+.061*j),z+rng.uniform(-.13,.13)],
                   [.33-.025*j,h*.28,.41-.036*j],rng.choice(['1e3034','293735','343936']),'plaster',7,.36,63)
    with m.at([-1.55,0,1.25],ry(90)):
        pink_coupe.draw(m,cabin=False)
    # Folded tartan. The extra fold under the front edge levels the two stems.
    m.box([-.029,.922,.852],[1.048,.068,.838],'e1afb3','cloth',3,31)
    m.box([.136,.863,.852],[.703,.097,.837],'e1afb3','cloth',3,31,rot=rz(-9))
    m.box([-.029,.956,.852],[1.051,.004,.841],'e1afb3','cloth',3,31)
    for i in range(31):
        x=-.53+i*.033
        m.tube([[x,.957,1.272],[x+.007,.94,1.296],[x+.009,.866-.126*(x+.12),1.302]],
               .006,'f3d8a1','cloth',4,spec=32)
    for j in range(11):
        with m.at([-.371+.081*(j%4)+.026*(j//4),.959+.012*(j//4),.825+.085*(j//4)],ry(-32+19*(j%4))):
            rose(m)
    return m.pack()
