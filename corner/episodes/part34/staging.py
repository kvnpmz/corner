"""The Polygraph. A windowless interview room with one working instrument."""
from pathlib import Path
from functools import lru_cache
from math import sin, cos, pi
import numpy as np
import business
from directions import when
from ensemble import men, hands
import look
import play
from model import Mesh, Rigid, rx, ry, rz, ease, mix, norm, col

palette = men
A = np.array
PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")
PAINT = """
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id >= 10 && id < 30) {
        int mat = seated(id, c, n, v, loc);
        if(id==11) c*=1.-.41*zone(col.xy,vec2(0.,-59.),vec2(38.,8.))*smoothstep(66.,84.,col.z);
        if (mat>0) {
            float bounce=max(0.,dot(n,normalize(vec3(.47,.83,-.48))));
            c+=vec3(.095,.108,.081)*bounce;
            c*=vec3(.97,1.0,.994);
        }
        return mat;
    }
    if(id==31){
        float stripe=smoothstep(.3,.52,cos(28.*pos.y+pos.x*6.-pos.z*7.));
        float glint=stripe*.16+.14;
        c*=vec3(.62,.68,.75)+vec3(.89,.83,.62)*glint;
        c*=1.-.24*smoothstep(1.5,2.9,pos.y);
        return 0;
    }
    if(id==32){
        c*=.76+.19*n.y;
        c*=1.-.63*zone(pos.xz,vec2(0.,-.072),vec2(.206,.142));
        c*=1.-.34*zone(pos.xz,vec2(.26,.32),vec2(.21,.14));
        c*=1.-.42*zone(pos.xz,vec2(-.26,.23),vec2(.22,.098));
        return 0;
    }
    if(id==33){c=col*(.79+.24*mapAt(tex,uv).r);return -1;}
    if(id==34){c*=vec3(.79,.86,.89)+.26*n.y+.09*max(n.z,0.);return 0;}
    return 0;
}
"""
Y=.752
BOX=A([0,Y+.075,-.075])
METER=rx(-17)
PANEL=A([0,.127,.092])


@lru_cache(None)
def imperial():
    """Two swept wings with a waxed curl and hand-combed light catching the ridges."""
    b=Rigid()
    for s in (-1,1):
        path=A([[0,-55,103],[7,-54,105],[17,-55,101],[27,-58,96],
                [37,-61,91],[46,-62,87],[54,-59,84],[59,-54,83],
                [59,-49,84],[57,-46,85],[54,-46,86]],float)
        path[:,0]*=s
        widths=A([5,9,10,10.5,9,7,5,3.8,2.8,1.8,.34])
        b.tube(path*.001,widths*.001,"58301d","grain",9,.5,tile=(.55,1.6))
        for i,h in enumerate([-.76,-.53,-.19,.18,.47,.73]):
            hair=path.copy()
            hair[:,1]+=widths*h
            hair[:,2]+=widths*(1-h*h)**.5*.91
            hair[:5,1]+=np.linspace(2,-1,5)
            hair[:5,0]+=s*np.linspace(2*h,0,5)
            hair[:,2]+=.24*sin(2*i)
            b.tube(hair*.001,widths*.00018,["422015","6d3b20","90502b","66361b","ad6635","854723"][i],
                   "grain",5,.3,tile=(.15,1.2))
    return b


def details(k,b,p):
    if k=="G":
        with b.at(p["H"],p["R"]["head"]*1.055):
            imperial().draw(b)


