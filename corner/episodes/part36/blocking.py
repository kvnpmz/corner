"""One load leads all twelve wrists. Units in metres, positive z downstairs."""
import numpy as np
from math import atan2, degrees, sin, pi
from model import A, ease, mix, rx, ry, rz
from directions import when
from characters.detail import CREW

def inputs():
    return ['library/vehicles/pink_coupe/v1/actors.glsl','engine/fonts/Inter-Bold.ttf']

TREAD, RISE = .40, .135
PITCH = degrees(atan2(RISE,TREAD))
SPAN = 2*np.hypot(TREAD,RISE)
WIDTH = .84
TURN = 27

def turn(f):
    return ease((f-when("shot.pivot.start")+2)/43) if f>120 else 0.

def flight(f):
    # Their outside feet descend first. The opposite shoes catch up one at a time.
    phase = np.clip((f+3)/34,0,3)
    step = int(phase)
    t = phase-step
    drop = ease((t-.18)/.44)
    travel = .26*ease(t/.42)+.45*ease((t-.15)/.6)+.29*ease((t-.45)/.55)
    return step,t,drop,travel

def load(f):
    if f <= 120:
        step,t,drop,travel = flight(f)
        return A([0.,1.151+(8-step-drop)*RISE-.013*sin(2*pi*t),-3.+(step+travel)*TREAD]),rx(PITCH)
    u = turn(f)
    return A([.12*u,1.145-.027*sin(pi*u)+.005*sin(f*.17),1.48+.23*u]),ry(TURN*u)

def agent(k,f):
    i = CREW.index(k)
    s, row = 2*(i%2)-1,1-i//2
    o,R = load(f)
    if f<=120:
        a,t,down,move = flight(f)
        y = (8-a-2*row-down)*RISE
        root = A([s*.743,y+.928-.008*sin(2*pi*t),o[2]+row*.8-.04])
        facing = -s*56
        head = -s*(12+5*i)+4*sin(f*.059+i)
        hip = -s*15
    else:
        u=turn(f)
        root = o+R@[s*.74,0,row*SPAN-.045]
        root[1]=.938-.016*sin(pi*u)
        facing = TURN*u-s*66
        head = TURN*u-s*(12+5*i)+8*sin(.07*f+i)
        hip = TURN*u-s*32
    return root,hip,facing,head

def base(actor,frame,events,speech):
    if actor in CREW:
        # Root, chest and head are baked into the performance. Feet use the actual treads.
        root,hip,facing,head = agent(actor,frame)
        return dict(x=root[0],y=root[1],z=root[2],hips=hip,by=facing,
                    bx=6,pitch=10+2*sin(.13*frame),yaw=head)

def shoes(k,f):
    i = CREW.index(k)
    s, row = 2*(i%2)-1,1-i//2
    result = {}
    for h,side in [(1,"L"),(-1,"R")]:
        if f<=120:
            step,t,down,move = flight(f)
            u = np.clip((t-(0 if s==h else .5))*2.,0,1)
            a = step+ease(u)
            height = (8-step-2*row-ease((u-.42)/.58))*RISE
            ankle = [s*.758+h*.124,.092+height+.053*sin(pi*u),-3.+(step+2*row+ease(u))*TREAD-.038]
            angle = -s*9+h*4
        else:
            phase = np.clip((f-when("shot.pivot.start")+2)/43,0,1)
            # The outside file travels farther around the curve.
            a = 0
            for j in range(4):
                if (h==s)==(j%2==0):
                    t = np.clip(phase*4-j,0,1)
                    a += ((j+1)/4-a)*ease(t)
            angle = TURN*ease(a)
            ankle = A([.12*ease(a),.092,1.48+.23*ease(a)])+ry(angle)@[s*.75+h*.13,0,row*SPAN+h*s*.085]
            ankle[1]+=.062*sin(pi*((4*phase)%1)) if (h==s)==(int(4*phase)%2==0) else 0
            angle+=-s*28+h*6
        result[side]=A(ankle),ry(angle),None
    return result

def carton(f):
    check = when('line.everything.end')
    tip = ease((f-check+8)/18)-ease((f-check-32)/19)
    # The tag rides on the lid. He tips the far edge up toward himself.
    carry = A([.155,1.083+.004*sin(f*.055),.102])
    t = f-when('moment.take')
    offer = ease((t+24)/24)
    weight = ease(t/6)-.16*ease((t-6)/6)
    pos = mix(carry,[0.,1.219,.105],offer)
    pos[1] += .066*tip+.053*sin(pi*offer)-.103*weight
    pos[0] -= .021*weight
    return pos,rz(-14*tip-2*weight)

def piano(f):
    t = (f-when('word.proof.piano'))/30.
    # A fall on the hoist and a gentle arc on the two slings.
    return A([-5.43+.17*sin(2.9*t),1.64-3.13*t,-.974+.124*sin(t*3.2)]),ry(18+14*sin(t*2.32))@rz(-7+5*sin(t*3.))@rx(9)
