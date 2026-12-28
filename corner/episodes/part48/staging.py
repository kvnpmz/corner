"""A Safe Space. A walnut table, a very short settee, and one box within reach."""
import numpy as np

import look
import marv_pistol
import pink_coupe as coupe
import room
import business
from ensemble import hands
from PIL import Image,ImageDraw,ImageFont
from motion import keys
from directions import when
from functools import lru_cache
from model import norm
import play
from ensemble import men as palette, studio
from model import Mesh, rx, ry, rz


@lru_cache(maxsize=1)
def carton():
    m=Mesh()
    m.box([0,.059,0],[.218,.118,.142],"168f9c","grain",4,8)
    for y,c,h in [(.008,"13556c",.015),(.019,"f5c679",.005),(.109,"ffc982",.005),(.119,"24a5ae",.012)]:
        m.box([0,y,0],[.221,h,.145],c,"grain",4,8)
    for i in [-2,-1,0,1,2]:
        with m.at([.044*i,.062,.073]):
            for angle in range(0,360,72):
                with m.at(rot=rz(angle)):
                    m.ball([0,.011,0],[.005,.009,.001],"fceacd","grain",6,.7,8)
            m.ball([0,0,.001],[.005,.005,.002],"eda647","grain",6,.7,8)
    m.ball([0,.125,0],[.081,.002,.033],"f5ddae","grain",16)
    m.ball([0,.126,0],[.074,.002,.028],"0d3446","grain",16)
    folds = np.linspace(-1,1,13)
    for layer in (0,1):
        strips=[]
        for t in [0,.24,.51,.78,1]:
            strip=[]
            for x in folds:
                curl = (np.sin(x*6.6+1.5*layer)*.017+layer*.026)*(.45+.5*t)
                top = .099+.033*np.sin(4*x+layer*.9)+.021*x*x
                strip.append([x*(.054+.025*t)+.026*t*t*(1-2*layer),
                              .124+t*top*(1-.22*layer),curl+.01*(x-layer)])
            strips.append(strip)
        for a,b in zip(strips,strips[1:]):
            for j in range(len(folds)-1):
                m.quad([a[j],b[j],b[j+1],a[j+1]],"fffff8","grain",(.3,.3),spec=8)

    return m.pack()


def tissues(m, f):
    for name,part in carton().items():
        v=part.copy()
        v[:,:3]=part[:,:3]@m.rot.T+m.pos
        v[:,3:6]=part[:,3:6]@m.rot.T
        m.batches[name].append(v)


PROPS = {"box":tissues}


def office():
    m=Mesh()
    room.salon(m)
    m.box([0,-.05,0],[4,.1,6],"805438","elm",2,30)
    for x,z,a in [(0,-1.195,0),(0,2.843,180),(-2.046,.77,90)]:
        with m.at([x,0,z],ry(a)):
            m.box([0,1.57,0],[4.21,3.14,.08],"749d91","plaster",1.65,31)
            m.box([0,.389,.061],[4.13,.794,.042],"30544f","elm",2.25,32)
            m.box([0,.794,.089],[4.126,.056,.063],"6a4532","elm",2,33)
            m.box([0,.834,.096],[4.125,.016,.066],"e1af61","elm",2,33)
            for i in range(-7,8):
                m.box([i*.312,.398,.088],[.032,.774,.028],"4a6860","elm",3,32)
    room.window(m)
    room.door(m)
    room.decorate(m)
    return m


def privacy():
    image=Image.new("RGB",(532,136),"#164644")
    font=ImageFont.truetype("engine/fonts/Inter-Bold.ttf",63)
    d=ImageDraw.Draw(image)
    d.rectangle((8,8,524,128),outline="#c49657",width=2)
    d.text((266,65),"IN SESSION",font=font,anchor="mm",fill="#ffe7a8")
    return np.asarray(image)


PAINT=studio.SHADOWS+"""
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id>=40 && id<=59 && cabin==0)return coupePaint(id,c,n,v);
    if(id>=10 && id<30){
        int t=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.135,1.18,1.235);
        if(id==15)c*=1.055;
        if(id==11 && artist==2)c*=vec3(1.46,1.39,1.36);
        if(id==11 || id==21){
            float rim=pow(1.-max(0.,dot(n,v)),2.);
            c+=vec3(.16,.088,.033)*rim*max(0.,n.y+n.x);
        }
        return t;
    }
    if(id==30){
        if(n.y>.8)c*=contactShade(pos);
        c*=.64+.34*n.y+.08*n.x;
        return -1;
    }
    if(id==31){
        float a=pos.x+.62*pos.y;
        float sun=(smoothstep(.43,.54,a)-smoothstep(1.78,1.94,a));
        float glaze=.94+.06*smoothstep(.36,.64,fract(a*3.6));
        c*=glaze*(.69+.16*smoothstep(.7,1.9,pos.y)+vec3(.26,.16,.048)*sun);
        float glow=zone(pos.xy,vec2(-1.13,1.32),vec2(.51,.458))*step(pos.z,0.);
        c+=glow*vec3(.39,.168,.065);
        return -1;
    }
    if(id==37) {c*=1.09+.047*sin(29.*pos.x);return -1;}
    if(id==32 || id==33){
        vec3 sun=vec3(.73,.74,.84)+max(0.,dot(n,normalize(vec3(.7,.83,.44))))*vec3(.42,.33,.19);
        c*=sun*(id==32?.91:1.);
        return -1;
    }
    if(id==35){ c*=.54; return -1; }
    if(id==36){c*=.9+.04*sin(floor(4.*pos.x));return -1;}
    return 0;
}
"""


