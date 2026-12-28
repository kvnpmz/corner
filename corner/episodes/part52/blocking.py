"""Pose the pair from a shared handoff point in world space."""
from model import rx,ry,rz,A
from motion import ease as e, pulse as bump, mix, keys
from ensemble import perform, hands
from directions import when, COLUMNS
import marv_pistol

def inputs():return marv_pistol.inputs()
import numpy as np
from math import sin, cos, pi

CLASP=A([-.068,.015,-.049])
FWD=[.04,.18,1]
PALM=[1,-.19,-.04]

def phase(f):
    return f-1243

def moveover(f):
    return .23*e(f,914,963)+.72*e(f,963,1019)+.049*e(f,1020,1043)

def positions(f):
    t=phase(f)
    side=moveover(f)
    drift=sin(f*.068)*.013*(1-e(t,-6,6))
    stand=e(t,1,31)
    swing=e(t,23,46)
    clear=e(t,24,40)
    drop=e(t,41,50)
    # M's pelvis, and the two rotations which get him to his feet.
    m=A([side+.15*stand,.197+.763*stand,-.56-.056*(1-e(t,0,12))+.268*stand-.36*e(t,27,45)])
    fold=79*(1-e(t,0,21))
    chest=71*(1-e(t,10,33))
    # The load leads. Let the legs lag the rising shoulder.
    hand=A([side-.225+.116*stand-.13*swing,-.052+1.906*e(t,0,34)-.37*drop,.353+drift+.034*stand-.88*swing])
    g=hand+A([.24-.65*e(t,17,34),-1.00+.097*e(t,12,22)+.203*e(t,23,37)+.176*drop,.026-.071*e(t,15,29)+.095*swing])
    yaw=-139+158*e(t,17,35)
    if f<37:
        fall=min(1,max(0,(f-5)/23))
        lift=1.996*(1-fall**1.79)+.044*bump(f,32,2.6)
        g=g+A([.24*(1-e(f,17,27)),lift,-.764*(1-e(f,-5,12))+.147*(1-e(f,20,28))])
        m[2]-=.42*(1-e(f,10,26))
        hand[1]+=.232*(1-e(f,23,28))+.044*bump(f,32,2.6)
    return m,fold,chest,hand,g,yaw

def base(actor,f,events,speech):
    t=phase(f)
    m,fold,chest,hand,g,yaw=positions(f)
    if f>=1300:return upstairs(actor,f)
    def beat(a,b,span=9):
        return e(f,a,a+span)-e(f,b,b+span)
    if actor=='M':
        time=beat(128,166,12)+beat(266,319,13)+beat(1143,1188,11)
        car=beat(872,943,12)
        cheek=beat(793,870,15)
        doubt=beat(766,839,8)
        soft=beat(444,489,12)
        down=beat(572,608,9)
        blink=sum(bump(f,j,2.23) for j in [28,158,247,354,464,601,745,818,886,1063,1144,1216])
        return dict(x=m[0],y=m[1],z=m[2],bx=chest,
            pitch=49-42*e(t,18,45)-30*time+17*car+6*cheek-8*down+1.1*sin(f*.09)+3*bump(f,1138,4)-34*(1-e(f,11,28)),
            yaw=-13-48*e(t,23,49)+45*time-5*car+9*cheek-8*down+1.3*cos(f*.083),
            roll=-6*cheek+3*doubt+4*beat(707,742),blink=blink,
            brow=.12+.7*doubt+.49*car+.27*soft-.61*beat(1193,1237)+.19*cos(f*.046),
            smile=.28*soft+.36*beat(1031,1091)-.44*beat(1197,1241),
            gazeX=-4+17*(beat(124,162)+beat(261,314)+beat(1139,1185)),
            gazeY=-11*(1-e(t,10,46))+15*time-4*car)
    see=beat(509,573,11)+beat(163,211,10)
    land=beat(848,899,9)
    blink=sum(bump(f,j,2.32) for j in [27,131,225,361,484,520,661,781,865,1091])
    breath=beat(470,509,12)
    return dict(x=g[0],y=g[1],z=g[2],hips=yaw,by=yaw,
        pitch=-44+46*e(t,0,44)-5*see+16*breath+62*land+19*(1-e(f,4,29))+3*sin(f*.059)+6*bump(f,612,5),
        yaw=-106+186*e(t,20,54)+16*see-11*land-6*beat(655,697)+2*sin(f*.049),
        blink=blink+e(t,-10,-5)-e(t,51,56),
        roll=-6*beat(373,450)+7*beat(736,791)+2*cos(f*.056),
        brow=.37+.68*beat(371,432)+.64*beat(506,559)+.89*beat(600,641)-.8*beat(762,828)-.38*breath+.47*beat(1092,1134),
        smile=-.63*beat(356,442)+.22*breath-.64*beat(1040,1141),
        gazeX=-8+16*(beat(502,567)+beat(160,206))+6*e(t,0,43),gazeY=10-18*see-23*land-10*e(t,0,49))

