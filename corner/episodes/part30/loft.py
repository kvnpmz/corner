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
    box(2.03,.91,0,.14,1.82,5,"87a198","plaster")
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


def settled(m,p,t):
    if t<16:return
    rng=np.random.default_rng(21)
    for centre,R,width,h,depth in [(p["H"],p["R"]["head"],.101,.168,.08),(p["S"],p["C"],.233,.057,.08)]:
        x=rng.uniform(-width,width,74)
        z=rng.uniform(-depth,depth,74)
        y=h-.026*(x/width)**2-.022*(z/depth)**2
        good=(rng.uniform(17,31,74)<t)&(np.abs(x)>.103 if width>.15 else (x/width)**2+(z/depth)**2<1)
        pts=centre+np.stack([x,y,z],axis=1)@R.T
        stones(m,pts[good],rng.uniform(.003,.012,74)[good],x[good]*54)