def pose(k,f):
    p=business.pose(k,f)
    if k=="D":
        tip=when("moment.tip")
        point=keys(f,[(0,0),(tip-19,0),(tip+1,1),(tip+18,1),(tip+37,0)])[0]
        line=.5-.5*np.cos(f*np.pi/37)
        x=.248-.082*line-.004*np.sin(f*1.3)
        z=.906+.006*np.sin(.99*f)
        tilt=norm(np.array([.42,.82,.53])*(1-point)+np.array([-.88,.18,.59])*point)
        end=np.array([x,.735+.002*np.cos(f*.86),z])*(1-point)+np.array([.28,1.153,.856])*point
        target=end+.049*tilt
        right=hands.touching("R",target,[1,-.86,.12],[-.51,-.2+.43*point,-.8],[-1,-.42,.45],"pinch","pinch")
        arms={"R":right}
        press=when("cue.press.peak")
        if press-22<f<press:
            left=business.crew().arm("D","L",f)
            outward=keys(f,[(press-22,0),(press-7,1),(press,0)])[0]
            left["wrist"]=left["wrist"]+outward*np.array([-.048,0,.00768])
            arms["L"]=left
        hands.repose(p,arms)
        p["nib"]=tilt
    return p


def pen(m,p):
    shaft=p["nib"]
    q=hands.grip(p,"R")-.049*shaft
    m.tube([q+t*shaft for t in [0,.015,.027,.033,.142,.157]],[.001,.0068,.007,.0068,.0072,.0062],
           "242137","metal",9,.76,33)
    for t,r in [(.007,.0049),(.026,.0074),(.132,.0075),(.155,.0068)]:
        m.tube([q+t*shaft,q+(t+.006)*shaft],r,"ffc86e","metal",8,.6,33)


def details(k,m,p):
    if k!="D":return
    with m.at(p["H"],p["R"]["head"]):
        for i in [-1,1]:
            with m.at([i*.037,-.005,.104],ry(i*12)):
                circle=[[.031*np.cos(a),.026*np.sin(a),0] for a in np.linspace(0,np.pi*2,23)]
                m.tube(circle,.00245,"3f1924","elm",6,.6,33,cap=False)
                m.tube(circle[2:8],.00268,"cb8743","metal",6,.6,33,cap=False)
            m.tube([[i*.067,.003,.098],[i*.079,.006,.073],[i*.089,0,.001]],.0025,"632f1a","elm",6)
        m.tube([[-.008,-.003,.111],[0,.002,.116],[.008,-.003,.111]],.0026,"ebbc71","metal",6)
    pen(m,p)


def stage(width,samples):
    global scope,walls,road,chair
    src="".join((coupe.HERE/f).read_text() for f in ("coupe.glsl","actors.glsl"))+PAINT
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    scope.plain("privacy",privacy())
    walls=scope.upload(office().pack())
    road=scope.upload(room.outside().pack())
    bench=Mesh()
    room.chair(bench)
    chair=scope.upload(bench.pack())
    return scope


def insert(m,p):
    play.cast["D"].hands(m,p)
    pen(m,p)
    for side in "LR":
        el,w=(p["P"][b+"."+side] for b in ("lowerarm01","wrist"))
        m.tube([el+np.array([0,-.043,.438]),el,.55*el+.45*w,w],[.059,.047,.042,.031],"188987","cloth",9,.76,8)
        m.tube([.067*el+.933*w,.04*el+.96*w],.034,"e7aa56","metal",8,.5,8)


def prepare(f,batch_type=Mesh):
    shot=play.cut[f]
    pos=business.places(play,f)["box"]
    shadows=[studio.shadow(pos,(.14,.091),.68),studio.shadow([-.684,.71,.698],(.238,.228),.7),
             studio.shadow([.56,.71,.71],(.098,.073),.82),studio.shadow([.195,.71,.886],(.12,.134),.69)]
    layers=[]
    for k in shot["visible"]:
        if k=="D" and shot["id"]=="answer":
            p,m=pose(k,f),batch_type()
            insert(m,p)
        else:
            p,m=play.person(k,f,batch_type)
        shadows.extend(studio.under(p))
        if k=="D":
            for side in "LR":
                w=p["P"]["wrist."+side]
                shadows.append(studio.shadow([w[0],.71,w[2]-.024],(.08,.112),.5*float(np.clip((1-w[1])/.26,0,1))))
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist="MGD".index(k),anchor=p["S"],speech=float(p["talk"]))))
    layers.append(dict(mesh=business.draw(batch_type(),f).pack(),uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,**studio.shades(shadows))),*layers]


def draw(f,layers,*,readback=None):
    scene=[dict(layers[0],draws=walls)]
    if play.cut[f]["visible"]==["D"]:
        scene.append(dict(draws=chair,uniforms={"cabin":0}))
    if play.cut[f]["id"] in {"car","indicate"}:
        scene.append(dict(draws=road,uniforms={"cabin":0,"coupeTransmission":0.}))
    return scope.render([*scene,*layers[1:]],play.lenses[f],dict(time=f/30),readback=readback)