def room():
    b=Mesh()
    b.box([0,-.04,0],[7,.08,7],"413733","plaster",2)
    for angle in [0,90,-90,180]:
        with b.at([0,0,0],ry(angle)):
            b.box([0,1.58,-2.6],[5.28,3.2,.13],"849892","plaster",1.35,spec=31)
            b.box([0,.468,-2.52],[5.28,.936,.05],"375956","plaster",1.7,spec=31)
            for y,t,d,c in [(0.92,.078,.066,"402d21"),(.96,.018,.076,"976c45"),(.08,.15,.065,"372820"),
                            (2.86,.12,.08,"433629"),(2.79,.03,.09,"7f603f")]:
                b.box([0,y,-2.49],[5.2,t,d],c,"elm",1.6)
    b.box([0,3.,0],[5.25,.18,5.25],"a5a28f","plaster",1.6,spec=31)
    # Wired glass, slatted shade, dark frame
    with b.at([.03,1.84,-2.45]):
        b.box([0,0,0],[2.6,1.45,.07],"301f17","elm",2)
        b.box([0,0,.04],[2.48,1.33,.035],"6f8888","plaster",2,spec=31)
        for i in range(-7,8):
            b.box([0,i*.085,.084],[2.5,.019,.092],"617377","metal",3,rot=rx(46),spec=31)
        for x in (-1.,-.97,.97,1.,-.035,.035):
            b.box([x,0,.14],[.01,1.38,.012],"433f30","cloth",2)
        b.box([0,-.711,.071],[2.72,.068,.16],"674029","elm",2)
    for side in (-1,1):
        with b.at([side*2.22,0,-1.6],ry(-side*90)):
            for n in range(3):
                x=.57*(n-1)
                b.box([x,.712,0],[.561,1.424,.54],"233437","metal",2,spec=31)
                for j in range(4):
                    y=.239+.33*j
                    b.box([x,y,.278],[.52,.31,.042],"455654","metal",2,spec=31)
                    b.box([x,y+.06,.303],[.157,.064,.008],"b08c5d","metal",4,spec=31)
                    b.box([x,y+.06,.31],[.137,.046,.005],"c2bda3","grain",5,spec=31)
                    b.box([x,y-.032,.331],[.194,.036,.056],"a59066","metal",3,spec=31)
            for j in range(5):
                b.box([.39,1.436+j*.024,.022],[.34,.023,.38],"b09b75" if j%2 else "916844","paper",3,
                      rot=ry(11*sin(j*10)),spec=31)
    for s in (-1,1):
        with b.at([s*.56,0,0],ry(-s*78)):
            b.box([0,.414,0],[.47,.069,.47],"4e3027","elm",2)
            b.box([0,.729,-.244],[.46,.64,.059],"402a20","elm",2)
            b.box([0,.807,-.212],[.423,.373,.049],"703e2b","cloth",2)
            for x in (-.19,.19):
                for z in (-.19,.19):
                    b.box([x,.2,z],[.04,.4,.04],"272626","metal",3)
    b.box([0,Y-.051,0],[.718,.073,1.31],"39251e","elm",2)
    b.box([0,Y-.017,0],[.732,.034,1.327],"8c5937","elm",1.82,spec=32)
    b.box([0,Y-.021,.664],[.716,.007,.002],"c8a76e","metal",3)
    for x in (-.308,.308):
        for z in (-.6,.6):
            b.box([x,.34,z],[.049,.68,.049],"29302c","metal",3)
    housing(b)
    return b


def disc(b,x,y,z,r,d,c,spec=0):
    with b.at([x,y,z],rx(90)):
        b.lathe([0,0,0],[(0,r),(d*.77,r),(d,r*.93),(d,0)],c,"metal",24,spec=spec)


