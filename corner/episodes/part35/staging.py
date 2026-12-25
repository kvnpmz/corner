"""The corner booth at a café on a sloping street, late morning."""
from pathlib import Path
import numpy as np
import look
import play
import business
from ensemble import men, hands
from directions import when
from model import Mesh, rx, ry, rz

palette = men
PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")

LIGHT = """
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.09,1.16,1.24);
        if(id!=15) {
            float rim=pow(1.-clamp(dot(n,v),0.,1.),2.);
            c+=rim*vec3(.29,.204,.097)*max(0.,dot(n,vec3(-.34,.56,-.76)));
            c*=vec3(1.,1.04,1.085);
        }
        return mat;
    }
    float lit=.73+.18*n.y+.12*n.z-.08*n.x;
    if (id==30) {
        c*=vec3(.85,.95,1.02)*lit;
        c=mix(c,vec3(.94,.77,.58),.24);
    }
    if (id==31) c*=lit;
    if (id==32) {
        vec2 q=vec2(abs(pos.x),pos.z);
        c*=lit*(1.-.66*zone(q,vec2(.306,.596),vec2(.091,.07)));
    }
    if (id==33) c*=.84+.22*n.y+.14*n.z;
    return -1;
}
"""

def phone(m, f):
    # The screen faces the men. Two lenses, a flash and the rubbed edge of a petrol blue case.
    m.box([0,0,0],[.074,.154,.009],"122329","metal",6,33)
    m.box([0,0,.003],[.071,.151,.006],"205057","grain",6,33)
    m.box([0,0,.006],[.067,.145,.001],"2b6265","grain",7,33)
    m.box([.016,.054,.007],[.033,.034,.004],"163037","metal",3,33)
    for x,y in [(.024,.062),(.009,.046)]:
        for z,r,c in [(.009,.0074,"c1986a"),(.010,.0064,"131a24"),(.011,.0034,"324554")]:
            m.tube([(x,y,z),(x,y,z+.0011)],r,c,"metal",12,.6,33)
        m.ball((x-.0015,y+.0015,.0122),.0012,"c4e8e4","grain",6,spec=33)
    m.ball((.007,.063,.009),.003,"fff1bc","grain",8,spec=33)
    m.box([-.037,.024,0],[.002,.022,.005],"cf9969","metal",5,33)

PROPS={"phone":phone}

def coffee(m):
    p=[0,0,0]
    m.lathe(p,[(0,.037),(.004,.057),(.011,.073),(.014,.071),(.008,.046),(.008,0)],"f4ddbe","grain",sides=28,spec=33)
    m.lathe(p,[(.008,.026),(.015,.027),(.024,.037),(.077,.044),(.08,.043),(.08,.04),(.066,.039),(.066,0)],"fff1d4","grain",sides=24,spec=33)
    m.lathe(p,[(.064,.043),(.069,.044)],"206266","grain",sides=24,spec=33)
    m.lathe(p,[(.069,.040),(.069,0)],"743d1c","grain",sides=24,spec=33)
    m.lathe(p,[(.070,.037),(.070,0)],"3f1c12","grain",sides=24,spec=33)
    m.tube([[.04,.066,0],[.059,.068,0],[.066,.06,0],[.063,.043,0],[.036,.027,0]],.005,"fbebd6","grain",10,.6,33)

