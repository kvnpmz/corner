"""The double take belongs to the cloth. All times in this file start at the exterior."""
import numpy as np
from model import Mesh,rx,ry,rz
from directions import when
from ensemble import hands
from motion import ease,keys
from pink_coupe import Controls,fittings
from pink_coupe.cabin import HUB,RADIUS
import play

def t(f):return f-when("moment.car")

def travel(f):
    u=max(0,t(f)-194)
    return .00435*u*u

def coupe(f):
    if play.cut[f]["set"]!="street":return None
    d=travel(f)
    return dict(pos=[0,0,d],controls=Controls(travel=d,door_left=48*(1-ease(t(f),5,26))),
                glass=False if 27<=t(f)<194 else .78)

def cloth(m,width=.121,length=.184):
    # A folded bar towel with the Vesuvio's broad red band between two fine woven lines.
    with m.at([0,0,0]):
        m.box([0,0,0],[width,length,.012],"fff4dc","cloth",6)
        for s in [-1,1]:
            for x,w in [(-.027,.004),(0,.032),(.027,.004)]:
                m.box([x,0,s*.0061],[w,length,.001],"d11725","cloth",7,spec=-1)
        for s in [-1,1]:
            m.box([0,s*length*.48,.0],[width,.005,.014],"efd8be","grain")
    for x in [-1,1]:
        m.tube([[x*width*.474,-length*.5,0],[x*width*.52,0,.01],[x*width*.47,length*.5,0]],.008,"fff4dc","cloth",6)

def rim(angle):
    return HUB+rx(23)@rz(angle)@[RADIUS,0,0]

def folded(m,u):
    # Ease the creases flat when the fabric is pressed to the wheel or dial.
    free=1.-.58*ease(u,61,73)*(1-ease(u,96,110))-.67*ease(u,149,165)*(1-ease(u,181,194))
    xs=[-.055,-.046,-.037,-.029,-.025,-.016,-.008,0,.008,.016,.025,.029,.037,.046,.055]
    ys=np.linspace(-.071,.071,11)
    points=[]
    uv=[]
    def node(i,j,s):
        return i+len(xs)*(j+len(ys)*s)
    for side in (-1,1):
        for y in ys:
            for x in xs:
                a,b=x/.055,y/.071
                crease=np.sin(a*6+b*1.5)*.006+np.cos(a*12-b)*.002
                corner=a*a*b*b
                bend=free*(crease*(.68+.35*b)+.005*a*b-.017*corner)
                points.append([x+.006*b*b+.002*np.sin(4*b+2*a),y-.004*a*b+.003*np.sin(a*6+.3*b),side*.005+bend])
                uv.append([x*7,y*7])
    rows=len(ys)-1
    faces=[[],[]]
    for i in range(len(xs)-1):
        strip=faces[int(i in (3,5,6,7,8,10))]
        for s in range(2):
            for j in range(rows):
                q=[node(i,j,s),node(i+1,j,s),node(i+1,j+1,s),node(i,j+1,s)]
                strip.append(q if s else q[::-1])
        for j in [0,rows]:
            q=[node(i,j,0),node(i+1,j,0),node(i+1,j,1),node(i,j,1)]
            strip.append(q[::-1] if j else q)
    for i in [0,len(xs)-1]:
        for j in range(rows):
            q=[node(i,j,0),node(i,j,1),node(i,j+1,1),node(i,j+1,0)]
            faces[0].append(q[::-1] if i else q)
    for q,c in zip(faces,["fff4dc","d11725"]):
        m.mesh(points,q,uv,c,"cloth",.54,spec=-1)

def wipe(u):
    if u<124:
        angle=keys(u,[(54,158),(73,132),(87,57),(99,105),(111,127)])[0]
        ctr=rim(angle)+[0,.009,-.015]
        w=ease(u,52,72)*(1-ease(u,98,118))
        R=ry(6*(1-ease(u,51,66)))@rx(5+18*w)@rz(-19*(1-w)+(angle-87)*w)
        return (1-w)*np.array([.272,.782,.049])+w*ctr,R
    dx,dy,dz=keys(u,[(136,.180,-.121,-.145),(152,.112,-.061,-.095),(166,-.008,.003,-.014),(172,.018,-.004,-.013),(179,-.011,.004,-.012),(196,.152,-.112,-.108)])
    return np.array([.088+dx,.744+dy,.406+dz]),rz(-28+13*ease(u,165,179))

def arm(k,p,u):
    driver=k=="G"
    fittings.in_car(p,driver=driver)
    if not driver:
        down=hands.spec([-.226,.645,-.012],[.38,-1,-.1],[0,0,1],[0,-1,0],"lap")
        switch=hands.touching("L",[.088,.744,.405],[-.28,-1,-.67],[.84,-.13,1],[-.18,-1,.05],"point","index")
        press=ease(u,118,138)*(1-ease(u,141,154))
        hands.repose(p,{"L":hands.blend(down,(press,switch,[-.043,.036,0]))})
    else:
        normal=rx(23)@[np.cos(.22),np.sin(.22),0]
        take=hands.spec(p["P"]["wrist.L"],[.39,-1,-.39],[0,.29,1],-normal,"wheel")
        lower=hands.spec(keys(u,[(26,.459,.865,.097),(49,.526,.554,.014),(83,.54,.68,.087)]),[.6,-1,-.3],[0,.5,1],[-1,0,.12],"hold")
        left=hands.blend(lower,(ease(u,93,111),take,[.087,-.035,-.02]))
        pt,R=wipe(u)
        right=hands.touching("R",pt+R@[.011,-.061-.033*ease(u,127,149),-.044+.013*ease(u,55,68)],[-.9,-1,-.78],
                             R@[-.18,1,-.03],R@[.12,.05,1],"slab","palm")
        hands.repose(p,{"R":right,"L":left})
    return p

def people(k,f):
    from directions import COLUMNS
    c=dict(zip(COLUMNS,play.row(k,f)))
    u=t(f)
    x=.37 if k=="G" else -.37
    c.update(x=x,y=.378,z=-.239,hips=0,seat=1,bx=-10,by=0,bz=0,
             lx=x+.2,rx=x-.2,ly=.74,ry=.74,lz=.13,rz=.13)
    if k=="G":
        c.update(pitch=keys(u,[(26,20),(48,23),(61,12),(141,9),(152,18)])[0],
                 yaw=keys(u,[(36,7),(61,-7),(134,-7),(148,-30)])[0],gazeX=-4,gazeY=-8)
    else:c.update(pitch=8,yaw=12,gazeX=3,gazeY=-6)
    return arm(k,hands.body(c,f),u)

def props(m,f):
    u=t(f)
    if not 26<=u<194:return
    from staging import phone
    if u<51:
        with m.at(keys(u,[(26,.451,.906,.123),(49,.536,.526,.024)]),ry(-33)@rx(-11)):phone(m,True)
    with m.at(*wipe(u)):folded(m,u)
    if u>=138:
        m.box([0,.746,.416],[.126,.042,.003],"fbc766","flat",spec=-1)
        for k in range(-8,9):
            m.box([.007*k,.756,.414],[.001,.006+.004*(k%4==0),.002],"54232b","flat",spec=-1)
        m.box([.023,.746,.412],[.0025,.041,.002],"e12419","flat",spec=-1)
