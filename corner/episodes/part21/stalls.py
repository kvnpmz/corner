"""Bellevue • two stalls, sprung doors, hotel luggage and the listening device."""
from math import sin,cos,pi
import numpy as np
from model import Mesh,A,ry,rx,rz,norm,mix
import blocking as b
from motion import ease as E,keys
BR='deb16a'
HI='ffe4a4'
BLACK='211c24'
def block(m,x,y,z,w,h,d,c,tex='elm',tag=-20):
    m.box([x,y,z],[w,h,d],c,tex,5,tag)
def bar(m,a,z,r,c=BR):
    m.tube([a,z],r,c,'metal',10,.43,-21)
def panel(m,w,h):
    block(m,0,0,0,w,h,.025,'14453d')
    for s in (-1,1):
        for width,t,col in [(.044,.015,'235346'),(.011,.026,'41725e'),(.006,.028,'b48b4e')]:
            d=.057-width/2
            block(m,0,s*(h/2-d),0,w-2*d,width,t*2,col)
            block(m,s*(w/2-d),0,0,width,h-2*d,t*2,col)
def porcelain(m,lid):
    m.lathe([0,0,.047],[(0,.132,.18),(.042,.139,.182),(.084,.119,.15),(.178,.103,.155),
        (.284,.168,.215),(.393,.19,.25),(.416,.188,.247),(.416,.149,.201),(.293,.089,.153)],
        'f3f0df','plaster',22,.56,-22)
    m.lathe([0,0,.047],[(.418,.181,.239),(.438,.184,.24),(.441,.139,.202),(.416,.139,.201)],
        'cbbb9a','metal',22,.32,-22)
    if lid:
        m.lathe([0,0,.047],[(.441,.181,.247),(.456,.191,.25),(.468,.184,.241),(.471,0,0)],'fff9e4','plaster',22,.54,-22)
    bar(m,[0,.22,-.196],[0,.83,-.196],.026)
    bar(m,[0,.805,-.196],[0,.805,-.37],.036)
    for y in (.43,.61,.68,.74,.83):bar(m,[0,y,-.196],[0,y+.026,-.196],.043)
    bar(m,[-.112,.735,-.196],[0,.735,-.196],.014)
    for s in (-1,1):
        block(m,s*.095,.436,-.135,.046,.036,.071,BR,'metal',-21)
def room():
    m=Mesh()
    block(m,.51,-.05,.65,4,.10,5,'f4dfbb','grain',-23)
    block(m,.51,1.45,-.398,4,3,.043,'efd7b3','plaster',-24)
    for i in range(2):
        x=1.1*i
        with m.at([x,0,0]):porcelain(m,i==0)
        with m.at([x,1.29,-.331]):panel(m,1.045,1.27)
        with m.at([x,1.05,1.83]):panel(m,1.06,1.714)
        bar(m,[x+.33,1.07,1.795],[x+.55,1.07,1.795],.012)
    for x in (-.55,.55,1.65):
        with m.at([x,1.05,.723],ry(90)):panel(m,2.18,1.714)
        block(m,x,.976,1.796,.057,1.85,.065,'164238')
        block(m,x,.078,1.796,.076,.156,.084,BR,'metal',-21)
        for y in (.28,1.75):
            bar(m,[x,y,1.74],[x,y+.117,1.74],.027)
    block(m,2.14,1.35,1.33,.072,2.7,4.2,"dcb888","plaster",-20)
    block(m,.54,1.02,2.68,4,2,.074,'faf0d8','plaster',-24)
    for i in range(2):
        with m.at(b.HINGE+[i*1.1,0,0]):
            for s in (-1,1):
                z=s*.066
                bar(m,[.107,0,z],[.047,0,z],.008)
                bar(m,[.097,0,z],[.118,0,z],.026)
            bar(m,[.05,0,-.077],[.05,0,.077],.009)
            for z in [-.053,.053]:
                bar(m,[.05,0,z],[.05,0,z*1.08],.016,'8f6540')
                bar(m,[.05,0,1.09*z],[.05,0,z*1.16],.011,BLACK)
            with m.at([.05,0,0],rx(90)):
                m.lathe([0,0,0],[(-.053,.015),(-.053,.049),(-.051,.05),(.051,.05),(.053,.049),(.053,.015),(-.053,.015)],'fff7e9','grain',26,.58,-25)
                for r in [.024,.034,.042,.048]:
                    m.lathe([0,0,0],[(.0531,r),(.0531,r+.0006)],'cbbba1','grain',24,.35,-25)
    return m.pack()

def paper(m,t):
    spine=b.sheet(t)
    grid=[]
    for i,q in enumerate(spine):
        v=i/16
        grid.append([q+[.007*v*(u**2-.4)+.011*u*v+.0027*v*sin(4*v+t*.12+u),.004*u*v+.003*v**8*sin(7*u),u*.052] for u in np.linspace(-1,1,7)])
    a=A(grid)
    for i in range(16):
        for j in range(6):
            quad=a[[i,i+1,i+1,i],[j,j,j+1,j+1]]
            m.quad(quad,'fbfaff','grain',(.17,.12),ofs=(j/6,i/16),spec=-25)
    for line in (a[:,0],a[:,-1]):m.tube(line,.00133,'fff7df','grain',4,.5,-25,cap=False)
    m.tube(a[-1],.0016,'fff7e2','grain',4,.5,-25,cap=False)

