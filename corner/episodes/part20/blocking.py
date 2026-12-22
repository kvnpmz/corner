"""Standing Anywhere. Positions are metres, +Z down the road, left bank at -X."""
from math import sin,pi
from functools import lru_cache
import numpy as np
from model import A,rx,ry,rz,norm
from directions import COLUMNS
from motion import pulse,ease,keys,mix
import marv_pistol as gun

def inputs(): return gun.inputs()

ALLEY,ARRIVE,SHOES,PLANT=326,805,854,880
DOTS,K,THROW,LAND,FLASH,RING=1037,1191,1381,1399,1426,1544
START=FLASH-gun.PEAK
BANK=A([-2.73,.007,.84])
RAIL=A([.946,.782,.436])
HEIGHT=.9432
PASS=[916,1007,1104,1226,1345,1470]
def slip(f):
    return sum(pulse(f,t,8)*sin(.33*(f-t+4)) for t in PASS)
def coupe(f):
    if f<ALLEY:return A([2.33,-.15,-6.75]),np.eye(3)
    if f<ARRIVE:return A([1.55,0,-2.833]),ry(-5)
    u=max(0,(842-f)/37)
    return A([1.74+u*u*3.08,0,-3.25-u*u*11]),ry(-16*min(1,u*4))@rz(slip(f)*1.32)
def door(f):
    if f<ALLEY:return 58
    return 61*(ease(f,842,861)-ease(f,873,880))
def moving(f):return ARRIVE<=f<842
def seated(k,f):return (k=='G' and f<ALLEY) or ARRIVE<=f<SHOES
def tapping(f,s):
    if 450<=f<456 and s<0:return pulse(f,453,1.2)
    if 52<=f<337 or 929<=f<1029:return (.5+.5*sin(.91*f+s*pi*.5))**2
    return 0.
def present(f):return ease(f,336,349)-ease(f,395,413)
def screen(f):
    h=present(f)
    yaw=4+48*(ease(f,1004,1020)-ease(f,1218,1267))
    centre=A([.025,1.324+.002*sin(.117*f),.447])+h*A([-.023,-.028,.123])
    rot=ry(yaw)@rx(34+51*h-.39*(yaw-4))
    if f<1360:return centre,rot
    if f<=THROW:
        x,y,z,a,b=keys(f,[(1360,*centre,4,34),(1372,-.13,1.07,.402,-16,47),(THROW,-.49,1.215,.359,-43,73)])
        return A([x,y,z]),ry(a)@rx(b)
    start,_=screen(THROW)
    t=min(1,(f-THROW)/(LAND-THROW))
    return mix(start,BANK,t)+A([0,4.905*.6**2*t*(1-t),0]),ry(-43-120*t)@rx(73+17*t)
def owner(f):
    return ('stowed' if ARRIVE<=f<SHOES else 'both' if f<1361 else 'right' if f<=THROW else 'flight' if f<LAND else 'gravel' if f<FLASH else 'shards',
            'pocket' if f<1586 else 'right')
def tuck(f):return ease(f,1411,1418)-ease(f,1450,1455)
def pocket(p):return p['S']+p['C']@[.084,-.167,.183]
def reply(p,f):
    lift=ease(f,1586,1596); show=ease(f,1595,1612); offer=ease(f,1622,1644)
    C=p['C']
    # Draw straight up through the welt before bringing the case towards him.
    clear=ease(f,1595,1607)
    centre=pocket(p)+C@A([-.105*clear-.105*show,.114*lift+.028*show,.189*show])
    return mix(centre,[.47,1.295,.38],offer),ry(-90+23*show+16*offer)@rx(22*show-15*offer)