def elbow(p,arm):
    # The elbow rests on the stone. Swing about the shoulder-to-wrist
    # axis to meet it, letting the elbow lift when he checks the clock.
    from model import norm,Y
    sh=p['P']['upperarm01.L']
    w=arm['wrist']
    a,b=.267,.272
    n=norm(w-sh)
    L=np.linalg.norm(w-sh)
    x=(a*a-b*b+L*L)/(2*L)
    r=np.sqrt(max(.00001,a*a-x*x))
    up=norm(Y-(n@Y)*n)
    out=np.cross(up,n)
    u=np.clip((.078-sh[1]-n[1]*x)/(r*up[1]+.00001),-.995,.995)
    arm['guide']=up*u+out*np.sqrt(1-u*u)
    return arm

def pose(k,f):
    import play
    t=phase(f)
    m,fold,chest,hand,g,yaw=positions(f)
    row=play.row(k,f)
    if f>=1300:return on_roof(k,f,perform.pose(row,f))
    if k=='M':
        # Rotate the local prone rig, leaving the arms free for contact IK.
        for axis in ['bx','pitch']:
            row[COLUMNS.index(axis)]-=fold
        p=perform.pose(row,f)
        R=rx(fold)
        p['P']={name:m+R@(val-m) for name,val in p['P'].items()}
        p['R']={name:R@val for name,val in p['R'].items()}
        for key in ['S','H']:p[key]=m+R@(p[key]-m)
        p['C']=R@p['C']
        grip=hands.spec(hand+CLASP,[-.75,-.2,.2],FWD,PALM,'cup')
        if f<29:
            grip=hands.blend(grip,(1-e(f,23,28),hands.spec(hand+[-.11,.021,-.117],[-.7,.2,.1],[.23,-.5,1],[1,.35,.1],'flat')))
        face=p['R']['head']
        chin=p['P']['head']+face@[.083,-.101,.064]
        rest=hands.touching('L',chin,[1.21,-.67,-.47],face@[.04,.78,.62],face@[-1,.26,-.13],'cup','palm')
        rest=elbow(p,rest)
        brace=hands.spec([moveover(f)+.37,.038,-.176],[1.4,-.22,-.76],[-.083,-.115,1],[0,-1,-.12],'flat')
        left=hands.blend(rest,(e(t,-10,1),brace,[.054,.031,.058]))
        left=hands.blend(left,(e(t,8,23),hands.spec(m+[.275,.024,.035],[.61,-.8,-.51],[.16,-1,.24],[-1,0,0],'loose'),[.098,.056,.045]))
        arms={'R':grip,'L':left}
        ankles={}
        for a,s in [('R',-1),('L',1)]:
            step=e(t,4+s*5,19+s*6)
            back=e(t,30+s*5,42+s*5)
            start=A([moveover(f)+s*.148,.23,-1.496]) if t>0 else m+[s*.148,.23-m[1],-.88]
            at=A([moveover(f)+.15+s*.157,.092,-.247-.348*back])
            ankle=mix(start,at,step)+[s*.117*sin(pi*step),.067*sin(pi*step)+.069*sin(pi*back),0]
            pole=ry(s*(28+44*sin(pi*step))*(1-step**5))@rx(14*(1-step))
            ankles[a]=(ankle,ry(10*s)@rx(63*(1-step)),pole)
    else:
        p=perform.pose(row,f)
        arms={'L':hands.spec(hand,ry(yaw)@[1,-.45,-.02],[0,1,.1],[.4,.15,-1],'loose'),
              'R':hands.spec(g+ry(yaw)@[-.38,.03,.18],ry(yaw)@[-.9,-1,-.5],ry(yaw)@[-.24,-1,.27],ry(yaw)@[1,0,0],'rest')}
        if f<28:
            arms['L']['wrist']=g+[-.24,.66+.34*e(f,2,23),-.026]
            arms['R']['wrist']+=A([.16,.48,-.14])*(1-e(f,19,43))
            arms['R']['fwd']=mix([.17,.87,.41],arms['R']['fwd'],e(f,17,29))
        ankles={}
        for a,s in [('R',-1),('L',1)]:
            up=e(t,16,36)
            land=e(t,40,50)
            yawfoot=yaw+9*s
            ankle=g+ry(yaw)@[s*.134,-.86+.149*(up-land),-.09+.051*s+.136*land]
            ankle[2]+=.05+(.035*sin(f*.1+s)+.321*(e(f,937,1047)-e(f,1098,1214)))*(1-up)+.22*(up-land)-.05*land
            ankle[1]+=.086*s*(1-up)
            ankle[1]=mix(ankle[1],.092,land)+.033*sin(pi*land)
            if f<28:
                skid=e(f,-2+s,12+s)
                ankle=mix(A([s*.126,.092,-.343+.794*skid+.077*s]),ankle,e(f,11,26))
                ankle[1]=max(.092,ankle[1]) if f<=13 else ankle[1]
            ankles[a]=(ankle,ry(yawfoot)@rx((15+6*s)*(1-land)*e(f,10,23)),ry(yaw))
    return hands.repose(p,arms,ankles)

