"""A winter window, walnut buffet, and evergreen trim."""
from math import sin,cos,pi
import numpy as np
from model import ry,rz

def leaf(m,p,q,w,c):
    p,q=np.array(p),np.array(q)
    d=q-p
    a=np.array([-d[1],d[0],.14*d[0]])
    a*=w/np.linalg.norm(a)
    points=[p,p+.35*d+a,p+.6*d+.75*a,q,p+.64*d-.7*a,p+.33*d-a,p+.44*d+[0,0,.4*w]]
    m.mesh(points,[[i,(i+1)%6,6] for i in range(6)],
           [[0,0],[.1,.2],[.1,.7],[.4,1],[.75,.7],[.8,.23],[.44,.55]],c,"grain",.36,33)

def bough(m,path,count,seed=31,scale=1):
    rng=np.random.default_rng(seed)
    m.tube([path(i/count) for i in range(count+1)],.029*scale,"133d30","grain",7,.32,33)
    for i in range(count):
        x,y,z=path(i/count)
        for j in range(4):
            a=1.57*j+rng.random()
            c=rng.choice(["35633f","234d37","114434","66914e","154839"])
            leaf(m,[x,y,z],[x+scale*(.048+.102*cos(a)),y+.094*scale*sin(a),z+.035*scale*rng.random()],.024*scale,c)
        if i%3==2:
            m.ball([x,y-.036*scale,z+.015],.0125*scale,"ffe7aa","flat",6,.44,31)
        if i%6==3:
            for j in range(3):
                m.ball([x+.02*scale*sin(2.09*j),y+.014*scale*cos(2.09*j),z+.035*scale],.016*scale,"ce2035","grain",7,.46,36)

def bow(m,p,w=.115):
    with m.at(p,rz(-6)):
        for s in [-1,1]:
            m.tube([[0,0,.006],[s*w*.62,w*.26,0],[s*w,.34*w,0]],
                   [w*.13,w*.34,w*.38],"af1022","cloth",9,.51,33)
            m.tube([[w*s*.25,0,0],[s*w*.47,-w*.58,-.024],[s*w*.34,-1.7*w,-.014]],
                   w*.155,"aa1623","rib",7,.45,33)
            m.tube([[s*w*.83,.59*w,.027],[s*w*.83,.31*w,.044],[s*w*.83,-.033*w,.025]],.004,"edb652","metal",6,.57,36)
        m.ball([0,0,.031],w*.275,"c62c21","rib",8,.77,32)

def night(m):
    # A far row of narrow lit houses viewed through a blue mullioned window.
    with m.at([0,0,0],ry(-90)):
        z=-1.88
        m.box([-.204,1.47,z],[1.86,1.36,.051],"937488","plaster",2,37)
        rng=np.random.default_rng(17)
        for j in range(11):
            x=-1.+j*.157
            h=1.074+.20*rng.random()
            m.box([x,1.02,z+.045],[.155,(h-1.02)*2,.031],"32304a","plaster",spec=32)
            m.quad([[x-.086,h,z+.06],[x+.086,h,z+.06],[x+.026,h+.124,z+.06],[x-.016,h+.124,z+.06]],"17233b","grain",spec=32)
            m.tube([[x-.085,h,z+.068],[x-.02,h+.126,z+.068],[x+.024,h+.126,z+.068],[x+.087,h,z+.068]],.008,"a6aec3","grain",6,.56,32)
            for r in range(2):
                for c in range(3):
                    m.box([x+.047*(c-1),h-.04-.073*r,z+.071],[.024,.043,.008],
                          "d6975e" if rng.random()<.6 else "171b35","grain",spec=32)
        for i in range(154):
            m.ball([rng.uniform(-.92,.55),rng.uniform(1.01,1.92),z+.087],rng.uniform(.001,.005),"c1cede","flat",5,.48,32)
        for x in [-.87,-.49,-.11,.27,.65]:
            m.box([x,1.453,z+.124],[.029,1.17,.057],"311b25","elm",spec=33)
            m.box([x+.015,1.453,z+.124],[.004,1.17,.06],"a37658","elm",spec=32)
        for y in [.96,1.345,1.735]:
            m.box([-.11,y,z+.124],[1.59,.034,.056],"422337","elm",spec=33)
        for side in [-1,1]:
            for j in range(7):
                x=-.11+side*(.626+.04*j)
                m.tube([[x,.5,-1.52],[x+side*.06,1.06,-1.604],[x-side*.07,1.67,-1.592],[x-side*.32,2.14,-1.594]],
                       [.064,.055,.074,.131],["7c1027","992336","641936"][j%3],"cloth",9,.64,33)
            bow(m,[-.11+side*.72,1.14,-1.3])

