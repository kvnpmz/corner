"""The gala, a single-stall washroom and the floor of operations. Metres, Y up."""
from model import A, O, Mesh, ry, rx, rz, pi, col
from motion import ease
import numpy as np
BRASS='d89b48'
INK='15172a'
STONE='bbe0dd'
def block(m,p,size,c,tag=-10,tex='grain',**kw):
    m.box(p,size,c,tex,spec=tag,**kw)
def bar(m,a,b,r=.012,c=BRASS,tag=-11):
    m.tube([a,b],r,c,'metal',8,.37,tag)
def globe(m,p,r,c,tag=-10):
    m.ball(p,r,c,'grain',10,.7,tag)
def panes(m,x,y,z,w,h):
    block(m,[x,y,z],[w,h,.035],'202f54',-13,'flat')
    for s in (-1,1):
        block(m,[x+s*w/2,y,z+.016],[.071,h+.13,.088],BRASS,-11)
        block(m,[x,y+s*h/2,z+.02],[w+.08,.067,.089],BRASS,-11)
    for i in [-.27,0,.27]:
        block(m,[x+i*w,y,z+.03],[.019,h,.04],INK)
    for i in [-.34,.32]:
        block(m,[x,y+i*h,z+.03],[w,.018,.035],INK)
def chandelier(m,p):
    with m.at(p):
        bar(m,[0,.56,0],[0,2.1,0],.022)
        for radius,n,base in [(.74,22,.20),(.54,18,.02),(.34,14,-.16),(.14,9,-.31)]:
            m.lathe(O,[(base,radius),(base+.058,radius),(base+.07,radius-.019)],BRASS,'metal',28,.5,-11)
            for i in range(n):
                with m.at(O,ry(i*360/n)):
                    bar(m,[0,.62,0],[radius,base+.02,0],.008)
                    globe(m,[radius,base-.12,0],[.035,.13,.035],'ffe5a8',-12)
                    if i%2==0:
                        globe(m,[radius,base+.1,0],[.031,.057,.031],'fff2cf',-12)

def extra(m,x,z,y,angle,dress=False,ops=False):
    """Background silhouettes at the party and in the distant second rank."""
    with m.at([x,y,z],ry(angle)):
        c='61172b' if dress else '142038' if ops else '121223'
        m.lathe(O,[(-1.5,.25,.18),(-.53,.174,.139),(-.3,.16,.122),(-.087,.242,.123),(-.026,.155,.101)],c,'cloth',12,.48,-10)
        for s in (-1,1):
            bar(m,[s*.18,-.116,0],[s*.23,-.367,.079],.061,c,-10)
            bar(m,[s*.23,-.367,.079],[s*.145,-.223 if not ops else -.461,.24],.046,c,-10)
        globe(m,[0,.102,.016],[.095,.148,.106],'ab7155')
        globe(m,[0,.177,-.015],[.106,.108,.103],'241b25')
        # Brows and profile still read in the deep background.
        for s in (-1,1):
            globe(m,[.039*s,.108,.107],[.019,.008,.006],"261923")
            bar(m,[.021*s,.125,.11],[.056*s,.131,.098],.005,"312026",-10)
        globe(m,[0,.09,.116],[.013,.018,.018],"98533e")
        globe(m,[0,.051,.113],[.022,.003,.004],"562d2c")
        if dress: globe(m,[0,.199,-.091],.066,'301924')
        if ops:
            for s in (-1,1):
                globe(m,[s*.097,.103,.015],[.035,.056,.055],'131929')
                bar(m,[s*.098,.115,.008],[s*.088,.253,.008],.016,INK)
        else:
            globe(m,[0,-.077,.106],[.063,.093,.027],'eee0c0' if not dress else 'ae6049')
            if not dress: block(m,[0,-.048,.137],[.098,.041,.016],INK)

