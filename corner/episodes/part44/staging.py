"""All positions are in metres. The street runs along +Z."""
import numpy as np
from model import A, Mesh, ry, rx, rz, mix
import blocking, street, marv_pistol
from directions import when
from pink_coupe import fittings, cabin
from motion import ease
from ensemble import men, hands, perform
import pink_coupe as coupe
import play, look, business

palette = men


def phone(m, f):
    m.box([0,0,0],[.078,.164,.012],"101725","metal",5,63)
    m.box([0,0,.0056],[.075,.16,.004],"246068","grain",6,63)
    m.box([0,0,-.006],[.07,.152,.002],"397683","metal",5,63)
    m.box([0,.057,-.007],[.043,.004,.002],"c5eaab","grain",6,63)
    m.box([.039,.033,0],[.002,.024,.007],"f4c181","metal",4,63)
    for y in [.046,.065]:
        m.ball([-.023,y,.008],[.009,.009,.003],"14101b","metal",10,spec=63)
        m.ball([-.021,y+.002,.011],[.003,.003,.001],"acc8d6","metal",7,spec=63)


def rescue(k,t):
    """Plant the feet. Stagger the shoulders, pass cheek to cheek, then squeeze."""
    a = k=="A"
    side = 1 if a else -1
    rot = ry(0 if a else 180)
    u = ease(t,7 if a else 4,24 if a else 21)
    drop = ease(t,21,33)
    arms = ease(t,5 if a else 2,24 if a else 20)
    row = perform.row(x=-.072*side,y=.96-.023*drop,z=-.27*side,seat=0,
                      hips=0 if a else 180,by=0 if a else 180,
                      bx=19*u,bz=side*3.6*u,yaw=(0 if a else 180)+14-37*u,
                      roll=side*(4+6*u),pitch=10-18*u+20*drop,
                      smile=.08+.61*u,brow=.65-.32*drop,blink=ease(t,12,18),gazeY=-4)
    p = hands.body(dict(zip(perform.COLUMNS,row)),t)
    def arm(pos,pole,fwd,palm,shape):
        return hands.spec(rot@pos,rot@pole,rot@fwd,rot@palm,shape)
    lower=arm([.329,1.197,.193],[1,-.81,.1],[-1,.08,.3],[-.3,0,-1],"rest")
    left=hands.blend(hands.hang(p,1),(arms,lower,rot@[.09,.08,0]))
    high=arm([-.072,1.38,.268],[-1,.23,.17],[1,-.38,.14],[-.15,-.1,-1],"rest")
    right=hands.blend(hands.hang(p,-1),(arms,high,rot@[-.25,.18,0]))
    if a:
        center=mix([-.203,1.535,-.038],[-.027,1.35,.29],arms)+A([-.225,.06,0])*np.sin(arms*np.pi)
        turn=ry(-27+21*arms)@rx(15*(1-arms))@rz(-3-113*arms)
        g=business.GRIPS["handset"]
        flip=A([-1,1,1])
        right=hands.spec(center+turn@(flip*g["wrist"]),[-1,-.79+arms,.14],
                         turn@(flip*g["fwd"]),turn@g["palm"],"slab")
        p["call"]=(center,turn)
    return hands.repose(p,{"L":left,"R":right})


def actor(k,p,m):
    return dict(mesh=m.pack(),bind=play.cast[k].bind,
                uniforms=dict(cabin=2,artist="MGAB".index(k),anchor=p["S"],speech=float(p["talk"])))


LIGHT="""
uniform float drive;\nuniform vec2 feet;\nint episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id>=40 && id<=59)return coupePaint(id,c,n,v);
    if(id>=10 && id<30){
        int r=seated(id,c,n,v,loc);
        if(artist==1 && id==11)c*=vec3(1.09,1.14,1.19);
        if(artist>=2 && id==11)c*=artist==2?vec3(1.16,1.19,1.22):vec3(.88,.83,.78);
        return r;
    }
    if(id==30 || id==31){
        float sun=smoothstep(-.16,.14,pos.x+.34*pos.z-.34*pos.y+1.76);
        float warm=.77+.19*n.y-.11*n.x+.18*n.z;
        c*=warm*mix(vec3(.76,.77,.91),vec3(1.13,.995,.88),sun);
        if(id==30){
            c*=1.-.81*zone(pos.xz,vec2(0.,drive),vec2(1.28,2.72));
            c*=1.-.54*zone(pos.xz,feet,vec2(.31,.36));
            c*=1.-.29*zone(pos.xz,feet+vec2(.31,-.37),vec2(.53,.62));
        }
        c=mix(c,vec3(.94,.78,.68),.48*smoothstep(2.,13.,length(pos-eye)));
        return -1;
    }
    if(id==63){c*=.87+.18*n.y-.13*n.x+.1*n.z;return -1;}
    return 0;
}
"""