def base(actor,f,events,speech):
    c=dict.fromkeys(COLUMNS,0.)
    if actor=='S':return list(c.values())
    m=actor=='M'
    breath=sin(.119*f+(0 if m else 2))
    c.update(blink=.065 if m else .098,smile=-.19 if m else -.05,brow=-.22 if m else .04,
             lx=.17,ly=1.12,lz=.32,rx=-.17,ry=1.12,rz=.32)
    if seated(actor,f):
        xyz,R=coupe(f); x,y,z=xyz+R@[.37 if m else -.37,.378,-.239]
        angle=np.degrees(np.arctan2(R[0,2],R[2,2]))
        c.update(x=x,y=y,z=z,seat=1,bx=-12,by=angle,hips=angle,yaw=angle,pitch=1+breath)
        if f<ALLEY:
            t=ease(f,234,264)
            c.update(x=x-.062,bx=0,by=-14,yaw=-32+40*t,pitch=-7+9*t,gazeX=18-20*t,gazeY=-1+t,bz=7)
    elif m:
        pitch,yaw,gx,gy,brow=keys(f,[
            (0,22,4,0,-20,-.63),(12,19,4,0,-21,-.85),(22,24,4,0,-19,-.5),(343,24,4,0,-19,-.48),
            (356,16,3,0,-20,.06),(396,16,3,0,-20,.03),(412,24,4,0,-19,-.4),
            (573,24,4,0,-19,-.42),(593,21,4,0,-20,-.13),(653,23,4,0,-19,-.25),
            (669,21,9,24,-12,.25),(686,6,51,24,-4,.46),(749,12,48,25,-6,.03),
            (773,24,4,0,-19,-.38),(1025,24,4,0,-19,-.31),(1057,22,4,0,-21,.44),
            (1188,21,4,0,-20,.21),(1211,24,4,0,-18,-.02),(1266,24,4,0,-18,-.1),
            (1273,23,5,30,-8,-.23),(1287,8,62,7,-2,-.48),(1345,8,62,7,-2,-.48),
            (1359,23,4,0,-20,-.46),(1381,21,-42,-15,-11,-.41),(1398,22,-68,-6,-10,-.44),
            (1442,22,-68,-6,-10,-.36),(1461,7,-11,-5,-3,-.16),(1518,-3,1,0,-1,.14),
            (1545,-3,1,0,-1,.17),(1562,13,59,2,-24,-.18),(1598,13,59,2,-24,-.22),
            (1648,18,46,12,-24,-.36),(1673,17,46,12,-24,-.43),(1683,7,61,8,-3,-.49)])
        c.update(y=HEIGHT,by=4,hips=4,bx=.36*breath,pitch=pitch+6*(1-ease(f,653,669)+ease(f,748,773)-ease(f,1266,1273))+.48*breath,yaw=yaw,roll=-3*pulse(f,683,16),
                 gazeX=gx-1,gazeY=gy-(7-4*present(f))*(1-ease(f,653,669)+ease(f,748,773)-ease(f,1266,1273)),brow=brow,smile=-.29+.37*pulse(f,1521,26))
    elif f<ARRIVE:
        t=ease(f,656,669)
        c.update(x=.837,y=.962,z=-.78,bx=-9,by=-31,hips=-24,pitch=4-5*t,yaw=-31-12*t,
                 gazeX=-29+34*t,gazeY=-5*t,roll=-3,brow=.28*t)
    else:
        pitch,yaw,gx,gy=keys(f,[(860,-8,-108,6,-2),(1110,-8,-108,6,-2),(1121,29,-70,6,-19),
            (1138,29,-70,6,-19),(1147,0,-175,-22,1),(1174,1,-22,16,0),(1214,-7,-105,3,-2),
            (1265,-7,-105,3,-2),(1287,-7,-105,-8,4),(1345,-7,-105,-8,4),(1361,-7,-105,3,-2),(1546,-7,-105,3,-2),(1563,59,-66,13,-29),(1591,59,-66,13,-29),(1611,26,-103,-12,-25),
            (1622,26,-103,-12,-25),(1637,-9,-111,-1,-2)])
        c.update(x=RAIL[0],y=RAIL[1],z=RAIL[2],seat=1,by=-90,hips=-90,bx=3+.61*breath,
                 pitch=pitch+.4*breath,yaw=yaw,gazeX=gx,gazeY=gy,brow=.37*pulse(f,1249,24))
    return list(c.values())

