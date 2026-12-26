"""An old range at the edge of the woods. +X goes down the lane."""
from math import sin, cos
import numpy as np
from model import Mesh, ry, rz
import blocking as b


def sign(m, name, pos, width, height, yaw=0):
    with m.at(pos,ry(yaw)):
        w, h = width*.5, height*.5
        m.quad([[-w,-h,0],[w,-h,0],[w,h,0],[-w,h,0]],"ffffff",name,spec=34)


def outdoors():
    m = Mesh()
    rand = np.random.default_rng(125)
    choose, between = rand.choice, rand.uniform
    m.box([0,-.10,0],[62,.14,62],"938563","plaster",.43,31)
    # Forest and hills at three distances. Let the skyline break up behind heads.
    for i in range(28):
        a=i*.232
        m.ball([30*cos(a),-.8,30*sin(a)],[9,between(4,9),9],"637f87","plaster",7,.3,31)
    for i in range(86):
        a=i*.545
        r=between(11,23)
        x,z=r*cos(a),r*sin(a)
        h=between(2.5,7.2)
        m.box([x,h*.3,z],[.19,h*.6,.19],"593f32","elm",1,31)
        shades=choose([["264640","3b6151","54735a"],["364c40","506b4c","839053"],["324b4a","406057","648256"]])
        for j,c in enumerate(shades):
            v=h*(.61-.11*j)
            m.tube([[x,h*(.19+.196*j),z],[x+.21,h*(.63+.17*j),z]], [v*.55,.065],c,"plaster",7,.15,31)
            if r<17:
                m.ball([x+.32*cos(i),h*(.38+.203*j),z+.4*sin(i)],
                       [v*.45,v*.54,v*.39],c,"plaster",6,.25,31)
    for i in range(40):
        a=i*.497
        r=between(8.3,12)
        x,z=r*cos(a),r*sin(a)
        for j in range(3):
            m.ball([x+j*.75,1.68+.24*j,z],[1.37,between(.8,1.7),1.49],
                   choose(["526439","879046","3a624b","a4a154"]),"plaster",6,.4,31)
    # Backstop. Continuous bank behind all the targets, spilling over the half logs.
    m.quad([[5.91,-.06,-8],[5.91,-.06,8],[8.3,3.9,8],[8.3,3.9,-8]],
           "ae6844","plaster",(7,2),spec=32)
    for i in range(64):
        z=between(-7,7)
        y=between(.14,3.5)
        m.ball([6.83+y*.55,y,z],[1.1,between(.61,1.11),between(.48,1.5)],
               choose(["ad6741","bd7950","a26040","93573a","bc794b"]),"plaster",7,.1,32)
    for i in range(80):
        x,z=between(.98,6.1),between(-3,3)
        r=between(.02,.08)
        m.ball([x,-.027,z],[r,.5*r,.83*r],choose(["9b7854","d19f71","875d41"]),"plaster",5,.3,31)
    for side in [-1,1]:
        z=side*3.15
        for j in range(13):
            m.box([3,.09+.187*j,z],[9.5,.18,.18],choose(["76533c","875535","9b6640","75523d"]),"elm",.6,31)
        for x in [-1.25,1.7,4.85,7.4]:
            m.box([x,1.22,z-side*.132],[.16,2.54,.171],"3c524d","metal",1,31)
        m.box([3,2.47,z],[9.55,.07,.44],"465353","metal",1,31)
        m.box([3,.04,side*1.35],[6,.09,.14],"d4bc93","plaster",2,31)
        for j in range(8):
            m.box([.93+j*.65,.087,side*1.35],[.32,.004,.14],"e5a742","grain",1,31)
    # Equipment shed and green timber fence behind the parked coupe.
    with m.at([-7,0,0],ry(90)):
        for i in range(-36,36):
            m.box([i*.299,1.01,0],[.29,2.08,.11],choose(["486052","607362","415548"]),"elm",.9,31)
        m.box([0,2.04,.01],[22,.084,.22],"af8254","elm",1,31)
        m.box([2.39,1.67,.54],[5.55,3.34,.65],"d49f70","plaster",1,31)
        m.box([2.39,3.29,.43],[6.05,.22,1.82],"334e4c","metal",1,31)
        for x in [1.91,3.93]:
            m.box([x,1.44,.91],[1.63,1.24,.065],"34434a","metal",1,31)
            for s in [-1,1]:
                m.box([x+s*.38,1.44,.95],[.697,1.09,.035],"687f80","metal",1,31)
            m.box([x,.806,.94],[1.77,.075,.24],"ffdaa0","elm",1,31)
        sign(m,"agency",[2.53,2.61,.87],4.34,.57)
    # The line runs in front of the shooters' toes. One opening and a pad for lane 03.
    m.box([-2.65,-.06,0],[6.87,.12,6.23],"9d9385","plaster",1.4,30)
    m.box([b.LINE,.002,0],[.11,.004,6.18],"ffc049","grain",1,30)
    for x in [.03,-1.78,-4.98]:
        m.box([x,.0001,0],[.014,.0008,6.1],"42342b","grain",1,30)
    for z in (-.615,.615):
        m.box([.56,.491,z],[.3,.98,.105],"355059","metal",2,30)
        m.box([.56,.053,z],[.44,.092,.17],"293b3e","metal",2,30)
        m.box([.56,.85,z],[.39,.16,.145],"dc9834","metal",2,30)
    m.box([.562,.976,0],[.418,.068,1.52],"825037","elm",3,30)
    m.box([.562,1.012,0],[.392,.004,.68],"193234","rib",4,30)
    # Narrow raised pad under the forward end. The hand settles on the lower mat.
    m.box([.572,1.025,0],[.15,.022,.286],"243735","rib",4,30)
    sign(m,"line",[.35,.977,0],.38,.055,-90)
    with m.at(b.BULL,ry(-90)):
        for side in (-1,1):
            m.box([.571*side,-.36,-.041],[.051,2.5,.061],"70503a","elm",2,31)
            m.box([.571*side,-1.5,-.041],[.096,.174,.45],"544843","metal",2,31)
        m.box([0,.758,-.031],[1.412,.081,.066],"a4653b","elm",2,31)
        m.box([0,.967,-.056],[.404,.315,.076],"503f32","metal",1,31)
        sign(m,"lane",[0,.967,-.016],.38,.292)
    return m