def lighting(width,samples):
    shader=coupe.shader().split("int episode(")[0]+LIGHT
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=shader,once=samples==4)
    coupe.upload(scope)
    men.upload(scope)
    return scope


PROPS={"mobile":phone}


def at_door(k,p,f):
    t=f-when("moment.report")
    if k=="B":
        gun,rot=blocking.pistol(f)
        arms={}
        for side,grip,pole in [("L","pistol",[.65,-1,-.27]),("R","brace",[.16,-1,1])]:
            g=business.GRIPS[grip]
            mirror=A([1,1,1 if side=="L" else -1])
            arms[side]=hands.spec(gun+rot@(mirror*g["wrist"]),pole,rot@(mirror*g["fwd"]),
                                  rot@(mirror*g["palm"]),g["shape"])
        return hands.repose(p,arms)
    u=ease(t,-54,-35)-ease(t,-19,3)
    arm=hands.spec([-.46,1.326,.729],[.87,-1,-.3],[-1,.15,0],[0,-1,0],"loose")
    p.update(seat=p["R"]["root"],origin=p["P"]["root"])
    return hands.repose(p,{"L":hands.blend(hands.hang(p,1),(u,arm,[.105,.011,.16]))})


def watch(m,p):
    # Leather over the cuff. Orient the dial toward his eyes, with noon
    # at the far edge. The minute hand is only six marks short.
    w=p["P"]["wrist.L"]
    axis=p["P"]["lowerarm01.L"]-w
    axis/=np.linalg.norm(axis)
    out=-hands.hand_axes(p,"L")[1]
    out-=axis*(out@axis)
    out/=np.linalg.norm(out)
    turn=np.column_stack([axis,out,np.cross(axis,out)])
    with m.at(w+.011*axis,turn):
        m.tube([[-.019,0,0],[.019,0,0]],.052,"322127","grain",14,spec=63)
        for y,r,c in [(.048,.042,"b6793b"),(.055,.038,"ffd28a"),(.059,.034,"fae8be")]:
            m.tube([[0,y,0],[0,y+.005,0]],r,c,"metal",24,spec=63)
        for i in range(12):
            with m.at([0,.065,0],ry(-30*i)):
                m.box([0,0,-.027],[.003,.0016,.008 if i%3==0 else .004],"291823","metal",6,63)
        for x,z,r in [(-.014,-.019,.002),(-.0018,-.016,.0025)]:
            m.tube([[0,.067,0],[x,.067,z]],r,"251a26","metal",6,spec=63)
        with m.at([0,.068,0],ry(110-6*ease(p["frame"],when("moment.report")-31,when("moment.report")-28))):
            m.box([0,0,-.012],[.0013,.001,.026],"bb321e","metal",5,63)
        m.ball([0,.069,0],.003,"bd4330","metal",6,spec=63)


def shower(m,t):
    if not 0<=t<23:return
    hit=blocking.impact()
    rng=np.random.default_rng(4431)
    for j in range(49):
        u=t/30
        velocity=A([rng.uniform(-1.4,-.25),rng.uniform(1.01,3.3),rng.uniform(-1.4,1.4)])
        point=hit+u*velocity-[0,4.91*u*u,0]
        size=rng.uniform(.007,.047)*(1-ease(t,6,22))
        if point[1]>hit[1]-.13 and size>.001:
            m.ball(point,[size,1.37*size,.84*size],rng.choice(["d7a470","b97942","edbf87","8b5638"]),"plaster",5,spec=63)


KEY=A([.212,.809,.288])


def ignition(f):
    t=f-when("moment.key")
    return rz(-56*(ease(t,-5,0)-ease(t,10,15)))


