"""Shared attic. A single sloping plaster roof on old rafters above the partners."""
from math import sin, cos, pi
from functools import lru_cache
import numpy as np
from model import A, Mesh, rz, ry, rx, mix, col
from blocking import TOP, HOLE, e


def street(m):
    rng=np.random.default_rng(35)
    for row,z in enumerate([4.7,7.2]):
        for j in range(-9,10):
            x=j*.69+row*.22
            h=rng.uniform(.92,1.32)+row*.28
            c=rng.choice(["d38957","ebc290","e3a777","b9704e","cead85"])
            m.box([x,h-.72,z],[.68,1.44,.67],c,"plaster",spec=-53)
            roof=rng.choice(["75443d","854731","495364","5d4a4a"])
            m.quad([[x-.374,h,z-.39],[x+.374,h,z-.39],[x+.24,h+.185,z],[x-.24,h+.185,z]],roof,"elm",spec=-53)
            m.box([x,h+.184,z],[.52,.023,.061],"a77967","elm",spec=-53)
            m.box([x+.149,h+.18,z-.15],[.077,.27,.08],"a05846","plaster",spec=-53)
            m.box([x+.149,h+.316,z-.15],[.097,.027,.102],"d4aa85","elm",spec=-53)
            for u in [-.22,0,.22]:
                for v in [-.197,-.524,-.851]:
                    m.box([x+u,h+v,z-.341],[.119,.222,.031],"efcc96","elm",spec=-53)
                    m.box([x+u,h+v,z-.359],[.087,.188,.012],"393e4f","grain",spec=-53)
                    m.box([x+u,h+v+.018,z-.369],[.095,.011,.01],"af957e","grain",spec=-53)
    m.box([0,2,9.2],[23,14,.08],"8eb9dc","plaster",spec=-54)


def office():
    m=Mesh()
    def box(x,y,z,a,b,d,c,tex="elm",n=-50,rot=None):
        m.box([x,y,z],[a,b,d],c,tex,1.6,n,rot=rot)
    box(0,-.043,0,5,.086,5,"947056")
    box(0,1.5,-2.3,5,3.1,.14,"a88c68","plaster")
    box(-2.45,1.7,0,.1,3.5,5,"beb69b","plaster")
    # A second window under the eaves, right behind the shared desk in profile.
    box(2.03,.505,0,.14,1.01,5,"87a198","plaster")
    for z in [-1.704,1.704]:
        box(2.03,1.37,z,.14,.802,1.48,"87a198","plaster")
    with m.at([0,-.029,0],ry(90)):
        street(m)
    for z in [-.974,-.333,.333,.974]:
        box(1.985,1.367,z,.17,.715,.058,"634332")
        box(1.894,1.373,z-.013,.014,.715,.012,"c09063")
    for y in [1.034,1.535,1.688]:
        box(1.983,y,0,.166,.046,2.03,"593827")
    box(1.942,1.018,0,.289,.064,2.18,"aa7348")
    for i in range(3):
        box(1.872,1.687-i*.051,0,.076,.025,2.058,"965c42","elm",-50,rx(0))
    for z in [-.789,.774]:
        m.tube([[1.847,1.718,z],[1.847,1.557,z]],.004,"e4ceab","grain",5,spec=-50)

    for z in (-2.2,2.15):
        box(0,.46,z,5,.91,.15,"3a6464")
        box(0,.916,z,5,.073,.196,"553a30")
    for x in [-1.89,1.89]:
        box(x,1.76,2.24,1.29,2.18,.16,"bcaa88","plaster")
    box(0,2.74,2.24,3.24,1.17,.16,"ceb28c","plaster")
    for x in [-1.25,-.418,.418,1.25]:
        box(x,1.51,2.15,.061,1.38,.18,"5c372a")
        box(x-.016,1.51,2.05,.01,1.38,.013,"c19057")
    for y in [.895,1.735,2.145]:
        box(0,y,2.142,2.5,.05,.167,"563729")
    box(0,.916,2.05,2.76,.065,.34,"b27c4f")
    street(m)
    # Pitched roof, projecting joists and the last strip of daylight at the eaves.
    m.quad([[x,2.48-.36*x,z] for x,z in [(-2.51,-2.4),(2.14,-2.4),(2.14,2.48),(-2.51,2.48)]],
           "ccad86","plaster",(5,4),spec=-51)
    for z in [-2.1,-1.13,.19,1.39,2.14]:
        box(0,2.409,z,5.5,.139,.119,"6f4830","elm",-50,rz(-19.8))
        box(.037,2.329,z,5.42,.019,.137,"976338","elm",-50,rz(-19.8))
    for z in [-1.81,-1.08,-.35,.38,1.11,1.84]:
        box(1.9,1.65,z,.23,.51,.076,"4b392c")
    box(1.89,1.719,0,.235,.082,4.4,"433126")
    for x in [-1.33,-.58,.91]:
        box(x,1.52,-2.112,.63,1.02,.22,"67473b")
        for j in range(4):
            box(x,1.152+.24*j,-1.982,.58,.209,.062,"48605b")
            box(x,1.17+.24*j,-1.947,.131,.073,.013,"b48a42","metal")
            box(x,1.17+.24*j,-1.933,.104,.042,.012,"ebd5a1")
            box(x,1.104+.24*j,-1.924,.154,.021,.05,"9a7b52","metal")
    box(0,TOP-.048,0,1.7,.096,.76,"8b4a30","elm",-55)
    box(0,.674,0,1.73,.029,.79,"4e322a")
    for x in [-.672,.672]:
        box(x,.34,0,.314,.68,.669,"603d34")
    # A battered brass reading lamp, blotter, pencils and two rings left by the coffee.
    with m.at([.567,TOP,.147],ry(23)):
        m.lathe([0,0,0],[(0,.092),(.011,.096),(.025,.081),(.031,.04),(.057,.018),
                  (.23,.012),(.247,.027),(.26,.019)],"ab7034","metal",16,.47,-50)
        m.tube([[-.116,.313,0],[-.116,.248,0],[.116,.248,0],[.116,.313,0]],.009,"b58d4e","metal",6,spec=-50)
        with m.at([0,.317,0],rz(90)):
            m.lathe([0,0,0],[(-.111,.027),(-.099,.065),(-.08,.074),(.08,.074),(.099,.065),(.111,.027)],
                    "207061","grain",12,.52,-50)
        box(0,.288,0,.194,.028,.147,"345a4b")
        box(0,.272,0,.197,.008,.149,"bd9a62")
        m.tube([[.064,.283,.022],[.064,.141,.022]],.002,"a88551","metal",5,spec=-50)
        m.ball([.064,.139,.022],.007,"a88551","metal",6,spec=-50)
    with m.at([.4,TOP,-.195],ry(13)):
        for j in range(3):
            box(.002*j,.007+j*.013,.002*j,.22,.013,.217,["734633","e2bc82","2d5754"][j])
        m.lathe([.171,0,.032],[(0,.045),(.109,.045),(.109,.04),(.024,.04)],"986b54","elm",11,.44,-50)
        for i,c in enumerate(["daa656","18374a","c35035","936635"]):
            a=i*1.65
            x,z=.171+.054*cos(a),.032+.056*sin(a)
            m.tube([[.171,.031,.032],[x,.193-i*.012,z]],.006,c,"elm",6,spec=-50)
            m.tube([[x,.193-i*.012,z],[x+.004*cos(a),.213-i*.012,z+.004*sin(a)]],[.006,.001],"dbb578","elm",6,spec=-50)
    box(0,.42,.69,.51,.084,.48,"473333")
    box(0,.75,.897,.508,.61,.07,"634635")
    return m