def camera(f,s):
    if s['camera']=='wall':
        eye=A([.002+.973*moveover(f),-1.04,-.21])
        return eye,eye+[0,-1,.533],62.
    if s['id']=='snatch':
        y=.86-1.55*e(f,10,31)
        return [-3.38,y+.74,.165],[0,y,.103],53.
    if s['id']=='order':
        x=1.149+1.13*e(f,1388,1416)
        return [x-1.08,1.537,.80],[x,1.48,-.685],34
    t=phase(f)
    # Rise with the shoes. The camera stays outside the parapet on one side.
    rise=e(t,-2,36)
    plant=e(t,24,52)
    aim=A([.87-.11*plant,-.72+1.71*rise,-.05+.249*rise-.606*plant])
    phi=.51+.64*plant
    return aim+A([4.76*cos(phi),.84-.19*rise,4.76*sin(phi)]),aim,44-2*rise-7.7*plant

BANG=1465
LOCK=A([2.726,1.287,-.722])
GRIP=A([-.163,.055,.030])
BRACE=A([-.168,-.042,-.078])
def bolt(f):
    return bump(f,1418,2.3)+bump(f,1426,2.4)+.55*bump(f,1431,2)

def leaf(f):
    return ry(94*e(f,1498,1519)-94*e(f,1631,1644))

def handle(f):
    return A([2.853,0,-1.862])+leaf(f)@[-.147,1.086-.032*bolt(f),.907]

def gun(f):
    # Pistol moves in Marv's right hand. Left hand cups the grip.
    draw=e(f,1441,1459)
    recoil=e(f,BANG,BANG+2)-e(f,BANG+2,BANG+10)
    stow=e(f,1477,1495)
    lift=draw-stow
    wrist=A([2.204,1.286,-.748])
    delta=LOCK-wrist
    bore=A(marv_pistol.MUZZLE)-GRIP
    az=np.degrees(np.arctan2(-delta[2],delta[0])+np.arcsin(bore[2]/np.linalg.norm(delta[[0,2]])))
    elev=np.degrees(np.arctan2(delta[1],(ry(az).T@delta)[0])-np.arcsin(bore[1]/np.sqrt(delta@delta-bore[2]**2)))
    R=ry(az)@rz(elev-67*(1-lift)+14*recoil)
    wrist=mix([1.753,.998,-.619],wrist,lift)-.044*recoil*R[:,0]+[0,0,.067*sin(pi*lift)]
    return wrist-R@GRIP,R