def luggage(m):
    # Origin on floor at centre of footprint, long dimension along Z.
    block(m,0,.196,0,.156,.30,.432,'d49a55','elm',-26)
    for s in (-1,1):
        x=s*.077
        block(m,x,.196,0,.006,.266,.398,'e2ab67','cloth',-26)
        for z in (-.18,.18):
            block(m,x,.196,z,.011,.30,.017,'845034')
            for y in (.062,.33):
                block(m,x,y,z,.012,.037,.067,BR,'metal',-21)
                bar(m,[x,y,z],[x*1.12,y,z],.005,HI)
        for y in (.05,.34):
            block(m,x,y,0,.008,.011,.422,'784423')
        for z in (-.204,.204):
            block(m,x,.2,z,.007,.295,.01,'965931')
            for y in (.062,.33):block(m,0,y,z,.166,.037,.033,BR,'metal',-21)
        for z in (-.175,.175):
            bar(m,[s*.056,.002,z],[s*.056,.048,z],.013)
            bar(m,[s*.056,.0,z],[s*.056,.009,z],.017,'967141')
        block(m,0,.349,s*.141,.081,.012,.056,BR,'metal',-21)
        bar(m,[0,.35,s*.071],[0,.404,s*.071],.008)
    block(m,-.021,.196,.217,.005,.297,.005,'643220')
    bar(m,[0,.403,-.071],[0,.403,.071],.014,'472a25')
def case_origin(t):
    return A([.659,.42*(1-E(t,96,117)),.553])
def shoe(t,s):
    track=([(5,1.3,2.84,181),(35,1.3,2.18,183),(65,1.29,1.01,191),(90,.932,.512,337),(963,.932,.512,351),(973,.851,.54,335)]
        if s<0 else [(5,1.0,2.85,182),(20,1,2.57,185),(50,1,1.49,181),(79,1.223,.573,375),(985,1.223,.573,375),(995,1.342,.595,391)])
    x,z,angle=keys(t,track)
    h=0
    for start,finish,amp in ([(18,35,.07),(39,65,.085),(68,90,.077),(963,973,.018)] if s<0 else [(5,20,.074),(24,50,.088),(53,79,.082),(985,995,.021)]):
        h+=amp*sin(pi*E(t,start,finish))
    # Settle onto the instep as he reaches to bolt the door.
    angle+=s*4*b.phase(t,90,104,115,145)
    return A([x,h,z]),ry(angle)
def neighbour(m,t):
    with m.at([.62,.0,2.52],ry(88*(1-E(t,3,15)))):
        block(m,.53,.96,0,1.06,1.88,.051,'6f412a')
        block(m,.53,.125,-.036,1.04,.194,.026,BR,'metal',-21)
    for s in [-1,1]:
        o,R=shoe(t,s)
        with m.at(o,R):
            block(m,0,.016,-.03,.117,.031,.112,'321d1d')
            m.lathe([0,0,.064],[(.004,.059,.14),(.021,.064,.148),(.028,.062,.147)],'321b18','elm',16,.33,-27)
            m.lathe([0,0,.065],[(.026,.063,.144),(.034,.065,.143),(.059,.059,.133),(.076,.045,.108),(.082,0,0)],'8b3026','elm',16,.51,-27)
            m.ball([0,.079,-.001],[.055,.071,.08],'63211c','elm',10,.49,-27)
            for j in range(3):
                bar(m,[-.027,.115-.006*j,.059+.011*j],[.027,.115-.006*j,.061+.011*j],.003,'311812')
            m.lathe([0,0,0],[(.099,.084,.091),(.131,.086,.092),(.135,.077,.085),(.16,.079,.084),(.20,.09,.084),(.35,.079,.088),(.56,.111,.11)],'986343','Bweave',12,.5,-20)
    if t>95:
        with m.at(case_origin(t)):luggage(m)

def attachment(t,tip):
    if t>=b.SNAP:
        return case_origin(t)+[-.056,.024,.175],'foot'
    return tip+[.025,0,0],'tip'

def bug(m,t,tip):
    o,_=attachment(t,tip)
    with m.at(o):
        block(m,-.025,0,0,.025,.025,.037,'222731','metal',-21)
        for s in [-1,1]:
            z=s*(.015+.009*(1-E(t,b.SNAP-2,b.SNAP)))
            m.tube([[-.023,.0,s*.011],[-.007,0,z],[.009,0,z],[.014,0,z*.72]],.0034,HI,'metal',6,.4,-21)
        for j in range(-2,3):block(m,-.026,j*.0036,.019,.018,.001,.003,'acb8bf','metal',-21)
        m.ball([-.039,.006,.008],.0036,'51ffaa' if t>=b.SNAP else 'ca2714','flat',6,.4,-28)
def applicator(m,c):
    hand,bend,tip=b.tool(c)
    t=c['clock']
    axis=norm(bend-hand)
    m.tube([hand-.076*axis,hand+.083*axis],.021,'252837','rib',10,.42,-21)
    for a in (-.065,.061,.076):
        bar(m,hand+a*axis,hand+(a+.007)*axis,.022)
    for j in range(3):
        bar(m,mix(hand,bend,j/3),mix(hand,bend,(j+1)/3),.012-j*.0027,'b9b2a3')
    m.ball(bend,.011,BR,'metal',8,.54,-21)
    bar(m,bend,tip,.005,'ccd2c7')
    bar(m,tip-.02*norm(tip-bend),tip,.008,'46475a')
    block(m,*(hand+[-.016,.064-.022*c['press'],.022]),.023,.014,.031,'ec4b25','metal',-21)
    bug(m,t,tip)
