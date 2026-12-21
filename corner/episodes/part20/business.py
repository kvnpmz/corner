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
    return A([s*(.017+.004*sin(.6*f)*t),-.011+.011*t,-.01-.009*(1-t)])
def text(p,f,s,side):
    x,R=b.screen(min(f,b.THROW))
    d=thumb(f,s)
    return touching(side,x+R@d,[s*.09,-1,-.41],R@[-s*.53,.4,.73],R@[-s,0,-.05],'cup','thumb')

def agent(p,f):
    arms,feet={},{}
    for s,side in SIDES:
        plant=ry(4)
        t=ease(f,854 if s<0 else 863,862 if s<0 else 873)
        w=(1-t) if f>=854 else 0
        lift=.205*w if s<0 else .128*sin(np.pi*w)
        foot=plant@[s*(.435-.30*w),.092+lift,.057-.264*w]
        feet[side]=(foot,plant@ry(12*s)@rx(81*lift),plant)
        rest=hang(p,s)
        hand=text(p,f,s,side)
        if s>0:
            hand=blend(hand,(ease(f,1360,1376),rest))
        else:
            recover=ease(f,1381,1398)
            hand=blend(hand,(recover,rest,[-.12,.08,.12]))
            inside=spec(p['S']+p['C']@[-.043,-.19,.146],[-.69,-.75,.27],[.95,.22,-.2],[0,0,-1],'flat')
            hand=blend(hand,(ease(f,1394,1419)-ease(f,1450,1466),inside,[.01,.025,.13]))
        snap=pulse(f,1502+5*s,4)+.38*pulse(f,1513+5*s,3)
        if snap>.0001:
            stiff=spec(p['origin']+p['C']@[.279*s,-.122,.186],[s*.43,-1,-.55],[s*.096,-.82,.51],[-s,0,0],'flat')
            hand=blend(hand,(snap,stiff))
        arms[side]=hand
    return repose(p,arms,feet)
def gus(p,f):
    arms,feet={},{}
    C=p['C'];S=p['S']
    if f<b.ARRIVE:
        for s,side in SIDES:
            arms[side]=spec(S+C@[-s*.105,-.223+.053*s,.194+.023*s],C@[s*.44,-1,.04],C@[-s,.12,-.29],C@[0,.18,-1],'rest')
            feet[side]=(p['origin']+p['seat']@[s*.17,.092-.962,.202],p['seat']@ry(s*12),p['seat'])
    else:
        for s,side in SIDES:
            feet[side]=(p['origin']+p['seat']@[s*.15,.092-b.RAIL[1],.376],p['seat']@ry(s*7),p['seat']@rx(-65))
            arms[side]=thigh(p,s,up=.084,fore=.307)
        w=ease(f,1109,1122)-ease(f,1139,1153)
        arms['L']=blend(arms['L'],(w,spec(S+C@[.078,-.212,.344],C@[.58,-1,.06],C@[-1,0,.14],-Y,'loose')))
        x,r=b.reply(p,f)
        take=touching('R',x+r@[-.016,.031-.051*ease(f,1595,1612),-.009],C@[-.56,-1,.39],r@[.79,.16,.38],r@[.37,0,-1],'pinch','pinch')
        arms['R']=blend(arms['R'],(ease(f,1565,1586),take,C@[0,.025,.074]))
    return repose(p,arms,feet)
def pose(k,row,f,columns):
    p=body(dict(zip(columns,row)),f)
    if b.seated(k,f):return ride(k,p,f)
    if k=='M':return agent(p,f)
    if k=='G':return gus(p,f)
    return p
