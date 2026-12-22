"""A prewar walk-up. Low dado, leaded glass, a landing broad enough for a cart."""
import numpy as np
from model import Mesh,ry,rx,rz,A,col
from blocking import EDGE,RUN,DROP,JAMB
def room():
    m=Mesh()
    rng=np.random.default_rng(235)
    def block(p,d,c,tex='plaster',scale=1.7,spec=-10,rot=None):
        m.box(p,d,c,tex,scale,spec,ofs=rng.random(2),rot=rot)
    def wood(p,d,c='683e2b',spec=-13,rot=None):
        block(p,d,c,'panel',2.8,spec,rot)
    def rod(a,b,r,c='835437',tag=-13):
        m.tube([a,b],r,c,'elm',7,.41,tag)
    def rail(x,y,z):
        m.lathe([x,y,z],[(0,.049),(.17,.046),(.22,.031),(.29,.044),(.324,.032),(.64,.015),(.687,.037),(.739,.032),(.76,.049),(.9,.045)],'72462c','elm',7,.27,-13)
    for i in range(35):
        wood([-.07+(i-17)*.232,-.049,-1.4],[.230,.078,10],'ac7755',-11)
    block([0,-.007,-2.18],[3.68,.014,4.02],'944339','rib',2,-15)
    for j,c in enumerate(['cea878','58342e','c48554','5a251d']):
        for s in [-1,1]:
            block([s*(1.8-j*.033),.0006,-2.18],[.032,.001,4.01],c,'cloth',3,-11)
            block([0,.0006,s*(1.97-j*.033)-2.18],[3.6,.001,.032],c,'cloth',3,-11)
    for i in range(10):
        for j in range(10):
            block([(i-4.5)*.717,-.057,.179+j*.36],[.713,.11,.356],'a49881' if (i+j)%2 else 'c8bda6','plaster',2,-11)
            block([(i-5)*.717,-.001,j*.36],[.086,.003,.086],'4a5255','plaster',2,-11,ry(45))
    for i in range(16):
        y=-(i+1)*DROP
        z=EDGE+i*RUN
        wood([0,y-.083,z+RUN/2],[2.45,.166,RUN],'895939',-11)
        wood([0,y-.02,z+.018],[2.454,.04,.036],'d19a57',-11)
        block([0,y+.001,z+RUN/2],[1.5,.002,RUN],'315451','rib',2,-11)
        for s in [-1,1]:
            block([s*.691,y+.002,z+RUN/2],[.025,.001,RUN],'ca9a5a','cloth',3,-11)
        rail(-1.103,y,z+.07)
        rail(-1.103,y,z+.245)
    for s in [-1,1]:
        if s<0:
            rod([s*1.103,.86,EDGE],[s*1.103,.86-16*DROP,EDGE+16*RUN],.049)
        for j in range(6):
            x=s*(1.15+j*.39)
            rail(x,-.006,EDGE-.09)
        rod([s*1.11,.87,EDGE-.09],[s*3.24,.87,EDGE-.09],.046)
        m.ball([s*1.136,.929,EDGE-.09],.076,'b28246','metal',8,.5,-16)
    # Solid walls surround the flat. The camera side is wild for the stair track.
    for s in [-1,1]:
        block([s*2.02,1.74,0],[2.98,3.5,.136],'ddbc87')
        wood([s*.509,1.215,0],[.078,2.43,.15],'ede0be')
        for t in [-1,1]:
            wood([s*.574,1.214,t*.086],[.123,2.428,.023],'ebdebe')
            wood([s*.627,1.214,t*.105],[.024,2.428,.027],'bfa887')
            wood([s*.537,1.214,t*.104],[.028,2.428,.019],'fff3d2')
            block([s*2.07,.505,.08*t],[2.86,1.01,.038],'56716d' if t>0 else '865136')
            for y in [.104,1.014,1.076]:
                wood([s*2.07,y,.113*t],[2.86,.065,.068])
            for i in range(10):wood([s*(.66+i*.296),.549,.11*t],[.035,.85,.037],'694533')
            for j in range(23):
                x=rng.uniform(.471,.521)
                y=rng.uniform(.07,2.14)
                wood([s*x,y,t*.0756],[.007,.018,.002],'946549',rot=rz(rng.uniform(-34,34)))
    wood([.505,1.123,-.084],[.018,.036,.003],'623721',rot=rz(-17))
    wood([.495,1.111,-.084],[.005,.018,.022],'a96b46')
    block([0,2.96,0],[1.1,1.14,.164],'ddb580')
    wood([0,2.385,0],[1.27,.123,.203],'f6e5c6')
    # Inward door folded back to a positive stop, on the far side.
    with m.at([-.533,0,-.12],ry(73)):
        wood([0,1.16,-.476],[.065,2.32,.954],'426160')
        for y,h in [(.57,.76),(1.63,1.04)]:
            for z in [-.27,-.68]:
                wood([.038,y,z],[.027,h,.32],'294845')
                wood([.054,y,z],[.024,h-.058,.259],'557570')
        m.ball([.114,1.076,-.88],.055,'d5a055','metal',8,.49,-16)
        wood([0,.038,-.853],[.19,.076,.09])
    for off,rot,wide in [([0,0,-5.3],0,7.9),([-3.35,0,-2.62],90,5.22),([-3.35,0,4.91],90,9.6),([3.67,0,2.39],-90,15),([0,0,10],180,9)]:
        with m.at(off,ry(rot)):
            block([0,.84,0],[wide,5.9,.123],'d8b483' if off[2]<0 else 'a2b8b0')
            wood([0,.496,.08],[wide,1,.046],'64432f' if off[2]<0 else '36504c')
            for y in [0,.87,1.,3.04]:
                wood([0,y,.128],[wide,.069,.09])
            for z in np.arange(-wide/2,wide/2,.39):
                wood([z,.46,.118],[.045,.853,.06])
            for j,x in enumerate(np.arange(-wide/2+1.,wide/2,2.13)):
                if off[2]<0 and j%2==0:
                    wood([x,1.915,.142],[.24,.336,.051],'5c341b')
                    m.ball([x,1.986,.298],[.12,.151,.12],'ffd474','grain',9,.61,-18)
                    rod([x,1.815,.142],[x,1.815,.307],.031,'be7d39',-16)
                    continue
                if off[2]<0:
                    wood([x,1.783,.104],[1.43,.916,.08],'774923')
                    wood([x,1.783,.156],[1.37,.869,.039],'e7b661')
                    block([x,1.79,.179],[1.25,.76,.02],'937354','elm',1)
                    block([x,1.93,.191],[1.25,.468,.012],'7aa195','plaster')
                    for j in range(11):
                        h=rng.uniform(.076,.294)
                        block([x+rng.uniform(-.55,.55),1.6+h/2,.2+j*.004],[.135,h,.012],rng.choice(['4f4731','69543e','8e5637']),'cloth')
                else:
                    block([x,1.94,.103],[1.34,1.85,.067],'c8e3ff','plaster',1,-18)
                    for a in [-.686,0,.686]:wood([x+a,1.964,.16],[.049,1.93,.089],'e1d0b1')
                    for a in [1.053,1.94,2.22,2.865]:wood([x,a,.16],[1.43,.052,.091],'edd9ac')
                    wood([x,1.032,.214],[1.55,.094,.221],'bd9468')
    block([0,3.37,1],[8,.12,17],'dfcca6','plaster',2,-13)
    # Stained glass, warm ground lights and a single urn of bay leaves.
    for x,z in [(-2.49,-4.52),(2.44,-4.37),(-2.59,2.58)]:
        with m.at([x,0,z]):
            m.lathe([0,0,0],[(0,.191),(.04,.21),(.104,.17),(.47,.274),(.50,.257),(.51,.296),(.56,.29),(.56,0)],'a96738','elm',12,.38,-13)
            for j in range(22):
                a=j*2.4
                with m.at([0,.44,0],ry(np.degrees(a))):
                    h=rng.uniform(.61,1.31)
                    r=.89-.47*h
                    rod([0,0,0],[.46*r,.71*h,0],.011,'465425')
                    m.quad([[.18*r,.36*h,0],[r*.49,.78*h,-.126],[r,h,0],[r*.52,.76*h,.121]],
                        rng.choice(['485727','63702d','344b29','58652b']),'cloth',spec=-13)
    for z in [-4.36,-1.68,1.4,4.05]:
        rod([0,3.21,z],[0,2.95,z],.034,'633620')
        m.lathe([0,3.22,z],[(-.204,.19),(-.17,.21),(-.14,.19),(-.12,.12)],'593316','metal',14,.52,-16)
        m.lathe([0,3.22,z],[(-.32,0),(-.235,.184),(-.176,.198),(-.158,.203),(-.112,.057),(.104,.056)],
            [col(c) for c in ['fff9b7','ffda76','ffc362','93532e','413126','61402a']],'grain',14,.33,-18)
    # Truck, toe plate and diamond-quilted cover.
    with m.at([1.836,0,1.84],ry(-8)):
        wood([0,.055,-.14],[.585,.038,.54],'916148')
        for s in [-1,1]:
            m.tube([[s*.196,.12,0],[s*.284,.12,0]],.12,'27232b','grain',12,.36,-10)
            rod([s*.207,.12,.036],[s*.207,1.32,.036],.028,'ab481d')
            rod([s*.207,1.31,.036],[s*.207,1.31,.226],.038,'342623')
        block([0,.79,0],[.525,.82,.216],'587670','cloth',3)
        for j in range(-5,6):
            for sign in [-1,1]:
                a=max(-.26,-.403-.132*j);v=min(.26,.403-.132*j)
                if a<v:rod([a*sign,.79+.132*j+a,-.11],[v*sign,.79+.132*j+v,-.11],.004,'9cafa4')
        wood([0,1.126,-.026],[.55,.094,.314],'41635a')
    block([0,-2.275,6.8],[8,.16,7],'53655b','plaster',1,-11)
    block([0,-1.14,3.57],[7,2.2,.032],'705441','panel')
    return m.pack()