def hall(m):
    block(m,[0,-.04,-4],[12,.08,16],'3b2425')
    block(m,[0,4.76,-4],[12,.1,16],'664031')
    block(m,[0,2.25,-8.4],[12,5,.12],'743724')
    for i in (-1,0,1):
        panes(m,i*2.88,2.31,-8.27,2.73,3.8)
    for s in (-1,1):
        for j in range(7):
            with m.at([s*2.39,0,-8+j*1.52],ry(-90*s)):
                block(m,[0,2.47,0],[1.6,5,.21],'551a29',-10,'cloth')
                for i in range(10):
                    m.lathe([i*.142-.664,0,.124],[(0,.131),(1.6,.076),(4.72,.123)],'751c35','cloth',8,.5,-10)
                m.lathe([.69,0,.36],[(0,.231),(.18,.22),(.26,.163),(3.8,.14),(3.96,.21),(4.66,.25)],'c2884d','panel',12,.39,-11)
                for y in (.22,.32,3.72,3.77):
                    m.lathe([.69,0,.36],[(y,.176),(y+.04,.184)],'f8cd7e','metal',12,.4,-11)
                globe(m,[.69,2,.61],[.076,.22,.076],'ffd88d',-12)
                bar(m,[.69,1.58,.59],[.69,1.81,.59],.028)
        for j in range(4):
            extra(m,s*(.94+.34*(j%2)),-7.3+1.53*j,1.47+.041*j,-s*112,j%2==1)
            extra(m,s*1.46,-6.84+1.52*j,1.55,-s*64,j%2==0)
    chandelier(m,[0,3.19,-3.3])
    chandelier(m,[0,3.19,-6.71])
    for s in (-1,1):
        for x in (.753,.77):
            block(m,[s*x,.001,-4],[.01,.003,12],BRASS,-11)
def bathroom(m):
    # Verde antique tile, gilt edging, fanlight and walnut door.
    block(m,[0,-.032,0],[6,.06,5],'3b5556',-14,'plaster')
    for side in range(3):
        with m.at([[0,0,-1.192],[-1.408,0,.17],[1.408,0,.17]][side],ry([0,90,-90][side])):
            block(m,[0,1.65,-.072],[4.3,3.35,.142],'345254',-14,'plaster')
            for y,h,c in [(.06,.12,INK),(.14,.021,BRASS),(.99,.06,INK),(1.04,.023,BRASS),(1.08,.011,BRASS),(2.36,.06,BRASS)]:
                block(m,[0,y,.024],[4,h,.055],c,-11)
            if side: panes(m,0,1.815,.013,1.74,1.307)
            else: panes(m,.886,1.795,.022,.78,1.031)
    with m.at([-.345,0,-1.117]):
        for i in (-1,1):
            block(m,[i*.506,1.16,.01],[.086,2.32,.132],INK)
            block(m,[i*.486,1.14,.074],[.016,2.28,.012],BRASS,-11)
        block(m,[0,2.31,0],[1.1,.12,.1],INK)
        block(m,[0,1.151,0],[.93,2.244,.086],'694331',-10,'panel')
        for s in (-1,1):
            for x in (-.22,.22):
                y=1.125+s*.519
                block(m,[x,y,.046],[.396,.943,.014],'38232a',-10,'elm')
                block(m,[x,y,.057],[.345,.875,.016],'60352b',-10,'panel')
                for j in (-1,1):
                    block(m,[x+.171*j,y,.07],[.008,.876,.012],BRASS,-11)
                    block(m,[x,y+.435*j,.07],[.345,.009,.012],BRASS,-11)
        block(m,[0,.012,.02],[.927,.022,.04],'ffbd6a',-15)
        block(m,[.393,1.045,.066],[.107,.306,.029],BRASS,-11)
        block(m,[.398,1.048,.087],[.137,.079,.023],INK)
        block(m,[.398,1.048,.101],[.116,.046,.006],'9d2430',-16)
        bar(m,[.393,.964,.079],[.393,.964,.148],.021)
        bar(m,[.393,.964,.148],[.223,.964,.148],.017)
        for y in [.922,1.17]:
            globe(m,[.392,y,.085],.008,'281c1f',-11)
        for y in (1.3,1.69,2.05):
            globe(m,[.015,y,.079],.024,'d2a974',-11)
    # White porcelain and brass flush pipe.
    with m.at([0,0,.608]):
        m.lathe(O,[(0,.133,.178),(.059,.127,.164),(.103,.10,.138),(.202,.112,.156),(.309,.18,.229),(.396,.189,.251),
                   (.421,.187,.246),(.421,.14,.204),(.333,.125,.18),(.201,.04,.05)],'e7e5d6','plaster',24,.67,-10)
        m.lathe(O,[(.417,.192,.251),(.445,.19,.25),(.448,.143,.206),(.42,.14,.2)],'edeede','metal',24,.59,-10)
        m.lathe(O,[(.272,.089,.123),(.272,0,0)],'28434e','metal',24,.49,-10)
        bar(m,[0,.204,.218],[0,.751,.218],.024)
        bar(m,[-.063,.715,.218],[.027,.715,.218],.018)
    # Automatic faucet, sensor in the upright.
    with m.at([.461,0,.439]):
        m.lathe(O,[(0,.141),(.036,.131),(.167,.077),(.633,.079),(.72,.141),(.773,.245),(.83,.251),(.838,.225),(.732,.077),(.725,0)],STONE,'plaster',24,.62,-10)
        m.lathe(O,[(.734,.051),(.735,0)],'423638','metal',16,.5,-11)
        m.tube([[0,.801,.178],[0,1.141,.178],[0,1.176,.15],[0,1.176,.041],[0,1.156,.014],[0,1.125,.014]],.026,'ddae60','metal',12,.4,-11)
        m.lathe([0,0,.178],[(.829,.054),(.856,.044),(.86,.03)],BRASS,'metal',12,.48,-11)
        block(m,[0,.995,.15],[.036,.051,.009],INK)
        block(m,[0,1.0,.144],[.018,.012,.005],'731d26',-11)