def keys(m,f):
    m.tube([KEY+[0,0,-.02],KEY+[0,0,.102]],.037,"28202a","metal",14,spec=63)
    m.tube([KEY+[0,0,-.028],KEY+[0,0,-.02]],.03,"c7b48c","metal",14,spec=63)
    with m.at(KEY,ignition(f)):
        m.box([0,0,-.052],[.016,.006,.049],"f8dda3","metal",5,63)
        m.box([0,0,-.08],[.074,.026,.04],"392839","metal",5,63)
        m.box([0,0,-.103],[.05,.014,.009],"f1b94f","metal",5,63)
        m.tube([[.02,0,-.105],[.018,-.045,-.121],[.011,-.075,-.129]],.0037,"dcc199","metal",5,spec=63)
        m.ball([.011,-.084,-.129],[.016,.028,.01],"b6372a","grain",9,spec=63)


def pose(k,f):
    shot=play.cut[f]["id"]
    if shot=="rescue":
        return rescue(k,f-when("shot.rescue.start"))
    p=business.pose(k,f)
    if k in "AB":
        return at_door(k,p,f)
    if shot=="away" or (shot=="ignition" and k=="M"):
        return fittings.in_car(p,driver=k=="G",pos=A([0.,0.,blocking.distance(f)]))
    if k=="G":
        feet={side:([x,cabin.FLOOR+perform.ANKLE,z],ry(s*4),rx(-90))
              for s,side,x,z in [(1,"L",.471,.534),(-1,"R",.232,.586)]}
        right=hands.spec([.196,.875,.226],[-.35,-1,-.28],[0,.26,1],[1,0,0],"wheel")
        if shot=="ignition":
            rot=ignition(f)
            right=hands.touching("R",KEY+rot@[0,.009,-.078],[-.4,-1,-.24],
                                rot@[.25,-.35,1],rot@[.2,-1,-.3],"pinch","pinch")
        return hands.repose(p,{"R":right},ankles=feet)
    return p


def stage(width,samples):
    global scope, fixed
    scope=lighting(width,samples)
    marv_pistol.upload(scope)
    street.paving(scope)
    fixed={name:scope.upload(m.pack()) for name,m in
           [("street",street.street()),("yard",street.yard()),("car",coupe.make(glass=False))]}
    return scope


def prepare(f,batch_type=Mesh):
    shot=play.cut[f]
    extra=batch_type()
    layers=[]
    travel=blocking.distance(f)
    if shot["id"]=="away":
        layers+=coupe.layers(coupe.Controls(travel=travel),cast="",pos=A([0,0,travel]),glass=False)
    for k in shot["visible"]:
        p,m=play.person(k,f,batch_type)
        layer=actor(k,p,m)
        if k=="M":
            layer["uniforms"]["feet"]=tuple(p["P"]["root"][[0,2]]) if not p["sit"] else (12.,12.)
        layers.append(layer)
        if k=="G" and shot["id"]!="away":
            business.draw(extra,f,["mobile"])
        if "call" in p:
            with extra.at(*p["call"]):
                phone(extra,f)
        if k=="A":watch(extra,p)
        if k=="B" and shot["id"]!="rescue":
            t=f-when("moment.report")
            with extra.at(*blocking.pistol(f)):
                marv_pistol.draw(extra,asset=marv_pistol.PROP)
                with extra.at(marv_pistol.MUZZLE):
                    marv_pistol.draw(extra,t,marv_pistol.FLASH)
            shower(extra,t-1)
    if shot["id"]=="ignition":
        keys(extra,f)
    if extra.batches:layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return layers


def draw(f,layers,*,readback=None,lens=None):
    shot=play.cut[f]
    draws=fixed[shot["set"]]
    if shot["set"]=="street" and shot["id"]!="away":
        draws=draws+fixed["car"]
    feet=next((d["uniforms"]["feet"] for d in layers if "feet" in d.get("uniforms",{})),(12.,12.))
    common=dict(time=f/30,drive=blocking.distance(f),feet=feet,coupeTransmission=0.)
    return scope.render([dict(draws=draws,uniforms=dict(cabin=0)),*layers],lens if lens is not None else play.lenses[f],
                        common,clear=(.54,.71,.83),readback=readback)
