"""Hail Marv • a narrow strip of morning sun falls through the screen."""
import numpy as np
from model import A, Mesh, ry, rx, rz, mix
from motion import ease, pulse
from directions import when
from ensemble import men, hands, suit, perform
import business, play, look, scenery, street, blocking
import pink_coupe as coupe
from pink_coupe import cabin, fittings

palette=men

LIGHT="""
uniform int outside;
uniform float drive;
uniform vec2 shoes;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id>=40 && id<=59)return coupePaint(id,c,n,v);
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(mat==1){
            c*=artist==2?vec3(1.23,1.19,1.16):(artist==1?vec3(1.14,1.12,1.13):vec3(1.05,1.,.98));
            if(outside==0) {
                float x=(artist==1?1.:-1.)*loc.x;
                c*=mix(vec3(.91,.95,1.04),vec3(1.11,1.02,.94),smoothstep(-.15,.1,x));
            }
        }
        if(mat>0)c+=vec3(.22,.155,.091)*pow(max(0.,dot(n,normalize(vec3(.91,.66,-.9)))),3.);
        return mat;
    }
    if(id==60){c*=1.71;return -1;}
    vec3 key=normalize(vec3(-.65,.79,.36));
    float sun=max(0.,dot(key,n));
    float high=max(n.y,0.);
    vec3 shade=vec3(.64,.56,.59)+vec3(.44,.43,.38)*sun+.13*high;
    if(outside==1){
        float slit=smoothstep(-.16,.17,pos.x+.49*pos.z-.41*pos.y+1.65);
        shade=(.78+.18*n.y-.15*n.x+.16*n.z)*mix(vec3(.77,.79,.96),vec3(1.13,1.,.88),slit);
        if(id==30){
            shade*=1.-.86*zone(pos.xz,vec2(0.,drive),vec2(1.25,2.42));
            shade*=1.-.68*zone(pos.xz,shoes,vec2(.37,.28));
        }
    }else{
        if(id==33)shade*=.94+.13*sin(pos.y*2.9+pos.x*3.);
        if(id==34)shade=vec3(1.,1.09,1.19)+.24*sun;
        if(id==31)shade+=vec3(.27,.14,.05)*smoothstep(.2,1.4,pos.y)*max(0.,1.-abs(pos.z));
    }
    if(id==32)shade+=vec3(.32,.26,.13)+.5*pow(max(0.,dot(n,normalize(key+v))),12.);
    if(id==61)shade=vec3(1.14,1.08,1.)+.15*sun;
    c*=shade;
    if(outside==1)c=mix(c,vec3(.97,.81,.68),.54*smoothstep(4.,14.,length(pos-eye)));
    return -1;
}
"""

def fit(k,man):
    if k=="G":
        man.design["band"]["colour"]="201926"

def vestments(m,p):
    with m.at(p["S"],p["C"]):
        # Black stock over the T shirt and a flat, bone white tab.
        m.lathe([-.005,0,.05],[(.006,.091,.103),(.018,.099,.103),(.064,.093,.093),(.07,.089,.091)],
                "211c24","rib",24,.76,31)
        m.box([-.005,.044,.151],[.058,.039,.008],"fff7da","cloth",3,61,rot=rx(-10))
        for side in (-1,1):
            # Drape both ends along the shirt surface, leaving the print free.
            path=[]
            for y in np.linspace(-.382,.012,17):
                x=side*(.164-.058*ease(y,-.155,.013))
                path.extend([[x+u*side,y] for u in [-.034,-.029,-.025,.025,.029,.034]])
            xy=A(path)
            z=suit.cast_on(xy,p["coat"][0],p["chest_faces"])
            z=np.maximum(z,.1)
            rows=np.c_[xy,z+.014].reshape((-1,6,3))
            idx=np.arange(16)[:,None]*2+[0,1,3,2]
            uv=np.array([[u,y/4] for y in range(17) for u in (0,1)])
            for j in range(5):
                edge=j in (1,3)
                m.mesh(rows[:,j:j+2].reshape((-1,3)),idx,uv,"e9ac4d" if edge else "572452",
                       "cloth",.45,32 if edge else 31)
            for y in [-.122]:
                j=round((y+.382)/.394*16)
                center=rows[j,2:4].mean(axis=0)+[0,0,.009]
                with m.at(center,ry(side*21)):
                    scenery.cross(m,0,0,0,.072)

def details(k,m,p):
    if k=="G":vestments(m,p)
    if k=="M" and play.cut[p["frame"]]["id"] in ("curb","away"):
        fittings.belt(m,p,1,pos=A([0.,0.,blocking.distance(p["frame"])]))