def booth():
    m=Mesh()
    m.box([0,.718,.629],[1.48,.064,.698],"99613c","elm",2.6,32)
    m.box([0,.68,.629],[1.46,.023,.675],"543021","elm",3,31)
    for x in [-.306,.306]:
        with m.at([x,.75,.596],ry(190 if x<0 else 14)):coffee(m)
    m.box([0,.41,0],[3,.105,.48],"824037","cloth",3,31)
    m.box([0,.73,-.276],[3,.81,.17],"7a2f24","cloth",3,31)
    for x in np.arange(-1.48,1.51,.135):
        m.box([x,.74,-.185],[.129,.742,.039],"964331","cloth",4,31)
    m.box([0,1.126,-.26],[3,.054,.23],"563927","elm",3,31)
    m.box([0,1.128,-.142],[3,.013,.007],"dda954","metal",3,31)
    m.box([0,1.09,-.487],[6,.08,.42],"80502f","elm",2,31)
    for x in (-2.35,-1.42,-.54,.54,1.42,2.35):
        m.box([x,2,-.599],[.075,2,.12],"245052","elm",2,31)
        m.box([x-.025,2,-.529],[.009,2,.019],"b4884e","metal",3,31)
    m.box([0,1.84,-.604],[6,.064,.125],"2d5651","elm",2,31)
    for i in range(-20,21):
        m.box([i*.156,2.09,-.96],[.156,.03,1.05],("b94d2c" if i%2 else "f5dfa9"),"cloth",3,31,rot=rx(-17))
    m.box([0,3,-8],[36,11,.24],"c59067","plaster",1,30)
    for x in range(-14,15,2):
        m.box([x,2,-7.8],[1.21,2.6,.2],"e6c499","plaster",1,30)
        m.box([x,2,-7.67],[1.03,2.4,.11],"30505a","grain",1,30)
        m.box([x,2,-7.59],[.058,2.4,.07],"c19468","elm",2,30)
        m.box([x,2.4,-7.59],[1,.064,.07],"daa97c","elm",2,30)
        m.box([x,.81,-7.56],[1.47,.14,.33],"f4cd97","plaster",2,30)
    return m

def ease(t):
    x = min(1.,max(0.,t))
    return x*x*(3-2*x)


def sweep(f):
    """Index contact is in phone space. Lift clear when going back for another stroke."""
    for keys, sign in [(("flick","more","last"),1), (("rewind",),-1)]:
        beats=[when("moment."+k) for k in keys]
        if beats[0]-21 <= f <= beats[-1]+23:
            blend=ease((f-beats[0]+21)/16)*ease((beats[-1]+23-f)/17)
            h=.0
            for at in beats:
                u=f-at
                h+=sign*(ease((u+5)/10) - .5*ease((u+14)/8) - .5*ease((u-5)/10))
            near=max(ease((7-abs(f-at))/3) for at in beats)
            return blend, [.017+.05*(1-near), h*.094, -.009-.038*(1-near)]
    return 0.,None


def pose(k,f):
    p=business.pose(k,f)
    if k=="G":
        grip=business.crew().arm(k,"R",f)
        grip.update(oppose=46.,thumb=np.array([-16,41,44]),spread=np.array([-10,1,6,11]))
        arms={"R":grip}
        amount,point=sweep(f)
        if amount:
            center,R=business.crew().prop("phone",f)
            arm=hands.touching("L",center+R@point,[.5,-1.,-.44],
                               R@[-.92,.36,.43],R@[.32,-.92,.24],"point","index")
            base=business.crew().arm(k,"L",f)
            arms["L"]=hands.blend(base,(amount,arm,[.045,.064,-.018]))
        hands.repose(p,arms)
    return p


def stage(width,samples):
    global scope,room
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,
                    episode=PEOPLE.read_text()+LIGHT,once=samples==4)
    men.upload(scope)
    room=dict(draws=scope.upload(booth().pack()),uniforms=dict(cabin=0))
    return scope

def prepare(f,batch_type=Mesh):
    layers=[dict(mesh=business.draw(batch_type(),f).pack(),uniforms=dict(cabin=0))]
    for k in play.cut[f]["visible"]:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                       uniforms=dict(cabin=2,artist="MG".index(k),anchor=p["S"],speech=float(p["talk"]))))
    return layers

def draw(f,layers,*,readback=None):
    return scope.render([room,*layers],play.lenses[f],dict(time=f/30),
                        clear=(.84,.74,.58),readback=readback)
