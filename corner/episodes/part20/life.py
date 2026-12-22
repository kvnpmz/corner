"""Company in the street. Each piece has a local texture frame and one cached cut."""
import numpy as np
from math import sin,cos,pi
from functools import lru_cache
from model import A,Mesh,rx,ry,rz,norm,align
from pink_coupe import _place
from motion import ease
import blocking as b
IRON='333042'
STONE='d5ba94'
CREAM='ffe3b4'
def box(m,x,y,z,w,h,d,c,t='plaster',tag=-18,rot=None,scale=1):
    m.box([x,y,z],[w,h,d],c,t,scale=scale,spec=tag,rot=rot)
def pole(m,a,b,r,c=IRON,t='metal',s=6):
    m.tube([a,b],r,c,t,s,.07,-18)
def cloth(i):
    return COATS[(i+(i//9)*2)%9]
def cut(fn):
    @lru_cache(None)
    def build(*args):
        m=Mesh();fn(m,*args)
        return m.pack()
    return build
def place(m,pack,at,R=np.eye(3)):
    p=m.pos+m.rot@at;r=m.rot@R
    for t,v in pack.items():m.batches[t].append(_place(v,p,r))
COATS=['af452d','17616d','e3b04b','813246','415a7f','ac8668','64814f','f7e9ce','43395c']
HAIR=['432226','26161d','653a22','b68148','211823','9e6541','666060']
SKIN=['c8754d','a76243','e09967','ea966d','824531','b67358','f2ad76']
@cut
def head(m,i):
    skin=SKIN[i%7];hair='ab7838' if i==9 else HAIR[i%7]
    m.lathe([0,0,0],[(-.121,.023,.038,0,.046),(-.104,.059,.074,0,.021),(-.065,.082,.088,0,.015),(-.015,.09,.102),(.048,.087,.097),(.092,.069,.076),(.106,0,0)],skin,'skinwash',sides=10,soft=.08,spec=-18)
    for s in (-1,1):
        # Stepped brow, edge of socket, sclera, iris, cheek and ear.
        for x,y,z,w,h,c,tilt in [(.035,.017,.097,.053,.012,hair,9),(.056,.018,.089,.023,.008,hair,-14),(.034,.002,.098,.043,.015,'643324',5),(.033,.001,.100,.032,.009,'f7d8bc',4),(.03,.001,.102,.011,.012,'261520',0),(.041,-.009,.096,.029,.004,'8a4837',-3),(.048,-.024,.091,.032,.008,skin,19),(.089,-.024,0,.024,.056,skin,7)]:
            box(m,s*x,y,z,w,h,.009,c,'skinwash',rot=ry(s*17)@rz(s*tilt))
    pole(m,[0,.012,.094],[0,-.04,.123],[.009,.017],skin,'skinwash',5)
    box(m,0,-.048,.112,.03,.006,.012,'652f24','skinwash')
    box(m,0,-.071,.105,.058,.009,.006,'512226','skinwash')
    box(m,.003,-.079,.103,.039,.006,.007,'bc6544','skinwash')
    m.ball([0,.066,-.012],[.103,.064,.117],hair,'locks',8,.02,-18)
    for j in range(12):
        a=2*pi*j/12
        y=.04-.05*(1-cos(a))-(.17 if i%3==0 and i%2==0 and cos(a)<.5 else 0)
        pole(m,[.056*sin(a),.103+.013*sin(j*15),.057*cos(a)],[.097*sin(a+.17),y+.011*sin(1.7*j),.11*cos(a)],[.051,.016],hair,'locks',5)
    for s in (-1,1):
        box(m,.047*s,-.024,.091,.041,.009,.01,'bd714f','skinwash',rot=ry(21*s)@rz(17*s))
        box(m,.031*s,.007,.104,.042,.004,.006,'552729','skinwash',rot=ry(12*s)@rz(5*s))
        box(m,.033*s,.001,.106,.014,.011,.005,'3c1b1c','skinwash')
        box(m,.032*s,.003,.109,.004,.004,.002,'f4d2a9','skinwash')
        for j in range(3):
            pole(m,[.029*s,.094-.009*j,.051+.007*j],[s*(.072+j*.008),.05-.013*j,.077-.011*j],[.025,.007],hair,'locks',5)
    if i==7:
        m.lathe([0,0,0],[(.036,.106),(.096,.108),(.104,.132),(.169,.127),(.178,.01)],'ede3c8','cloth',sides=9,spec=-18)
@cut
def torso(m,i):
    c=cloth(i)
    m.lathe([0,0,0],[(-.072,.164,.123),(.13,.142,.106),(.38,.189,.127),(.478,.21,.108),(.528,.075,.071)],c,'thread',sides=8,spec=-18,soft=.09,tile=(2,1.8))
    pole(m,[0,.472,0],[0,.61,.01],.067,SKIN[i%7],'skinwash')
    for s in [-1,1]:box(m,.056*s,.457,.106,.093,.154,.022,CREAM if i%2 else IRON,'thread',rot=rz(-s*32))
    box(m,0,.032,0,.332,.044,.248,IRON,'elm')
    if i==7:
        box(m,0,.113,.123,.268,.58,.023,'ece6cd','thread')
        box(m,0,.035,.145,.317,.052,.02,'a33829','thread')
@cut
def arm(m,i,s):
    c=cloth(i)
    pole(m,[0,0,0],[.043*s,-.284,-.015],[.074,.056],c,'thread')
    pole(m,[.043*s,-.284,-.015],[.061*s,-.512,.081],[.057,.043],c,'thread')
    m.ball([.061*s,-.554,.088],[.038,.067,.051],SKIN[i%7],'skinwash',6,.07,-18)
    if i==0:
        for j in (-1,1):pole(m,[.061*s,-.555,.088],[.072*s,-.692,.09+j*.086],.008,IRON)
        box(m,.072*s,-.822,.09,.168,.307,.27,'dea95e' if s>0 else '337677','thread')
        box(m,.072*s,-.72,.09,.171,.023,.271,'faf0cf','thread')
@cut
def shoe(m,i):
    box(m,0,-.038,.053,.124,.10,.257,'332129' if i%3 else 'e6c596','elm')
    box(m,0,-.077,.053,.13,.027,.262,'291e29','elm')
@cut
def pants(m,i,upper):
    c=['393449','6a5240','354860'][i%3]
    pole(m,[0,0,0],[0,-1,0],[.098,.073] if upper else [.074,.06],c,'thread',7)
def leg(m,i,hip,foot):
    dz=foot-hip
    k=(hip+foot)*.5+norm(A([0,dz[2],-dz[1]]))*np.sqrt(max(0,.436**2-dz@dz/4))
    for a,t,up in [(hip,k,True),(k,foot,False)]:
        d=t-a
        place(m,pants(i,up),a,align(-d)@np.diag([1,np.linalg.norm(d),1]))
    place(m,shoe(i),foot)
def cadence(i):
    # A slight spread in walking speed within a stream keeps enough room for the feet.
    if i in (0,4,8,12,16,20):return 27+(i*5)%9+.23*i
    speed=(.038 if i<24 else .0285)+.0014*sin(.71*i)
    if i in (5,9):speed=.041 if i==5 else .042
    if i==21:speed=.032
    return (1.14+.097*(i%4))*(.935+.034*(i%5))/speed
def step(i,f,s):
    period=cadence(i)
    u=(f/period+.381*i+(.5 if s<0 else 0))%1
    stride=1.14+.097*(i%4)
    z=stride*(.25-u+ease(u,.5,1))
    return z,.128*max(0,-sin(u*2*pi)),sin(2*pi*u),stride/period
def sideways(i,z):
    if i%4==0:return -.151*ease(z,-.92,.55)
    return -.064*ease(-z,3.61,5.22)
def shoe_offset(i,f,s,z):
    if i>=24 or i%4>1:return 0.
    size=.935+.034*(i%5)
    direction=1 if i%4==0 else -1
    stride=(1.14+.097*(i%4))*size*direction
    u=(f/cadence(i)+.381*i+(.5 if s<0 else 0))%1
    mid=z+stride*(.25-u)
    shift=sideways(i,mid)*(1-ease(u,.5,1))+sideways(i,mid+stride)*ease(u,.5,1)
    return (shift-sideways(i,z))*direction/size
def walker(m,i,f,x,y,z,angle,still=False):
    size=.935+.034*(i%5)
    starts={k:len(v) for k,v in m.batches.items()}
    with m.at([x,y,z],ry(angle)*size):
        hip=.908 if still else .909+.021*cos(4*pi*(f/cadence(i)+.381*i))
        place(m,torso(i),[0,hip,0])
        place(m,head(i),[0,hip+.662,.022],ry(11*sin(.063*f+i) if not still else 12*sin(.03*f))@rx(6 if still else 0))
        for s in [-1,1]:
            dz,h,q,_=step(i,f,s)
            if still:dz,h,q=.074*s,0,.093*s
            dx=0 if still else shoe_offset(i,f,s,z)
            leg(m,i,A([.091*s,hip,0]),A([.091*s+dx,.09+h,dz]))
            if still and i==7 and s<0:
                elbow=A([-.171,hip+.154,.123])
                hand=A([-.081,hip+.526+.046*cos(.058*f),.237])
                pole(m,[-.183,hip+.426,0],elbow,.069,cloth(i),'thread')
                pole(m,elbow,hand,[.062,.046],cloth(i),'thread')
                m.ball(hand,[.046,.053,.044],SKIN[i%7],'skinwash',6,.07,-18)
                pole(m,hand,hand+[.071,.041,-.052],.009,CREAM)
                pole(m,hand,hand+[-.053,-.03,.039],.01,CREAM)
                tip=hand+[-.053,-.03,.039]
                m.ball(tip,.012,'ec9c43','grain',5,.07,-32)
                for j in range(5):
                    t=(f*.018+j*.2)%1
                    a=tip+[-.113*t+.027*sin(9*t),.302*t,.07*t]
                    pole(m,a,a+[.018*sin(t*10),.054,.017],.009*(1-t)+.002,'b9b2a7','plaster',4)
            else:place(m,arm(i,s),[.183*s,hip+.426,0],rx(51*dz))
        m.lathe([.131,.004,-.113],[(0,.21,.343),(.001,0,0)],"766454","plaster",sides=9,spec=-18)
    if not still:
        for k,v in m.batches.items():
            for block in v[starts.get(k,0):]:block[:,11]=-81-i
def routes(f):
    # Long walks without wrapping in sight. Positive and negative traffic on both pavements.
    for i in range(24):
        lane=i%4
        direction=1 if lane in [0,3] else -1
        speed=step(i,f,1)[-1]*(.935+.034*(i%5))
        z=[-3.165,-2.95,-8.9,-29][lane]+(i//4)*(-2.7 if lane==0 else 2.63 if lane==1 else -2.41 if lane==2 else 2.14)+direction*speed*f
        # Stagger the gaps at the passenger window and behind the low reverse.
        z+={5:1.42,9:.23,17:-.49}.get(i,0.)
        x=[-.754,.725,13.36,14.14][lane]
        if lane in (0,1):x+=sideways(i,z)
        if z>5 or z< -38:continue
        yield i,x,z,0 if direction==1 else 180
    for j in range(7):
        i=51+j
        z=-2.38-1.87*j-step(i,f,1)[-1]*(.935+.034*(i%5))*f
        yield i,-.014,z,180
    for j in range(16):
        i=j+32
        speed=step(i,f,1)[-1]*(.935+.034*(i%5))
        if j%2:
            z=-5.-(j//2)*2.02-speed*f
            yield i,-1.453,z,180
        else:
            z=-8.46-(j//2)*2.13+speed*f
            yield i,-2.068,z,0
@cut
def wheel(m,r):
    pole(m,[-.082,0,0],[.082,0,0],r,'1c1c29','elm',12)
    pole(m,[-.088,0,0],[.088,0,0],r*.62,'8b8683','metal',10)
    pole(m,[-.092,0,0],[.092,0,0],r*.33,IRON,'metal',8)
@cut
def vehicle(m,kind,i):
    long=kind in ['tram','truck']; van=kind=='van'
    w,h,d={'tram':(2.48,3.32,12),'truck':(2.44,3.52,9.3),'van':(1.99,2.38,4.85),'car':(1.77,1.42,3.87)}[kind]
    body=['9e3c2f','2f6975','edb83f','465274','e3d1ac','45625c'][i%6] if not van else '929297'
    top=d*.5;cab=2.06 if long else d*.62
    r=.443 if long else .32
    box(m,0,.4,0,w*.99,.29,d-.052,IRON,'metal')
    box(m,0,h*.354,0,w,h*.328,d,body,'plaster')
    box(m,0,.497,top+.026,w*.99,.123,.089,'433640','metal')
    box(m,0,h-.071,0,w*.974,.148,d-.11,body,'plaster')
    if kind=='truck':
        box(m,0,h*.59,-1.03,w+.016,h*.818,d-cab+.014,'ccc2a7','ribs')
        for s in (-1,1):box(m,s*w*.505,h*.623,-1.04,.021,.47,d-cab,body)
    if van:
        box(m,0,1.59,-.91,w+.012,1.46,d-1.808,body,'metal')
        for s in (-1,1):
            box(m,s*.477,1.6,-top-.023,.823,.65,.031,'27293c','metal')
            box(m,s*.9,.79,-top-.064,.134,.52,.075,'dd271b','grain')
        box(m,0,1.35,-top-.041,.029,1.94,.03,IRON)
    glass=h*.72
    box(m,0,glass,top-cab,w*.92,.38*h,.12,'262133','metal')
    for s in (-1,1):
        x=s*(w*.48)
        for z in (top-.16,top-cab+.12):
            box(m,x,glass,z,.084,h*.46,.118,body)
        box(m,s*w*.34,h*.39,top+.025,.336,.142,.045,'ffe4a6','grain',-32)
        box(m,s*w*.335,h*.39,-top-.025,.287,.128,.056,'c62e18')
        for z in (-top+1,top-.92):place(m,wheel(r),[x,r,z])
        if long:place(m,wheel(r),[x,r,-top+2.13])
        if kind=='tram':
            # The passengers stand inside the window posts, against a recessed interior.
            box(m,x*.73,glass,-.91,.09,h*.42,d-2.13,'243343','metal')
            for j in range(8):
                box(m,x*1.02,glass,top-2.31-j*1.21,.12,1.36,.092,body)
                place(m,head(3+j%4),[x*.907,glass-.17+j%3*.08,top-2.93-j*1.21],ry(90*s))
                box(m,x*.904,glass-.485+j%3*.08,top-2.93-j*1.21,.182,.421,.36,COATS[j%7],"thread")
        if kind=='car':box(m,x*.92,h*.68,-1.21,.12,.51,1.39,'253046','metal')
        box(m,x*.96,h*.443,-.1,.039,.068,d-.25,CREAM)
    box(m,0,.741,top+.057,.58,.163,.048,IRON,'metal')
    for j in range(4):box(m,0,h*.375+j*.048,top+.036,.671,.024,.033,IRON,'metal')
    place(m,head(i%6),[.38,glass+.026,top-.68],ry(-34 if van else -5))
    box(m,.38,glass-.31,top-.68,.419,.427,.268,COATS[i%9],'thread')
    box(m,0,.033,0,w+.207,.011,d+.32,'36313b','plaster')
