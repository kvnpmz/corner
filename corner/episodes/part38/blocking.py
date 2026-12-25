"""Race choreography. Coordinates relative to the centre of the moving coupe."""
from math import sin, cos, pi
import numpy as np
from directions import COLUMNS, when
from model import A, X, Y, Z, ry, rz, rx, norm
from motion import ease, keys, pulse, mix
from ensemble import hands
from pink_coupe import fittings, Controls
from characters.team import TEAM

BANG = 14
ON = 95
SPEED = .097
DOOR = 83


def inputs():
    import marv_pistol
    return marv_pistol.inputs() + ["library/vehicles/pink_coupe/v1/" + name for name in
                                  ["actors.glsl","coupe.glsl","rig.json","maps.npz","exterior.npz","cabin.npz"]]


def road(f):
    # Accelerate for 20 frames. Brake just as the paper touches the nose.
    stop = when("moment.stop")
    t = min(f,stop)
    start = max(0, t-ON)
    return SPEED * (min(start,20)**2/40 + max(start-20,0) - max(0,t-stop+30)**2/60)


def controls(f):
    door = 64*(1-ease(f,69,DOOR)) + 1.4*pulse(f,DOOR+1,1.2)
    return Controls(door_left=door, travel=road(f))


def stride(k,f):
    i = TEAM.index(k)
    t = max(0, f-BANG-4-i)
    amount = ease(t,0,10)
    # Stagger the start. Each stride covers two footfalls.
    cycle = (t/(21+i*.41)+.37*i)%1
    return i, t, amount, cycle


def run(k,f):
    i,t,w,phase = stride(k,f)
    theta = 2*pi*phase
    launch = min(12,t)**2/24 + max(0,t-12)
    # Leave a full stride between Dave and the back bumper, even at the finish.
    z = min(-3.48, -11.85+SPEED*launch-road(f)) - [0,.35,.61,1.4,1.61][i]
    x = [0,-.76,.79,-.4,.39][i] + .034*w*sin(theta)
    fatigue = ease(f,180,800)
    if i:
        z -= fatigue*(.65+.28*i)
    return dict(x=x,y=.896+w*(.018-.036*sin(2*theta)),z=z,hips=6*w*cos(theta),
                by=-12*w*cos(theta), bx=18-9*w+5*fatigue, pitch=6-5*w+3*sin(2*theta),
                yaw=2.4*sin(theta), roll=3*cos(theta), brow=-.63, smile=-.82,
                gazeY=3, lx=x+.22,rx=x-.22, ly=1.25,ry=1.25,lz=z+.2,rz=z+.2)


def jog(p,k,f):
    i,t,w,phase = stride(k,f)
    origin = p["origin"]
    arms,feet = {},{}
    for s,side in hands.SIDES:
        phase1 = (phase + (.5 if s<0 else 0))%1
        drive = -cos(2*pi*(phase1-.195))
        arm = (1-w)*s*.66+w*drive
        wrist = p["S"]+[s*(.192-.069*arm),-.141+.189*arm,.286+.136*arm]
        arms[side] = hands.spec(wrist,[s*.43,-1,-1],[0,.59+.49*arm,1],[-s,-.18,.1],"fist")
        # Plant at road speed, lift the heel behind, then swing the knee forward.
        toe = .36
        half = SPEED*(21+i*.41)*toe/2
        if phase1 < toe:
            lift, dz, tip = 0, half*(1-2*phase1/toe), 0
        else:
            u = (phase1-toe)/(1-toe)
            lift = .27*sin(pi*u)**1.4*(1.26-.73*u)
            dz = -half*cos(pi*u)-.105*sin(2*pi*u)
            tip = 48*sin(pi*u)**1.6*(1.4-u)
        foot = A([origin[0] + s*.112-w*.034*sin(2*pi*phase),.092+lift*w,
                  origin[2]+mix(s*.165,dz,w)])
        feet[side]=foot, ry(s*6)@rx(tip*w), None
    hands.repose(p,arms,feet,jaw=.25+.18*w+.33*ease(f,220,800)+.12*sin(t*.28))
    return p


def base(k,f,events,speech):
    if k in TEAM:
        return run(k,f)
    if k=="M" and f<71:
        duck = ease(f,56,76)
        return dict(x=1.31-.17*duck,y=.96-.14*duck,z=-.31,by=-18*duck,bx=4+25*duck,
                    yaw=-12-28*duck,pitch=5+30*ease(f,23,55),roll=2,
                    lx=1.55,rx=1.11,ly=1.17,ry=1.17,lz=-.18,rz=-.18)
    x = .37 if k=="M" else -.37
    motion = ease(f,ON,ON+20)*(1-ease(f,when("moment.stop")-24,when("moment.stop")))
    bob = (.002*sin(f*.234)+.0012*cos(f*.636))*motion
    settling = (1-ease(f,71,83)) if k=="M" else 0.
    return dict(x=x,y=.378+bob,z=-.239,seat=1,bx=-11+24*settling if k=="M" else -12,
                pitch=15*settling,bz=-9*settling,
                lx=x+.2,rx=x-.2,ly=.74,ry=.74,lz=.13,rz=.13)


def starter(p,f):
    # Part 27's right pistol hand, index straight along the frame. The sky
    # stays clear. Only once the blank is spent does he lower it to his hip.
    kick = pulse(f, BANG+2, 1.7) if f>BANG else 0.
    turn = 180*ease(f,23,47)
    r = ry(-47-47*ease(f,23,47)) @ rz(90 + turn + 8*kick)
    wrist = p["origin"] + keys(f,[(0,-.239,.91,.106),(11,-.223,.948,.128),
               (22,-.22,.948,.128),(35,-.255,.574,.427),(48,-.246,.338,.113),
               (61,-.243,.103,.094),(70,-.246,.139,.066)]) + [0,-kick*.034,0]
    arm = hands.spec(wrist,[-1,-.22,-.62],r[:,0],-r[:,2],"trigger")
    hands.repose(p,{"R":arm,"L":hands.hang(p,1)})
    grip = p["P"]["wrist.R"] if f<61 else p["origin"]+[-.243,.103,.094]
    p["gun"] = grip+r@[.158,-.060,-.029],r
    return p


def solve(k,row,f):
    p = hands.body(dict(zip(COLUMNS,row)), f)
    if k in TEAM:
        return jog(p,k,f)
    if k=="M" and f<71:
        return starter(p,f)
    fittings.in_car(p,driver=k=="M")
    if k=="M":
        final = when("line.pace.end")
        offer = ease(f,final+4,final+18)
        press = ease(f,ON-12,ON)*(1-ease(f,ON+2,ON+18))
        off = when("moment.stop")
        press += ease(f,off-12,off)*(1-ease(f,off+2,off+18))
        if offer or press:
            radial = rx(23) @ [-cos(.22),sin(.22),0]
            wheel = hands.spec(p["P"]["wrist.R"],[-.39,-1,-.39],[0,.29,1],-radial,"wheel")
            button = hands.touching("R",[.088,.744,.406],[-.82,-1,-.21],[-.23,-.16,1],
                                    [.4,-1,0],"point","index")
            shake = hands.spec([-.164,.913+.006*sin(.19*f),.033],[-.29,-1,-.64],
                               [-1,.04,-.06],[-.04,.16,1],"lap")
            shake["thumb"] = A([-39,8,7])
            shake["spread"] = A([-15.,-6.,3.,14.])
            arm = hands.blend(wheel,(press,button,[-.056,-.07,-.037]),(offer,shake,[-.018,.034,-.098]))
            hands.repose(p,{"R":arm})
    return p
