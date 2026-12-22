"""Pin the scaled pads on the lit side, direct elbows with poles. Clothing follows the solved skeleton."""
import numpy as np
from math import sin
from hands import body,blend,hang,spec,repose,touching,thigh,SIDES,rig,drawn
from model import A,rx,ry,rz,norm,Y
from motion import ease,pulse,mix
import blocking as b

def ride(k,p,f):
    a,R=b.coupe(f)
    arms,ankles={},{}
    for s,side in SIDES:
        outside=(s>0)==(k=='M')
        ankles[side]=(a+R@[(.37 if k=='M' else -.37)+s*(.101 if outside else .138),.295,.534 if outside else .586],R@ry(s*4),R@rx(-90))
        if k=='M':
            radial=R@rx(23)@[s*.976,.218,0]
            point=a+R@[.37,.879,.318]+.174*radial
            fingers=R@norm(A([0,.29,1.]))
            arms[side]=spec(point-.084*fingers+.037*radial,R@[s*.39,-1,-.39],fingers,-radial,'wheel')
        else:
            arms[side]=spec(p['origin']+R@[s*.173,.304,.279],R@[s*.255,-1,-.39],R@[-s*.31,-.04,1],-Y,'lap')
    if k=='G' and f<b.ALLEY:
        sh=p['P']['upperarm01.R']
        length=lambda x,y:np.linalg.norm(rig.head[x+'.R']-rig.head[y+'.R'])
        elbow=sh+norm(a+[-.822,1.068,-.169]-sh)*length('upperarm01','lowerarm01')
        wrist=elbow+norm(A([-.53,-.32,1.]))*length('lowerarm01','wrist')
        arms['R']=spec(wrist,elbow-sh,[-.32,-.36,1],[0,-1,-.4],'loose')
    return repose(p,arms,ankles)

def pad(p,side,n=1):
    return drawn(p,side,rig.tip(p['R'],p['P'],f'finger{n}-3.{side}'))

def thumb(f,s):
    t=b.tapping(f,s)
    return A([s*(.024+.002*sin(.6*f)*t),-.011+.011*t,-.011-.005*(1-t)])
def text(p,f,s,side):
    x,R=b.screen(min(f,b.THROW))
    d=thumb(f,s)
    return touching(side,x+R@d,[s*.09,-1,-.41],R@[-s*.3501,.3901,.8516],R@[-s*.9367,-.1483,-.3172],'type','thumb')

def agent(p,f):
    arms,feet={},{}
    for s,side in SIDES:
        plant=ry(4)
        t=ease(f,854 if s<0 else 863,862 if s<0 else 873)
        w=(1-t) if f>=854 else 0
        lift=.205*w if s<0 else .128*sin(np.pi*w)
        foot=plant@[s*(.435-.30*w),.092+lift,.057-.264*w]
        feet[side]=(foot,plant@ry(12*s)@rx(81*lift),plant)
        # With the wide plant his thighs slope outwards under the cuffs.
        rest=spec(p['origin']+plant@[.34*s,-.12,.115],plant@[s*.45,-1,-.58],
                  plant@[.225*s,-1,.19],plant@[-s,0,.03],'rest')
        hand=text(p,f,s,side)
        if s>0:
            hand=blend(hand,(ease(f,1360,1376),rest,[.069,.038,.11]))
        else:
            recover=ease(f,1381,1398)
            hand=blend(hand,(recover,rest,[-.12,.08,.12]))
            # Approach the open seam from his right. The wrist follows the fingers in.
            C=p['C']
            tuck=b.tuck(f)
            at=mix([-.207,-.215,.224],[-.043,-.19,.188],tuck)
            inside=spec(p['S']+C@at,C@[-.69,-.75,.27],C@[.95,.22,-.337],C@[0,0,-1],'flat')
            hand=blend(hand,(ease(f,1394,1411)-ease(f,1455,1466),inside,[-.028,.015,.095]))
        snap=pulse(f,1502+5*s,4)+.38*pulse(f,1513+5*s,3)
        if snap>.0001:
            stiff=spec(p['origin']+p['C']@[.344*s,-.122,.211],[s*.43,-1,-.55],[s*.22,-.82,.51],[-s,0,0],'flat')
            hand=blend(hand,(snap,stiff))
        arms[side]=hand
    return repose(p,arms,feet)
def gus(p,f):
    arms,feet={},{}
    C=p['C'];S=p['S']
    if f<b.ARRIVE:
        for s,side in SIDES:
            arms[side]=spec(S+C@[-s*(.083 if s>0 else .069),-.228+.069*s,.299 if s>0 else .314],
                            C@[s*.54,-1,.16],C@[-s,.12,-.072 if s>0 else .313],C@[0,.18,-1],'loose')
            feet[side]=(p['origin']+p['seat']@[s*.129,.092-.962,.068]+A([0,0,.247]),p['seat']@ry(s*12),p['seat'])
    else:
        for s,side in SIDES:
            feet[side]=(p['origin']+p['seat']@[s*.125+.042,.092-b.RAIL[1],.347],p['seat']@ry(s*7),p['seat']@rx(-65))
            arms[side]=thigh(p,s,up=.084,fore=.307)
        w=ease(f,1109,1122)-ease(f,1139,1153)
        arms['L']=blend(arms['L'],(w,spec(S+C@[.078,-.212,.344],C@[.58,-1,.06],C@[-1,0,.14],-Y,'loose')))
        x,r=b.reply(p,f)
        reach=ease(f,1565,1581)
        grasp=ease(f,1581,1586)
        take=touching('R',x+r@[-.026-.063*(1-grasp),.038-.055*ease(f,1599,1612),-.015],
                      C@[-.56,-1,.39],r@[.7995,.5608,.2153],r@[.4809,-.3828,-.7888],'offer','thumb')
        arms['R']=blend(arms['R'],(reach,take,C@[-.012,.025,.088]))
    return repose(p,arms,feet)
def pose(k,row,f,columns):
    p=body(dict(zip(columns,row)),f)
    if b.seated(k,f):return ride(k,p,f)
    if k=='M':return agent(p,f)
    if k=='G':return gus(p,f)
    return p