def housing(b):
    # Enamel case, two brass catches.
    b.box([0,Y+.04,-.075],[.325,.08,.202],"26332e","elm",4)
    b.box([0,Y+.056,-.075],[.33,.004,.205],"131c1d","elm",4)
    for x in (-.114,.114):
        b.box([x,Y+.052,.031],[.037,.043,.012],"b88e52","metal",5)
        b.box([x,Y+.047,.038],[.019,.031,.008],"73542e","metal",4)
    with b.at(BOX):
        for x in (-.132,.132):
            for z in (-.069,.069):
                b.box([x,.009,z],[.041,.018,.035],"201c1b")
        b.lathe([0,0,0],[(.012,.151,.086),(.023,.165,.101),(.046,.165,.101),
                 (.06,.157,.094),(.217,.15,.052,0,-.029),(.234,.142,.047,0,-.032),(.234,0,0)],
                 "263c3b","metal",32,.26,power=.17,spec=34)
        with b.at(PANEL,METER):
            b.box([0,0,-.021],[.318,.2,.041],"654932","metal",3)
            b.box([0,0,.001],[.309,.19,.007],"1c2e30","metal",3)
            for x in (-.144,.144):
                for y in (-.084,.084):
                    disc(b,x,y,.005,.005,.004,"b9ab82")
                    b.box([x,y,.009],[.007,.001,.001],"403332",rot=rz(28))
            for x in [-.068,.068]:
                disc(b,x,-.039,.005,.052,.009,"b38950")
                disc(b,x,-.039,.014,.047,.003,"141b20")
            b.box([0,.054,.005],[.221,.074,.012],"b9a16c","metal",3)
            b.box([0,.054,.012],[.211,.067,.006],"292322","metal",3)
            for x in [-.13,.13]:
                disc(b,x,.048,.006,.014,.012,"7c735b")
                disc(b,x,.048,.018,.011,.018,"221a17")
                b.box([x,.052,.037],[.002,.012,.001],"e9cda0",rot=rz(16))
            disc(b,0,-.067,.006,.012,.016,"aa8a5e")
            disc(b,0,-.067,.022,.009,.01,"18181a")


def meter(b,f):
    off=when("moment.free")
    live=f<off
    colour="ffe8a7" if live else "474842"
    answer=0
    angle=0 if live else 48
    for cue,result in [("fact",1),("like",-1),("bargain",-1),("yes",1),("seen",1)]:
        t=f-when("line."+cue+".end")-3
        if live and -3<=t<26:
            angle=result*(42*ease((t+3)/4)-7*ease((t-1)/4))*(1-ease((t-12)/12))
            if 0<=t<21:
                answer=result
    with b.at(BOX+PANEL,METER):
        b.box([0,.054,.016],[.2,.056,.006],colour,"paper",5,spec=33)
        for j in range(-8,9):
            a=j*6
            y=.011+.064*cos(a*pi/180)
            b.box([.116*sin(a*pi/180),y,.02],[.0021,.013 if j%2==0 else .007,.001],
                  "713122" if j>4 else "2f322e",rot=rz(-a))
        with b.at([0,.024,.022],rz(angle)):
            b.box([0,.033,0],[.004,.066,.002],"9e321f" if live else "241e1c")
        for j in (1,-1):
            x=-j*.068
            c=("28ec89" if j==1 else "ff3022") if answer==j else ("203934" if j==1 else "422522")
            disc(b,x,-.039,.017,.043,.003,c,33)
            ink=("fff6c4" if answer==j else ("436056" if j==1 else "673731"))
            segments=[(-.021,-.021,.021,.021),(-.021,.021,.021,-.021)] if j==-1 else [(-.027,-.001,-.008,-.021),(-.012,-.021,.026,.023)]
            for a,h,d,e in segments:
                b.box([x+(a+d)/2,-.039+(h+e)/2,.022],[np.hypot(d-a,e-h)+.004,.013,.003],ink,"grain",1,
                      spec=33,rot=rz(np.degrees(np.arctan2(e-h,d-a))))

def ramp(f,ref,a,b):
    return ease((f-when(ref)-a)/(b-a))


def offered(f):
    return ramp(f,"line.favor.start",5,36)


def wrist(f):
    return mix(A([-.157,.816,.237]),A([-.084,.87,.253]),offered(f))


def cuff(f):
    t=f-when("moment.free")
    lift=ease((t+3)/11)
    withdraw=ease((t-4)/18)
    drop=ease((t-16)/16)
    return wrist(f)+[-.015+.213*withdraw,.141*lift-.206*drop,.012+.013*withdraw]


