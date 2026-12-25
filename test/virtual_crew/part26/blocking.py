"""Company Time. The fender gives the men two sides of one triangle.
Curves in frames. Eyes find the other man before the shoulders move."""
from math import exp, sin, pi
from directions import COLUMNS
from cases import e, bump, at, TICKS, BACK, TILT
from model import A, mix

DRIVER=1247
PLATE=1281
IGNITION=1268
AWAY=PLATE
GEAR=1379
DIME=1403
GRIN=1431
WIDE=1506
EXIT_TRACK='episodes/part26/media/neon-drive-launch.wav'

def inputs():
    return [EXIT_TRACK,'library/tex/corrugated.png']+['library/vehicles/pink_coupe/v1/'+n+'.glsl' for n in ('actors','coupe')]

def path(f,*keys):
    for (a,u),(b,v) in zip(keys,keys[1:]):
        if f<=b:
            return u+(v-u)*e(f,a,b)
    return keys[-1][1]

def blink(f,beats):
    return max(bump(f,x-3,x,x+5) for x in beats)

def base(actor,frame,events,speech):
    """Both men stoop a little at the cases, and the rest of that scene is in cues.json. The car is solved here."""
    f=frame
    if f<DRIVER:
        return {'bx':10 if actor=='M' else 16}
    out=dict.fromkeys(COLUMNS,0.)
    settle=e(f,1247,1267)
    out.update(x=.37 if actor=='M' else -.37,y=.378,z=-.239,seat=1,bx=-2-11*settle,
               yaw=22*(1-e(f,1251,1271))-6*e(f,1271,1280),pitch=12*(1-e(f,1251,1269))+2*bump(f,1266,1271,1278),
               blink=blink(f,[1260]),gazeX=8*(1-e(f,1248,1256)),gazeY=-12*(1-e(f,1253,1264)))
    if f>=PLATE:
        out.update(z=-.239+travel(f))
        riding(actor,f,out)
    return list(out.values())

def travel(f):
    # From rest to a steady speed down the shopping street, all in metres.
    t=max(0.,(f-AWAY)/30)
    return 4.86*(t-1.44*(1-exp(-t/1.44)))

def riding(actor,f,out):
    z=travel(f)
    heave=.54*sin(z*2.28)+.21*sin(z*4.18+.4)
    if actor=='G':
        # The smile sneaks up on the perfectly matter-of-fact explanation.
        grin=e(f,1443,1476)
        out.update(bx=-11.8+1.9*grin+.32*heave,
                   yaw=path(f,(1281,4),(1432,-8),(1457,-4),(1477,-9),(1504,-5)),
                   pitch=heave+path(f,(1281,0),(1434,3),(1448,-3),(1460,2),(1476,-4),(1493,-2),(1506,-5)),
                   roll=-1-3.4*grin,gazeX=2+5*grin,gazeY=2-4*grin,
                   smile=.14+.85*grin,brow=.12+.39*bump(f,1437,1451,1482),
                   blink=blink(f,[1440,1518]))
    else:
        # Eyes lead the turn. Keep both hands planted on the rim.
        turn=e(f,1465,1484)-e(f,1500,1516)
        quizzical=e(f,1472,1494)-e(f,1503,1522)
        out.update(bx=-12.35+.25*heave,by=-4*turn,
                   yaw=-2-60*turn,pitch=heave+1.1-7*turn+3*quizzical,
                   roll=1+13*quizzical,gazeX=-26*(e(f,1461,1466)-e(f,1499,1504)),
                   gazeY=1.1*turn+10*quizzical,smile=.0,
                   brow=.05+.66*quizzical+.25*bump(f,1461,1471,1481),
                   blink=blink(f,[1452,1509]))

def prop(name,f):
    """The finger rolls the dial down a notch at a time and comes back for the next."""
    trail=sum(bump(f,t-5,t,t+4) for t in TICKS)-bump(f,BACK-6,BACK,BACK+5)
    return at(f,[-.03,.068-.019*trail,.194]),TILT

def camera(f,shot):
    name=shot['id']
    if name=='win':
        u=e(f,shot['start'],shot['start']+38)
        return [.896,1.34,1.176],mix([.627,1.039,2.08],[.69,1.516,2.34],u),51-8*u
    z=travel(f)
    if name=='drive':
        u=e(f,AWAY,GEAR)
        v=e(f,AWAY,AWAY+67)
        # Let the car get ahead of us, then pace it from the kerb.
        return [1.29*u,.658+.31*v,z-3.75-5.31*v], [0,.486+.38*v,z-2.30+1.68*v], 42+3*v
    if name=='gear':
        u=e(f,GEAR-14,GRIN+14)
        return [1.88+.16*u,.389-.144*u,z-2.87+1.91*u], [1.001,.437,z-1.235], 54+15*u
    if name=='grin':
        u=e(f,GRIN-5,WIDE+3)
        bounce=.004*sin(z*1.99)+.0015*sin(z*3.37)
        return [-.693-.089*u,1.104+bounce,z+.327-.085*u], [-.157-.049*u,1.047+.017*u+bounce*.56,z-.15], 81-15*u
    if name=='away':
        u=(f-WIDE)/30
        return [1.07,1.12+.34*u,20.7+.26*u], [0,1.13+.82*u,z-1], 44+4*u
    raise KeyError(name)
