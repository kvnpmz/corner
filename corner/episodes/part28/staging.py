"""Christmas supper, by the light of the tree and the dining room sconces."""
from pathlib import Path
import numpy as np
import look, play, blocking, needlework, feast, interior
from ensemble import men, perform, furniture, hands
from model import Mesh, ry, rx, rz
from blocking import PLACES, ease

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

        if(id==11 && artist>1)c*=artist==2?vec3(1.64,1.55,1.50):vec3(1.42,1.34,1.32);
        if(id==11 && artist==1)c*=vec3(1.11,1.16,1.25);
        if(id==11 && artist==3)c*=vec3(1.16,1.18,1.16);
        if(id==11 || id==21){
            float rim=pow(1.-max(dot(n,v),0.),2.);
            c+=vec3(.14,.061,.013)*rim*max(0.,n.y-.8*n.x);
        }
        return mat;
    }
    if(id==37) {
        vec3 sky=mix(vec3(.375,.338,.51),vec3(.04,.097,.226),smoothstep(.92,1.98,pos.y));
        c=sky+(c-.5)*.081;
        return -1;
    }
    if(id==38){
        c*=.71+.2*n.y+.1*dot(n,v);
        float t=fract(28.*pos.y);
        c+=.031*sin(t*6.28);
        return -1;
    }
    if(id==31){c*=1.21+.11*sin(time*4.+23.*pos.x+7.*pos.y);return -1;}
    if(id==34) {
        float a=(abs(pos.x)>2.?pos.z:pos.x);
        vec2 p=vec2(a*6.,pos.y*5.);
        float pattern=smoothstep(.88,1.,cos(p.x*3.14)*cos(p.y*3.14));
        float branch=pow(abs(sin(3.14*p.x)*sin(3.14*p.y)),6.);
        float glow=zone(vec2(a,pos.y),vec2(.68,1.45),vec2(.61,.57))
                   +zone(vec2(a,pos.y),vec2(-1.22,1.12),vec2(.96,.67));
        c=c*(.57+.22*pattern+.22*branch)+glow*vec3(.33,.123,.026);
        return -1;
    }
    if (id==35){
        vec2 f=abs(fract(pos.xz*6.35)-.5);
        vec2 l=1.-smoothstep(vec2(.033),vec2(.042),f);
        float v=(1.-smoothstep(.081,.09,f.x))+(1.-smoothstep(.081,.09,f.y));
        c*=1.-.19*v;
        c=mix(c,vec3(.91,.665,.35),.21*max(l.x,l.y));
        c*=.79+.14*cos(pos.x*3.7)+.06*sin(pos.z*12.);
        c*=.69+.31*smoothstep(.10,.20,length(abs(pos.xz)-vec2(.335,.312)));
        return -1;
    }
    if(id==36){
        float t=dot(n,normalize(vec3(-.6,.65,.49)));
        c*=vec3(.61,.58,.63)+max(0.,t)*vec3(.53,.44,.23);
        c+=vec3(.82,.64,.41)*pow(max(0.,dot(n,normalize(v+vec3(-.6,.65,.49)))),22.);
        return -1;
    }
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
    p["arch"]=.45*ease(f,1379,1408) if k=="M" else 0
    return furniture.hooks(p,table,chair)

def details(k,m,p):
    if k not in "MGD": return
    x,z,d=PLACES[k]
    lift=blocking.lift(k,p['frame'])
    g=hands.grip(p,"R")+ry(d)@[-.013,.005,-.013]
    with m.at(g,ry(d+52)@rx((28 if k=="M" else 34)-(50 if k=="G" else 86)*lift)):
        m.tube([[0,0,-.082],[0,0,-.068],[0,0,.054],[0,0,.071]],[.008,.009,.004,.006],
               "e2ceb5","metal",7,.43,32)
        if k=="M":
            m.ball([0,.006,.114],[.022,.016,.023],"86a234","grain",9,.48,33)
            m.ball([-.004,.007,.118],[.021,.017,.014],"acbb44","grain",7,.55,33)
        m.box([0,0,.076],[.027,.005,.018],"c4bfb8","metal",spec=32)
        for j in [-3,-1,1,3]:
            m.tube([[j*.0038,0,.083],[j*.0038,.006,.124]],[.0024,.0014],"f7e6ca","metal",5,.42,32)