@lru_cache(None)
def barrel(local):
    tr=gun._clip(gun.TAKE)[1][gun.PEAK]
    anchor=A([-.2,1.44,.105])
    d=norm(BANK-anchor)
    r=ry(np.degrees(np.arctan2(d[0],d[2]))-90)@rz(np.degrees(np.arcsin(d[1])))
    return anchor+.96*d-r@tr[:3,:3].T@tr[:3,3],r@tr[:3,:3].T
def ray(f):
    l=f-START;at,rot=barrel(l);tr=gun._clip(gun.TAKE)[1][l]
    return at+rot@tr[:3,3],rot@tr[:3,0]

def camera(f,shot):
    k=shot['id'];u=(f-shot['start'])/shot['duration']
    a,R=coupe(f)
    if k=='alley':
        # Identical entrance, then creep closer as she starts to speak.
        drift=max(0,f-335)/74
        return [-.23+.19*drift,.44+.16*drift,3.53-.375*drift],[.19,1.035+.129*drift,0],46-1.87*drift
    if k=='drop':return [-3.62,1.26,1.237],[-2.526,.57-.446*u,.828],63
    if k=='reach':return [-.445,1.216,1.402],[0,1.328,.116],41-4*u
    if k=='arrival':return A([2.92,.49,2.63]),a+[0,.77,.43],49
    if k=='shoes':return A([-.081,.107,1.34]),A([-.012,.24,.01]),79
    if k=='barrel':
        x,d=ray(FLASH); aim=x-.085*d
        return aim+A([.42,0,1.38]),aim,34
    if k=='grit':return BANK+[.255,.34,.535+.039*u],BANK+[0,.097,0],46
    if k in ('thread','letter'):
        x,R=screen(f)
        return x+[-.315,.051,-.042],x+[.014,.03,-.014],47 if k=="thread" else 43
    if k in ('sill','signal'):
        return a+[-1.83,1.24,.68],a+[-.53,1.101,-.14],34 if k=="sill" else 30
    if k=='swerve':return [5.39,.69,-2.12],[4.07,.931,-6.83+1.71*u],51
    if k=='green':return [2.61,1.48,1.18],[4.16+1.31*ease(f,279,298),1.68,10],39
    if k in ('dumpster','side','innocent'):
        return [.08+.164*u,1.42+.037*u,.43-.12*u],[.739+.012*u,1.618,-.63],{'dumpster':43,'side':23,'innocent':33}[k]
    if k=='watch':return [-.49,1.129,.22],[.827,1.36,.664],54
    if k=='help':
        return [-.24,1.12,.12],[.84,1.416,.51],34
    if k=='return':return [-.27+.121*u,.87+.124*u,3.35-.27*u],[.394,1.086+.145*u,.211],50-1.82*u
    if k=='pitch':
        x=ease(f,1365,1384)
        return [-.56,.54,3.36],[-.006-.487*x,1.085-.077*x,.086],51-4*x
    if k=='stare':return [1.08,1.335,1.46],[.061,1.57,.13],29-4*u
    if k=='peace':return [-.65,1.,2.03+.14*u],[0,1.32-.068*u,.10],44
    if k=='defence':return [.593,1.28,1.32],[.103,1.55,.164],35
    if k=='heaven':return [-.40,1.17,1.39],[0,1.51,.15],43
    if k=='essay':return [-.62+.638*ease(f,993,1034),1.15,1.47+.099*ease(f,993,1034)],[.03,1.426,.207],39
    if k=='news':return [.235,1.21,1.23],[.04,1.55,.18],34
    if k=='code':return [.41,1.14,1.44],[.04,1.46,.175],41
    return [-.045,1.232,1.12-.012*u],[.026,1.432,.162],51.8
