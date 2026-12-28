"""The free hand makes an offer. The other keeps the computer."""
import numpy as np
from model import A,ry,rz,mix
from motion import ease,pulse
from ensemble import hands,perform
import business,blocking as b

def laptop(p):
    return p["S"]+p["C"]@[.112,-.222,.225],p["C"]@ry(9)@rz(8)

def computer(m,p):
    with m.at(*laptop(p)):
        m.box([0,0,0],[.313,.229,.026],"2d243a","metal")
        m.box([0,0,.012],[.312,.225,.016],"958eaa","metal")
        m.box([0,.002,.021],[.3,.212,.003],"575369","metal")
        m.box([0,-.103,-.015],[.267,.017,.013],"151226","metal")
        for x in (-.125,-.08,.086):
            m.box([x,.115,0],[.025,.002,.012],"181421")
        with m.at([0,.018,.025],rz(45)):
            m.box([0,0,0],[.034,.034,.002],"ffc999",spec=-1)
        for i in (-1,1):
            m.ball([i*.012,.03,.025],[.014,.014,.0015],"ffc999",spec=-1)

def offer(p,f):
    a=hands.spec(p["P"]["root"]+[.093,.233,.297],[1,-1,-.33],[-.52,.32,.77],[-.46,.44,-.74],"loose")
    return hands.repose(p,{"L":hands.blend(hands.hang(p,1),(ease(f,1342,1355),a,[.082,.024,.052]))})

def greeting(p,f):
    origin,R=laptop(p)
    left=hands.touching("L",origin+R@[.061,-.061,.034],[1,-1,-.32],R@[-1,.4,.09],R@[.1,0,-1],"loose","fingers")
    u=ease(f,1216,1231)-ease(f,1245,1263)
    C=p["C"]
    wave=hands.spec(p["S"]+C@[-.276,.005,.245],[-1,-1,.05],C@[.26*np.sin((f-1231)*.51),1,.028],C@[0,.02,1],"flat")
    arm=hands.blend(hands.hang(p,-1),(u,wave,[-.048,0,.078]))
    if f>=1344:
        other=offer(business.pose("M",f),f)
        a,e=[other["P"][n+".L"] for n in ("wrist","lowerarm01")]
        touch=mix(a,e,.58)+A([-.022,.056,.035])
        join=hands.touching("R",touch,[.47,-.92,.12],[-.95,-.03,.04],[-.17,-.94,-.29],"loose","fingers")
        arm=hands.blend(arm,(ease(f,1347,1365),join,[0,.117,.101]))
    return hands.repose(p,{"L":left,"R":arm})

def passenger(f):
    t=ease(f,1430,1459)
    duck=np.sin(t*np.pi)
    x=-1.182+.812*t
    row=perform.row(x=x,y=.806-.428*t,z=-.239,seat=1,bx=19+29*duck-32*t,
                    hips=-72*(1-t),by=-62*(1-t),yaw=-59+68*t,roll=9,smile=.42,
                    pitch=8+27*duck-8*t,rx=x-.21,ry=.745,rz=.076,lx=x+.17,ly=.73,lz=.089)
    p=hands.body(dict(zip(perform.COLUMNS,row)),f)
    from model import rx
    return hands.repose(p,ankles={side:([-.37+.125*s,.295,.38+.18*t],ry(-11),rx(-90)) for s,side in hands.SIDES})

def hold(p,f):
    handle=A([-.916,.775,.722])+ry(b.door(f))@[.209,.475,-1.155]
    a=hands.touching("R",handle+[0,.023,0],[-.1,-1,-.45],[.08,-.22,1],[0,-1,-.33],"loose","fingers")
    return hands.repose(p,{"R":hands.blend(a,(ease(f,1467,1479),hands.hang(p,-1),[0,.043,0]))})

def strap(m,p,d):
    path=[A([-.158,.45,d-.066]),*[p["S"]+p["C"]@q for q in
        [[.115,-.333,.139],[.023,-.19,.201],[-.075,-.058,.188],[-.129,.017,.145],[-.152,.062,.057]]],
        A([-.533,1.035,d-.274]),A([-.739,1.045,d-.449])]
    v=A([.023,.015,0])
    for x,y in zip(path,path[1:]):
        m.quad([x-v,x+v,y+v,y-v],"1f1a30","cloth",spec=8)

def private(p,f):
    mouse=hands.touching("R",[.006,.807,.47],[-.45,-1,-.41],[-.32,-.35,1],[0,-1,0],"point","index")
    tap=max(pulse(f,t,1.51) for t in b.KEYS)
    press=hands.touching("R",[.24+.078*np.sin(.188*(f-1700)),.805-.019*tap,.457],[-.41,-1,-.44],[.04,-.29,1],[0,-1,0],"type","index")
    arm=hands.blend(mouse,(ease(f,1688,1703),press,[0,.065,0]))
    shield=hands.spec([.553,.863,.412],[.74,-1,-.26],[.1,.78,.64],[-1,0,.15],"pinch")
    return hands.repose(p,{"R":arm,"L":shield})