def lead(b,f):
    """A spring cuff with a split on the underside. Same brass clip that trips the relay."""
    t=f-when("moment.free")
    open_=ease((t+8)/7)*(1-ease((t-9)/8))
    anchor=cuff(f)
    with b.at(anchor):
        for i in (-1,1):
            with b.at([0,.038,0],rx(-i*open_*41)):
                path=[[0,.05*cos(a)-.038,i*.054*sin(a)] for a in np.linspace(0,2.82,19)]
                b.tube(path,.011,"36271e","elm",7,ref=[1,0,0])
                for x in [-.023,0,.023]:
                    b.tube(A(path)+[x,0,0],.014,"683725","elm",8,ref=[1,0,0])
                for x in [-.028,.028]:
                    b.tube(A(path)*[1,1.19,1.19]+[x,.008,0],.0045,"ca965a","metal",6,ref=[1,0,0])
        b.box([0,.056,0],[.074,.025,.059],"b8864c","metal",6)
        b.box([0,.074,0],[.05,.018,.04],"343636","metal",5)
        b.box([0,.084,0],[.029,.006,.031],"bd4927","grain",6)
    start=BOX+PANEL+METER@[0,-.067,.032]
    end=anchor+[0,.052,-.031]
    pts=[]
    for u in np.linspace(0,1,23):
        v=1-u
        pts.append(v**3*start+3*u*v*v*A([-.007,.766,.115])+3*u*u*v*(end+[-.09,-.08,-.14])+u**3*end)
    b.tube(pts,.007,"14161c","grain",8,ref=[1,0,0])
    b.tube([pts[0],pts[2]],.009,"987247","metal",10,ref=[1,0,0])


def slide(f):
    return ramp(f,"line.paper.start",4,27)


def pad(f):
    return A([.153-.336*slide(f),Y,.447])


def cover(f):
    return ramp(f,"line.case.start",-19,5)*(1-ramp(f,"line.enough.start",-28,-7))


def stationery(b,f):
    with b.at(pad(f)):
        b.box([0,.008,0],[.18,.016,.151],"eee2bf","grain",5)
        for j in range(-3,4):
            b.box([.019*j,.0163,0],[.0009,.0003,.145],"9ca99c")
        b.box([-.078,.014,0],[.027,.012,.155],"395156","cloth",6)
        b.tube([[-.049,.022,.06],[.076,.022,.06]],.005,"eeb339","grain",6)
        b.tube([[-.062,.022,.06],[-.049,.022,.06]],[.001,.005],"cf9e72",sides=6)
        b.tube([[-.064,.022,.06],[-.06,.022,.06]],.0017,"292122")
        b.tube([[.066,.022,.06],[.076,.022,.06]],.0054,"ba6c62")
        b.tube([[.057,.022,.06],[.066,.022,.06]],.0056,"858074","metal",8)
    with b.at([.204,Y,-.404]):
        b.box([0,.005,.09],[.268,.01,.18],"9e6137","elm",5)
        b.box([0,.014,.09],[.244,.01,.164],"ebdfc3","grain",5)
        for i in range(10):
            b.box([-.077+.015*i,.0195,.09],[.003,.0005,.103+.028*sin(i*17)],"73614b")
        b.box([-.083,.0195,.09],[.027,.001,.12],"ad4732")
        with b.at([0,.021,0],rx(-177*cover(f))):
            b.box([0,0,.09],[.268,.004,.18],"b88345","grain",5)
            b.box([.061,0,.186],[.085,.004,.016],"b88345","grain",5)
            b.box([-.066,.0025,.09],[.031,.001,.113],"893522","grain",6)
            for i in (-1,1):
                b.box([-.066+i*.011,.0032,.09],[.0015,.0004,.105],"e0aa61")


