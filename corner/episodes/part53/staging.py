"""The pink light is coming from the wall, just behind both men."""
import numpy as np
from model import Mesh,A,ry,rx,rz,mix
from ensemble import men as palette, studio, hands
from directions import when
from motion import ease, pulse
import business, play, marv_pistol, operations as ops, blocking as b
import pink_coupe as coupe
import outside,duet
from pink_coupe import fittings

PROPS={"pistol":marv_pistol.prop("moment.bang",flash=.69)}

def report(p,f):
    a,r=ops.paper(f)
    if f < 751 and play.cut[f]["id"] != "log":
        # Support the edge from below, thumb on the page. Keep the elbow out
        # so the hand continues the forearm as Gus looks up from the report.
        left=hands.touching("L",a+r@[-.1042,.034,-.00388],[1,-.49,.98],
                            r@[-.26,.50,-.83],r@[.94,.33,-.1],"hold","pinch")
    else:
        left=hands.touching("L",a+r@[-.106,.06,.001],[.3,-1,-.75],r@[1,.19,0],r@[0,0,-1],"pinch","pinch")
    u=ease(f,419,447)-ease(f,509,540)
    index=hands.touching("R",a+r@[.068,ops.list_y(f),.008],[-.55,-1,-.4],r@[-.7,.43,-.61],r@[0,-1,0],"point","index")
    return hands.repose(p,{"L":left,"R":hands.blend(hands.hang(p,-1),(u,index,[-.021,.015,.057]))})

def feet(p):
    return hands.repose(p,ankles={side:([.571+.096*s,.826,.622+.024*s],ry(13+s*5)@rx(-64),rx(-90)) for s,side in hands.SIDES})

def pose(k,f):
    key=play.cut[f]["id"]
    if key=="ride":
        return fittings.ride(f,driver=k=="M",pos=A([0.,0.,b.distance(f)]),channels=dict(
            yaw=(12 if k=="C" else -12)*(1-ease(f,1496,1514)),roll=10 if k=="C" else 0,smile=.4,blink=.85*pulse(f,1495 if k=="C" else 1519,2.4)))
    if key=="passenger" and k=="C":return duet.passenger(f)
    p=business.pose(k,f)
    if key=="passenger":return duet.hold(p,f)
    if key=="escort" and k=="M":return duet.offer(p,f)
    if key in ("escort","wave") and k=="C":return duet.greeting(p,f)
    if key=="type":return duet.private(p,f)
    if key=="check":
        # Pick up the near corner. Keep both hands above the table as he sits down.
        tuck=ease(f,1618,1644)
        left=hands.spec([.547,1.194-.252*tuck,.399],[.84,-1,-.34],[.02,.14,1],[-1,.08,.08],"pinch")
        reach=hands.spec([.095,1.062-.192*tuck,.336],[-1,-1,-.6],[-.34,-.23,1],[0,-1,0],"loose")
        return hands.repose(p,{"L":left,"R":reach})
    if play.cut[f]["set"]=="room":
        if k=="G" and f<1550:return report(p,f)
        if k=="M" and not 623<=f<733:return feet(p)
        if k=="M" and f<655:
            tap=hands.touching("R",[.006,.817-.018*pulse(f,638,2.65),.483],[-.4,-1,-.5],[-.33,-.34,.94],[0,-1,0],"point","index")
            return hands.repose(p,{"R":tap})
    return p

def move(m,f):
    if play.cut[f]["set"]=="room":ops.screens(m,f)
    if play.cut[f]["set"]=="gate":outside.gate_move(m,f)
    if play.cut[f]["set"]=="hall":
        for j in range(1,8):outside.latch(m,j,f)

def car(f):
    if play.cut[f]["set"]=="street":
        d=b.distance(f)
        return dict(pos=[0,0,d],controls=coupe.Controls(door_right=b.door(f),travel=d),glass=False)

def details(k,m,p):
    f=p["frame"]
    if play.cut[f]["id"]=="ride":
        if k=="M":fittings.belt(m,p,1,pos=A([0.,0.,b.distance(f)]))
        else:duet.strap(m,p,b.distance(f))
    if k=="C" and play.cut[f]["set"]=="gate":duet.computer(m,p)
    if play.cut[f]["id"]=="check":
        with m.at(hands.grip(p,"L"),ry(52)@rz(-6)):
            m.box([-.076,-.019,0],[.231,.353,.003],"eed9b4","grain")
            for j in range(11):m.box([-.082,.056-j*.017,.002],[.129,.005,.001],"be978b","grain")
    if play.cut[f]["id"]=="type":
        with m.at([.556,.914,.49],ry(44)@rz(-2)):
            m.box([0,0,0],[.231,.353,.003],"eed9b4","grain")
            for j in range(11):m.box([.006,.073-j*.017,.002],[.133,.006,.001],"be928b","grain")

pink=dict(studio.LIGHTS["inside"],cool=(.57,.4,.6),warm=(.71,.31,.44),sun=(.1,.72,-.55))
stage,prepare,draw=studio.scene(dict(room=ops.room,gate=outside.gate,hall=outside.hall,street=outside.street),light=dict(room=pink,street="evening",hall="night",gate=pink),car=car,moving=move,maps=ops.maps,paint="pink.glsl")