def upstairs(k,f):
    if k=='G':
        radio=e(f,1621,1657)
        question=e(f,1299,1313)
        wrist=e(f,1692,1707)
        surprise=bump(f,1312,10)
        return dict(x=.350,y=.96-.024*bump(f,1301,4),z=-.443,hips=19,
            by=19+31*question-31*radio,pitch=5-10*question+9*radio+19*wrist+4*bump(f,1347,5),
            yaw=80+17*question-63*radio+11*wrist,blink=bump(f,1333,3)+bump(f,1660,2),
            brow=.42+.91*surprise-.65*e(f,1698,1716),gazeX=11*(e(f,1386,1394)-radio)+9*wrist,gazeY=-9*wrist,
            smile=-.72*e(f,1699,1719),roll=5*bump(f,1362,18)-5*wrist)
    walk=e(f,1388,1416)
    step=e(f,1430,1444)
    go=e(f,1490,1524)
    exit=e(f,1617,1640)
    turn=e(f,1502,1528)-e(f,1614,1633)
    heading=90*walk-154*turn
    return dict(x=1.149+1.13*walk-.559*step+1.149*go+1.507*exit,y=.96-.021*abs(sin(pi*(2*walk+step+go*2+exit*2))),
       z=-.652-.28*walk-.317*go+.152*exit,hips=heading,by=heading,bx=4*walk-4*go,
       yaw=-61-17*e(f,1300,1325)+164*e(f,1391,1410)-160*(e(f,1503,1525)-e(f,1619,1635)),
       pitch=7-8*e(f,1300,1311)+24*e(f,1392,1408)-10*step-12*go+2*bump(f,1578,6),
       brow=.36*bump(f,1428,12)+.59*bump(f,1597,11),
       blink=bump(f,1372,2.5)+bump(f,1468,2.2)+bump(f,1575,3),
       smile=.42*e(f,1519,1544),gazeX=-8*turn,walk=sin(pi*(walk*2+step+go*2+exit*2)),
       step=.244*(sin(pi*2*walk)-sin(pi*step)+sin(pi*2*go)+sin(pi*2*exit)))

def tx(f):
    return e(f,1653,1656)-e(f,1694,1696)+e(f,1710,1714)-e(f,1752,1754)

def radio(f):
    rise=e(f,1631,1658)-.67*e(f,1754,1776)
    R=ry(17+6*rise)@rx(-41*(1-rise)-5*rise)@rz(9-14*rise)
    return mix([.121,1.048,-.261],[.366,1.49,-.116],rise)+[-.112*sin(pi*rise),0,.101*sin(pi*rise)],R

def on_roof(k,f,p):
    root=p['P']['root']
    R=p['C']
    arms={}
    for s,a in [(-1,'R'),(1,'L')]:
        arms[a]=hands.spec(root+R@[s*.287,.01,.089],R@[s*.52,-1,-.49],R@[s*.11,-1,.26],R@[-s,0,.01],'loose')
    if k=='G':
        o,r=radio(f)
        receive=hands.spec(o+r@[-.053,-.071,.042],[-1,-1,.35],r@[.77,.61,.09],r@[0,0,-1],'slab')
        receive['oppose']=A(-27*(1-tx(f)))
        receive['curl']+=A([5,13,17,21])[:,None]*[1.,1.,.46]
        arms['R']=hands.blend(arms['R'],(e(f,1613,1631),receive))
        inspect=hands.spec([.637,1.383,-.15],[.7,-1,.31],[.14,.89,.45],[-.87,0,-.32],'loose')
        arms['L']=hands.blend(arms['L'],(e(f,1689,1714),inspect,[.051,0,.024]))
        hold=hands.spec([.76,1.484,-.493],[.98,-.4,-.34],[0,1,.1],[.4,.15,-1],'loose')
        arms['L']=hands.blend(arms['L'],(1-e(f,1300,1324),hold,[.01,.033,.24]))
    else:
        hold=hands.spec(A([.76,1.484,-.493])+CLASP,[-.75,-.2,.2],FWD,PALM,'cup')
        # Retract from the far side of the cuff before dropping the forearm.
        arms['R']=hands.blend(arms['R'],(1-e(f,1300,1315),hold,[-.17,.135,-.30]))
        grip=hands.spec(handle(f)+[-.067,.036,.034],[0,-1,.63],[.99,-.13,-.08],[-.18,-1,.05],'wheel')
        arms['R']=hands.blend(arms['R'],(e(f,1399,1416)-e(f,1431,1440),grip))
        o,r=gun(f)
        trigger=hands.spec(o+r@GRIP,[0,-1,.7],r@[1,0,0],r@[0,0,-1],'trigger')
        brace=hands.spec(o+r@BRACE,[0,-.68,-.96],r@[.86,-.04,.51],r@[-.41,.53,.74],'cup')
        arms['R']=hands.blend(arms['R'],(e(f,1433,1442)-e(f,1493,1502),trigger))
        arms['L']=hands.blend(arms['L'],(e(f,1446,1458)-e(f,1479,1488),brace,[.127,0,0]))
        push=hands.spec([2.725+.67*e(f,1498,1515),1.48,-.923],[0,-1,-.59],[.14,1,0],[1,0,0],'flat')
        arms['L']=hands.blend(arms['L'],(e(f,1489,1502)-e(f,1505,1518),push))
    return hands.repose(p,arms)