def pose(k,f):
    p=business.pose(k,f)
    down=[0,-1,0]
    far=[0,-.6,-1]
    near=[0,-.68,1]
    if k=="M":
        left=hands.spec([-.271,.805,-.29],far,[1,-.15,.09],down,"rest")
        right=hands.spec(wrist(f),near,[1,-.06,-.09],[0,-1,-.21],"rest")
        back=ramp(f,"moment.free",3,20)
        rest=hands.spec([-.204,.823,.227],near,[1,.01,-.3],[0,-.9,-.42],"loose")
        right=hands.blend(right,(back,rest,[0,.014,.016]))
        # Swear on the newly bare wrist. Keep four fingers straight.
        raise_=ramp(f,"line.oath.start",-19,0)
        oath=hands.spec([-.276,1.173,.24],near,[.035,1,.016],[.89,-.02,.51],"flat")
        right=hands.blend(right,(raise_,oath,[.062,.012,.041]))
    else:
        right=hands.spec([.313,.825,-.177],far,[-.63,-.16,-.77],down,"rest")
        left=hands.spec([.287,.812,.248],near,[-1,-.14,.23],down,"rest")
        half=ramp(f,"line.bargain.end",6,21)*(1-ramp(f,"line.bargain.end",23,37))
        smooth=ramp(f,"line.enough.end",-10,7)*(1-ramp(f,"line.enough.end",26,41))
        sweep=ramp(f,"line.enough.end",6,24)
        comb=p["H"]+p["R"]["head"]@A([.009+.045*sweep,-.055,.128-.032*sweep])
        tip=hands.touching("L",comb+[0,-.029*half,.019*half],near,[-.43,.88,-.27],
                           [.89,0,-.38],"two","two")
        left=hands.blend(left,(half+smooth,tip,[-.068,0,.036]))
        shove=ramp(f,"line.paper.start",-9,4)*(1-ramp(f,"line.paper.start",27,42))
        push=hands.touching("L",pad(f)+[.058,.025,-.012],near,[-.95,-.23,.18],down,"flat","fingers")
        left=hands.blend(left,(shove,push,[0,.067,.018]))
        take=ramp(f,"moment.free",-22,-6)*(1-ramp(f,"moment.free",32,43))
        pull=hands.touching("L",cuff(f)+[.009,.057,0],near,[-1,-.20,-.11],down,"cup","fingers")
        left=hands.blend(left,(take,pull,[.012,.073,.035]))
        grip=ramp(f,"line.case.start",-33,-19)*(1-ramp(f,"line.case.start",5,18))
        shut=ramp(f,"line.enough.start",-42,-29)*(1-ramp(f,"line.enough.start",-7,5))
        corner=A([.277,Y+.021,-.404])+rx(-177*cover(f))@A([0,.009,.166])
        file=hands.touching("R",corner,far,[-.28,-.21,-1],down,"cup","fingers")
        right=hands.blend(right,(grip+shut,file,[.018,.05,0]))
    return hands.repose(p,{"L":left,"R":right})


def stage(width,samples):
    global scope, walls
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,
                    episode=PEOPLE.read_text()+PAINT,once=samples==4)
    men.upload(scope)
    walls={"draws":scope.upload(room().pack()),"uniforms":{"cabin":0}}
    return scope


def prepare(f,batch_type=Mesh):
    layers=[]
    for k in play.cut[f]["visible"]:
        p,b=play.person(k,f,batch_type)
        layers.append(dict(mesh=b.pack(),bind=play.cast[k].bind,
                     uniforms={"cabin":2,"artist":"MG".index(k),"anchor":p["S"],
                               "speech":float(p["talk"])}))
    b=batch_type()
    meter(b,f)
    lead(b,f)
    stationery(b,f)
    layers.append(dict(mesh=b.pack(),uniforms={"cabin":0}))
    return layers


def draw(f,layers,*,readback=None):
    return scope.render([walls,*layers],play.lenses[f],readback=readback)