def prayer(p,f):
    u=ease(f,110,127)-ease(f,"line.hours.end-15","line.hours.end+6")+ease(f,"line.leaving.start","line.prayer.start+5")
    if u<=0:
        # A small palm up on the question of wages, a single finger to ask for an advance.
        pay=when("word.days.paying")
        ask=when("word.ahead.ahead")
        money=ease(f,pay-21,pay-3)-ease(f,pay+9,pay+23)
        first=ease(f,ask-20,ask-2)-ease(f,ask+8,ask+23)
        if max(money,first)<=0:return p
        C=p["C"]
        show=hands.spec(p["S"]+C@[.126,-.036,.308],[.82,-1,-.38],
                        C@[-.56,.16,.75],C@[-.1,.97,.09],"rest")
        one=hands.spec(p["S"]+C@[.119,-.052,.261],[.56,-1,-.25],
                       C@[-.19,.94,.17],C@[-.84,-.04,-.43],"point")
        return hands.repose(p,{"L":hands.blend(hands.thigh(p,1),(money,show,[.02,.013,.062]),
                                                (first,one,[.016,0,.072]))})
    arms={}
    for s,side in hands.SIDES:
        # The left fingers rest just a fraction higher than the right.
        hand=hands.spec(p["S"]+p["C"]@[s*.032,-.108+s*.0005,.302],[s*.9,-1,-.1],
                        p["C"]@[.069*s,1,.23],p["C"]@[-s,0,0],"slab")
        hand["thumb"]=A([-13.,-9.,-5.])
        arms[side]=hands.blend(hands.thigh(p,s),(u,hand,[s*.09,0,.075]))
    return hands.repose(p,arms)

def action_at_car(f):
    u=blocking.emerge(f)
    duck=np.sin(np.pi*u)
    # The seat is lower than the sill. Lead with the head and shoulder,
    # then come up over planted shoes on the street side.
    p=hands.body(dict(zip(perform.COLUMNS,perform.row(
        x=.716+.645*u,y=.48+.48*u,z=-.105-.14*u,seat=1-u,
        hips=86,by=74+13*u,bx=14+44*duck-10*u,
        pitch=19+18*duck-20*u,yaw=76+17*u,blink=.78*pulse(u,.34,.09),
        lx=1.28+.24*u,rx=1.075+.34*u,ly=.67+.17*u,ry=.67+.17*u,
        lz=-.42-.149*u,rz=.18-.097*u))),f)
    feet={side:([1.342-.041*s,perform.ANKLE,-.237-.144*s],ry(84+7*s),None) for s,side in hands.SIDES}
    return hands.repose(p,ankles=feet)

def pose(k,f):
    key=play.cut[f]["id"]
    if k=="M" and key in ("curb","away"):
        return fittings.ride(f,driver=True,pos=A([0,0,blocking.distance(f)]),
                             channels=dict(yaw=15*ease(f,23,39) if key=="curb" else 8*(1-ease(f,"moment.launch","moment.launch+17")),
                                           blink=.86*pulse(f,25 if key=="curb" else when("moment.launch")+9,1.99)))
    if k=="M" and key in ("alight","return"):
        return action_at_car(f)
    p=business.pose(k,f)
    return prayer(p,f) if k=="M" and key!="portal" else p

def stage(width,samples):
    global scope,sets
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,
                    episode=coupe.shader().split("int episode(")[0]+LIGHT,once=samples==4)
    coupe.upload(scope)
    men.upload(scope)
    street.paving(scope)
    sets={key:scope.upload(mesh.pack()) for key,mesh in
          [("pew",scenery.pew()),("G",scenery.booth(1)),("M",scenery.booth(-1)),("street",street.street())]}
    return scope

def prepare(f,batch_type=Mesh):
    shot=play.cut[f]
    layers=[]
    if shot["set"]=="street":
        m=batch_type()
        street.door(m,blocking.portal(f) if shot["id"]=="portal" else 0)
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
        if shot["id"]!="portal":
            d=blocking.distance(f)
            layers+=coupe.layers(coupe.Controls(travel=d,door_left=blocking.door(f)),cast="",pos=A([0.,0.,d]),glass=False)
    for k in shot["visible"]:
        p,m=play.person(k,f,batch_type)
        u=dict(cabin=2,artist="MGS".index(k),anchor=p["S"],speech=float(p["talk"]))
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,uniforms=u))
    return layers

def draw(f,layers,*,readback=None,lens=None):
    place=play.cut[f]["set"]
    streetshot=place=="street"
    base=dict(draws=sets[place],uniforms=dict(cabin=0))
    return scope.render([base,*layers],play.lenses[f] if lens is None else lens,
                        dict(time=f/30,drive=blocking.distance(f),outside=int(streetshot),shoes=(1.35,-.24),coupeTransmission=0.),
                        clear=(.55,.7,.84),readback=readback)
