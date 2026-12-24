"""Christmas supper, by the light of the tree and the dining room sconces."""
from pathlib import Path
import numpy as np
import look, play, blocking, needlework, feast
from ensemble import men, perform, furniture, hands
from model import Mesh, ry, rx, rz, mix, norm, col
from blocking import PLACES, CUFF, ease

palette=men
PEOPLE=Path("library/vehicles/pink_coupe/v1/actors.glsl")

PAINT="""
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==17 && artist<=1) {
        float chest=1.-smoothstep(17.04,17.19,tag);
        vec3 dye=artist==0?vec3(.045,.43,.234):vec3(.766,.064,.108);
        vec3 rib=mapAt(tex,col.xy);
        float letter=mapAt(key,uv).r*chest*step(.01,uv.y);
        c=col.z*mix(dye,vec3(1.25,1.21,1.16),letter)*(.35+.65*rib);
        return 2;
    }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==15){
            float white=smoothstep(.48,.76,c.r)*smoothstep(.13,.34,c.g);
            c=mix(c,vec3(.95,.826,.706)*c.r,white*.83);
        }
        if(id==11 && artist>1)c*=artist==2?vec3(1.64,1.55,1.50):vec3(1.42,1.34,1.32);
        if(id==11 && artist==1)c*=1.15;
        return mat;
    }
    if(id==31)return -1;
    if(id==32){c*=.83+.18*n.y+.1*dot(n,v);return -1;}
    if(id==33){c*=.67+.32*max(0.,dot(n,normalize(vec3(-.4,.76,.47))));return -1;}
    return 0;
}
"""

def fit(k,man):
    man.design.update(crown=None,tie=None,cuffs=None)
    if k in "MG":
        man.design["maps"]=dict(man.design["maps"],coat="cloth",band="rib")
        man.design["band"]=dict(colour="0c5735" if k=="M" else "961a23",tile=(3,.75))
        man.bind=dict(man.bind,key="noPlans")

def pose(k,f):
    p=perform.pose(play.row(k,f),f)
    x,z,d=PLACES[k]
    table=furniture.Surface(0,0,1.75,.96,.753)
    chair=furniture.Surface(x,z,.47,.47,.436)
    if k in "MGD":
        r=ry(d)
        a=hands.spec(p["P"]["wrist.R"],r@[-.56,-1,-.45],r@[.53,.41,.8],r@[.85,-.46,-.25],"hold")
        hands.repose(p,{"R":a})
    return furniture.hooks(p,table,chair)

def details(k,m,p):
    if k not in "MGD": return
    x,z,d=PLACES[k]
    f=p["frame"]
    lift={"D":1-ease(f,206,214),"G":1-ease(f,876,909),
          "M":ease(f,1085,1114)-ease(f,1147,1205)}[k]
    g=hands.grip(p,"R")+ry(d)@[-.013,.005,-.013]
    with m.at(g,ry(d+52)@rx(34-86*lift)):
        m.tube([[0,0,-.082],[0,0,-.068],[0,0,.054],[0,0,.071]],[.008,.009,.004,.006],
               "e2ceb5","metal",7,.43,32)
        m.box([0,0,.076],[.027,.005,.018],"c4bfb8","metal",spec=32)
        for j in [-3,-1,1,3]:
            m.tube([[j*.0038,0,.083],[j*.0038,.006,.124]],[.0024,.0014],"f7e6ca","metal",5,.42,32)

def sock(m):
    with m.at(CUFF):
        m.lathe([0,0,-.066],[(-.456,.07,.04,.04,0),(-.425,.134,.052,.045,0),
                 (-.353,.144,.06,.06,0),(-.288,.09,.05),(-.21,.094,.05),(-.051,.101,.047)],
                 "c72039","cloth",20,.69,33,(3,2),power=.7)
        m.ball([-.098,.152,-.043],.018,'e6ad46','metal',9,.5,32)
        m.box([0,0,-.052],[.235,.134,.097],"eac89c","rib",spec=32)
        m.quad([[-.117,-.065,0],[.117,-.065,0],[.117,.065,0],[-.117,.065,0]],"ffffff","cuff",spec=32)
        for y in (-.066,.066):
            m.tube([[-.119,y,-.008],[.119,y,-.008]],.008,"fbe6bc","rib",8,.6,32,ref=[0,1,0])
        m.tube([[-.097,.056,-.05],[-.117,.144,-.049],[-.083,.158,-.048],[-.066,.066,-.03]],.011,"ca1639","rib",7,.63,32)

def diningroom():
    m=Mesh()
    for d in [0,90,180,270]:
        with m.at([0,0,0],ry(d)):
            m.box([0,1.4,-2.12],[4.32,3.4,.1],"684435","plaster",2,33)
            m.box([0,.5,-2.01],[4.2,1,.06],"432534","elm",2,33)
            m.box([0,1,-1.986],[4.2,.06,.085],"8f552f","elm",2,33)
    m.box([0,.72,0],[1.75,.066,.96],"a2393a","cloth",4,32)
    for k,(x,z,d) in PLACES.items():
        with m.at([x,0,z],ry(d)):
            m.box([0,.73,-.212],[.437,.63,.065],"64311d","elm",3,33)
            m.box([0,.754,-.177],[.389,.52,.026],"7c2d26","cloth",2,33)
            m.lathe([0,.754,.438],[(0,.09),(.012,.137),(.021,.145),(.023,.134),(.012,.105),(.01,.001)],"f9dbae","grain",32,.45,32)
            m.ball([.025,.785,.46],[.071,.019,.052],"98442a","grain",11,.45,33)
    m.box([1.27,.74,-1.9],[1.38,1,.27],"3e2321","elm",2,33)
    m.box([1.27,1.267,-1.87],[1.49,.07,.31],"8f5236","elm",2,33)
    sock(m)
    feast.decorate(m)
    return m

def dish(m,f):
    z=.147-.193*ease(f,0,28)
    with m.at([-.51,.753,z]):
        m.lathe([0,0,0],[(0,.06),(.021,.095),(.031,.102),(.04,.103),(.04,.094),(.017,.066),(.016,.001)],
                 "f7d599","grain",28,.7,32)
        m.ball([0,.047,0],[.055,.037,.045],"e09a32","grain",10,.49,33)

def stage(width,samples):
    global scope,room
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,episode=PEOPLE.read_text()+PAINT,once=samples==4)
    men.upload(scope)
    scope.map("noPlans",needlework.jersey())
    scope.map("cuff",needlework.nameband())
    room=dict(draws=scope.upload(diningroom().pack()),uniforms={"cabin":0})
    return scope

def prepare(f,batch_type=Mesh):
    bowl=batch_type()
    dish(bowl,f)
    layers=[dict(mesh=bowl.pack(),uniforms={"cabin":0})]
    for k in play.cut[f]["visible"]:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                  uniforms=dict(cabin=2,artist="MGCFD".index(k),anchor=p["S"],speech=float(p["talk"]))))
    return layers

def draw(f,layers,*,readback=None):
    return scope.render([room,*layers],play.lenses[f],common=dict(time=f/30.),readback=readback)