@lru_cache(None)
def fragments():
    rng=np.random.default_rng(120)
    n=345
    target=rng.normal(size=(n,3))*[.248,0,.231]+[0,TOP+.005,.49]
    target[:112,2]=rng.uniform(-.34,.32,112)
    target[112:,1]=1.445
    small=rng.uniform(.0021,.014,n)**1.08
    return target,small,rng.uniform(.04,.29,n),rng.uniform(0,6.28,n)


def stones(m,xyz,sizes,angles,tag=-56):
    if len(xyz)==0:return
    u=A([np.cos(angles),.29*np.sin(angles*3),np.sin(angles)]).T
    w=A([-u[:,2],.12*np.cos(angles*3),u[:,0]]).T
    q=A([-u-w,1.24*u-w,w+.43*u,-.88*u+.57*w,np.tile([0,1.,0],(len(u),1))]).transpose(1,0,2)
    pts=(xyz[:,None]+sizes[:,None,None]*q).reshape(-1,3)
    faces=(np.arange(len(u))[:,None,None]*5+A([[0,1,4],[1,2,4],[2,3,4],[3,0,4],[2,1,0],[0,3,2]])).reshape(-1,3)
    m.mesh(pts,faces,np.tile([[0,0],[1,0],[1,1],[0,1],[.4,.6]],(len(u),1)),"d5cbb4","plaster",0,tag)


def debris(m,t):
    if t<1:return
    goal,sizes,delay,spin=fragments()
    age=(t-1)/30-delay*.63
    flight=np.sqrt(2*(HOLE[1]-goal[:,1])/9.81)
    progress=np.maximum(age/flight,0)
    pts=mix(HOLE,goal,np.minimum(1,progress[:,None]))
    pts[:,1]=np.maximum(goal[:,1],HOLE[1]-4.905*age**2)
    hit=age-flight
    pts[:,1]+=np.where((hit>0)&(hit<.19),hit*(.19-hit)*5,0)
    good=(age>0)&((progress<1)|((goal[:,1]<1)&(np.abs(goal[:,0])<.8)))
    stones(m,pts[good],sizes[good],(spin+np.minimum(flight,age)*9)[good])
    if t<150:
        y,z,x=np.sin(spin*2+t*.03),np.sin(spin*11+t*.053),np.sin(spin*17+t*.067)
        k=np.clip((t-2)/24,0,1)
        mote=HOLE+np.stack([.25*k*(1-y)+x*.048,-.89*k*(1-y),.205*k*(1-y)+z*.084],axis=1)
        stones(m,mote[::4],sizes[::4]*.26,spin[::4]+t*.12,-57)


def settled(m,p,t,pack):
    if t<16:return
    rng=np.random.default_rng(21)
    # Sample the surface of each lock and both shoulders. The chips ride with the fabric.
    for name,centre,R in [("Glocks",p["H"],p["R"]["head"]),("Gfront",p["S"],p["C"])]:
        tri=pack[name][:,:3].astype(float).reshape(-1,3,3)
        samples=tri.mean(1)
        local=(samples-centre)@R
        ids=rng.choice(len(samples),min(190,len(samples)),replace=False)
        if name=="Glocks":
            ids=ids[local[ids,1]>.106]
        else:
            ids=ids[(abs(local[ids,0])>.104)&(local[ids,1]>-.024)&(abs(local[ids,2])<.093)]
        size=rng.uniform(.0021,.0084,len(samples))
        visible=rng.uniform(18,31,len(samples))<t
        ids=ids[visible[ids]]
        stones(m,samples[ids],size[ids],rng.uniform(0,6.28,len(samples))[ids])
