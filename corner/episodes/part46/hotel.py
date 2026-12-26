"""The airport motor hotel. Evening under the portico."""
import numpy as np
import pink_coupe as coupe
from model import Mesh, ry, rz

BRASS = "c79652"
STONE = "d7bb94"
IRON = "241d2a"


def forecourt():
    m = Mesh()
    with m.at([-.48,0,0],ry(-58)):
        coupe.draw(m,cabin=False)
    with m.at([0,0,-5.7]):
        def block(x,y,z,w,h,d,c,tex="plaster",spec=-40):
            m.box([x,y,z],[w,h,d],c,tex,1.8,spec=spec)

        block(0,2,-.15,6,5,.3,"a36750")
        block(0,1.35,.01,1.93,2.71,.23,IRON)
        for s in (-1,1):
            x=s*.416
            block(x,1.26,.15,.82,2.45,.09,"2d3534","elm")
            block(x,1.64,.203,.691,1.45,.05,BRASS)
            block(x,1.64,.238,.642,1.414,.03,"da8b49","cloth",-41)
            for j in range(-1,2):
                block(x,1.63+.361*j,.267,.671,.021,.037,"4c3534","elm")
            for j in (-1,1):
                block(x+.133*j,1.63,.264,.017,1.426,.045,"48312f","elm")
            block(s*.09,1.19,.294,.033,.5,.04,BRASS,"metal")
            block(s*.887,1.37,.209,.11,2.74,.36,STONE)
            x=s*.615
            m.tube([[x,2.25,.19],[x,2.30,.422],[x,2.19,.44]],.022,IRON,"metal",spec=-40)
            m.lathe([x,1.89,.44],[(0,.066),(.262,.113)],"ffe9af","grain",6,spec=-41)
            for y in (1.87,2.15):
                m.lathe([x,y,.44],[(0,.132),(.046,.084),(.07,0)],IRON,"metal",6,spec=-40)
            x=s*.82
            m.lathe([x,.1,.62],[(0,.142),(.35,.21),(.38,.231),(.4,0)],"ad553a","plaster",10,spec=-40)
            block(x,.821,.62,.05,.7,.049,"54382c")
            for j in range(8):
                m.ball([x+.076*np.cos(2*j),1.02+.116*j,.66+.113*np.sin(2*j)],
                       [.19-.008*j,.187,.162],["45563b","6a7139","27452f"][j%3],"grain",7,spec=-40)
        block(0,2.49,.222,2.45,.127,.59,STONE)
        block(0,2.32,.257,1.19,.307,.18,BRASS,"metal")
        m.quad([[-.572,2.19,.35],[.572,2.19,.35],[.572,2.45,.35],[-.572,2.45,.35]],
               "ffffff","sign",spec=-31)
        for x in (-.453,0,.453):
            block(x,2.172,.36,.029,.024,.024,"ffd172","grain",-41)
    return m