def light(m,p,h):
    with m.at(p):
        m.lathe([0,0,0],[(0,.062),(.019,.066),(.047,.024),(.114,.014),(.126,.039),
                        (.132,.039),(.142,.02)],"d5963e","metal",14,.65,36)
        m.lathe([0,.135,0],[(0,.024),(h,.021),(h+.003,.006)],"fae2ac","rib",9,.55,32)
        m.tube([[0,h+.133,0],[.003,h+.158,0]],.003,"372327","flat",5,.54,33)
        m.tube([[0,h+.146,0],[.003,h+.171,0],[-.008,h+.211,.003]],[.007,.016,.001],"ffbc44","flat",7,.62,31)
        m.ball([.005,h+.166,.012],[.009,.017,.009],"ffeda9","flat",6,.72,31)

def trim(m):
    night(m)
    for d in (0,180):
        with m.at([0,0,0],ry(d)):
            for i in range(15):
                m.box([i*.28-1.96,.64,-1.964],[.032,.72,.057],"572e23","elm",3,33)
            m.box([0,.99,-1.924],[4.08,.013,.043],"ad7748","grain",2,36)
            bough(m,lambda t:(4*t-2,1.68+.22*cos(4.5*(4*t-2)+.85),-1.874),75)
            for x in (-.86,.52):
                bow(m,[x,1.68+.22*cos(4.5*x+.85),-1.82],.091)
    with m.at([0,0,0],ry(180)):
        m.box([0,.561,-1.778],[2.8,.696,.32],"48231c","elm",2,33)
        m.box([0,.91,-1.762],[2.92,.064,.45],"874c33","elm",2,33)
        bough(m,lambda t:(2.6*t-1.3,.972+.018*cos(t*19),-1.583),50,35,.62)
        for x in (-1.08,.074,1.12):
            light(m,[x,.943,-1.742],.244 if x!=.074 else .17)
            light(m,[x-.135,.943,-1.747],.118)
    bough(m,lambda t:(.553+1.417*t,1.323+.014*sin(16*t),-1.683),44,36,.74)
    light(m,[.772,1.302,-1.758],.11)
    light(m,[.937,1.302,-1.758],.245)
    light(m,[1.76,1.302,-1.758],.119)
    m.box([1.26,1.23,-1.715],[1.445,.022,.027],"9d5a30","elm",spec=32)
    for x in [.653,1.869]:
        m.box([x,.726,-1.718],[.091,.981,.047],"5e341d","elm",spec=32)
    m.box([1.268,.51,-1.745],[1.055,.741,.042],"251723","grain",spec=33)
    for y in (.9,.941):
        m.box([1.268,y,-1.731],[1.09,.023,.034],"b47349","elm",spec=33)
    # Staggered tips break up the silhouette of the little tree.
    rng=np.random.default_rng(117)
    for j in range(8):
        h=.25+j*.2
        radius=.59-.054*j
        for i in range(22):
            a=i*2*pi/22+rng.random()*.24
            x,z=-.91+radius*sin(a),-1.39+radius*cos(a)
            with m.at([x,h,z],ry(180*a/pi)):
                m.tube([[0,.12,-.06],[0,.047,.003],[.011,-.076,.047]],[.016,.079,.004],
                       rng.choice(["224b33","326842","143d2e"]),"grain",6,.32,33)
                if i%5==1:
                    m.ball([0,-.017,.069],.022,"fbd57b","metal",7,.51,36)