def operations(m):
    block(m,[0,-.04,-.36],[12,.08,7],'191f36')
    block(m,[0,1.84,-3.32],[12,4,.21],'202839')
    block(m,[0,3.49,-.41],[12,.092,7],'182535')
    for z in (-.75,-1.93,-3.03):
        for j in range(-3,4):
            block(m,[j*1.65,3.39,z],[1.58,.054,.21],'acd5dc',-12)
    for i in range(-6,7):
        x=i*.959
        block(m,[x,1.72,-3.18],[.049,3.6,.11],'657484')
        for j in range(3):
            block(m,[x+.479,.805+j*.833,-3.167],[.896,.794,.126],INK)
            block(m,[x+.479,.805+j*.833,-3.092],[.82,.71,.036],'224766',-17,'flat')
    for j in range(-3,4):
        x=.92*j
        for z in (0,-1.41):
            with m.at([x if not z else x-.434,.246 if z else 0,z]):
                block(m,[0,.717,.51],[.917,.095,.559],'36435b')
                block(m,[0,.38,.684],[.89,.707,.16],INK)
                block(m,[0,1.027,-.245],[.51,.705,.124],INK)
                block(m,[0,.466,0],[.523,.105,.477],INK)
                for s in (-1,1):
                    with m.at([s*.214,.768,.565],ry(s*12)):
                        block(m,[0,.125,0],[.051,.245,.044],'76818c')
                        block(m,[0,.196,0],[.398,.237,.05],'161826')
                        block(m,[0,.196,-.03],[.37,.203,.01],'2c7497',-17)
                        block(m,[0,.194,.026],[.144,.058,.007],'383847')
                        for u in range(5):
                            block(m,[.073+u*.021,.108,.028],[.012,.006,.003],'ef8251' if u==4 else '3ae0d4',-16)
                if z or j not in (-1,0):
                    extra(m,0,0,1.053,17*(-1)**j,False,True)
def motion(m,f,scene):
    if scene=='bath' and 239<=f<264:
        block(m,[.021+.055*ease(f,243,250),1.048,-1.001],[.064,.057,.031],'efd19a',-11)
    if scene=='bath' and f>=509:
        for i in range(14):
            s=(-1)**i
            x=.14*s+.018*s+.027*np.sin(i*37)
            z=.055-s*.035+.122+.061*np.cos(i*25)
            globe(m,[x,.077-.152*(z-.135),z],.0025+.001*(i%3),'c3dcdf',-11)
def command(m):
    operations(m)
    # Reveal two near listeners facing the main wall. Keep the centre aisle clear.
    for i,x in enumerate((-1.12,-.36,.40)):
        with m.at([x,0,1.67],ry(-5+i*4)):
            block(m,[0,.64,0],[.75,.13,.453],'353f50')
            block(m,[0,.866,0],[.68,.342,.074],INK)
            block(m,[0,.874,.039],[.642,.28,.009],'0c2442',-18,'flat')
            for j in range(10):
                block(m,[-.27+.055*j,.718,.125],[.041,.014,.078],'56a8ab' if j%3 else 'ff885e',-16)
    for i,x in enumerate([-.781,.061]):
        extra(m,x,2.218,.948,176-12*i,False,True)
        block(m,[x,.681,2.41],[.57,.571,.116],'171d2d')
        for side in (-1,1):
            globe(m,[x+side*.111,1.056,2.195],[.025,.066,.059],'667289',-11)
        a=np.linspace(0,pi,14)
        m.tube(np.stack([x+.124*np.cos(a),1.051+.16*np.sin(a),np.full_like(a,2.2)],1),.012,'6b7886','metal',7,.6,-11)
def build(name):
    m=Mesh()
    {'hall':hall,'bath':bathroom,'desk':operations,'room':command}[name](m)
    return m.pack()