def sock(m):
    with m.at([1.52,1.101,-1.637]):
        m.lathe([0,0,-.066],[(-.456,.07,.04,.04,0),(-.425,.134,.052,.045,0),
                 (-.353,.144,.06,.06,0),(-.288,.09,.05),(-.21,.094,.05),(-.051,.101,.047)],
                 "c72039","cloth",20,.69,33,(3,2),power=.7)
        m.ball([-.098,.152,-.043],.018,'e6ad46','metal',9,.5,32)
        m.lathe([0,0,-.055],[(-.072,.1,.046),(-.062,.126,.049),(.059,.126,.05),(.072,.111,.046)],
                "eac89c","rib",24,.79,32,power=.4)
        m.quad([[-.117,-.065,0],[.117,-.065,0],[.117,.065,0],[-.117,.065,0]],"ffffff","cuff",spec=32)
        for sign in (-1,1):
            for j in range(3):
                x=sign*(.055+.015*j)
                interior.leaf(m,[.049*sign,.034,.001],[x,.021+.012*j,.003],.008,"297040")
            for x,y in [(.06,.032),(.053,.04),(.051,.028)]:
                m.ball([x*sign,y,.005],.0062,"cb0e2c","grain",7,.52,36)
        for y in (-.066,.066):
            m.tube([[-.119,y,-.008],[.119,y,-.008]],.008,"fbe6bc","rib",8,.6,32,ref=[0,1,0])
        for y in [-.115,-.224]:
            for j in range(-6,7):
                a=.156*j
                x,z=.091*np.sin(a),-.060+.051*np.cos(a)
                m.tube([[x-.0073,y,z],[x,y+.008*(-1)**j,z],[x+.0073,y,z]],[.002,.003,.002],"ffe6b5","rib",6,.36,32)
        for j in [-1,0,1]:
            with m.at([.054*j,-.171,-.012-.009*abs(j)],ry(j*18)):
                for i in range(6):
                    with m.at([0,0,0],rz(i*60)):
                        m.tube([[0,0,0],[0,.026,0]],.0024,"fff3d9","rib",6,.4,32)
                        m.tube([[-.007,.021,0],[0,.014,0],[.007,.021,0]],.0018,"e7c787","rib",6,.4,32)
        m.tube([[-.097,.056,-.05],[-.117,.144,-.049],[-.083,.158,-.048],[-.066,.066,-.03]],.011,"ca1639","rib",7,.63,32)

def diningroom():
    m=Mesh()
    for d in [0,90,180,270]:
        with m.at([0,0,0],ry(d)):
            m.box([0,1.4,-2.12],[4.32,3.4,.1],"745144","plaster",2,34)
            m.box([0,.5,-2.01],[4.2,1,.06],"432534","elm",2,33)
            m.box([0,1,-1.986],[4.2,.06,.085],"8f552f","elm",2,33)
    m.box([0,.72,0],[1.75,.066,.96],"a63334","cloth",4,35)
    for k,(x,z,d) in PLACES.items():
        with m.at([x,0,z],ry(d)):
            m.box([0,.73,-.212],[.437,.63,.065],"64311d","elm",3,33)
            m.box([0,.754,-.177],[.389,.52,.026],"7c2d26","cloth",2,33)
            m.lathe([0,.754,.438],[(0,.09),(.012,.137),(.021,.145),(.023,.134),(.012,.105),(.01,.001)],"f9dbae","grain",32,.45,32)
            feast.carve(m)
    m.box([1.27,.74,-1.9],[1.38,1,.27],"3e2321","elm",2,33)
    m.box([1.27,1.267,-1.87],[1.49,.07,.31],"8f5236","elm",2,33)
    sock(m)
    feast.decorate(m)
    interior.trim(m)
    return m

def dish(m,f):
    z=blocking.dish_z(f)
    with m.at([-.554,.753,z]):
        m.lathe([0,0,0],[(0,.06),(.021,.095),(.031,.102),(.04,.103),(.04,.094),(.017,.066),(.016,.001)],
                 "f7d599","grain",28,.7,32)
        feast.potato(m)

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
