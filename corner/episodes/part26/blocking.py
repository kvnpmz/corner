"""Company Time. The fender gives the men two sides of one triangle.
Curves in frames. Eyes find the other man before the shoulders move."""
from math import exp, sin, pi
from directions import COLUMNS
from cases import e, bump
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
    f=frame
    out=dict.fromkeys(COLUMNS,0.)
    r=sin((f-92 if f>=1049 else f)*.054+(1 if actor=='M' else 3))
    out.update(y=.965,lcurl=.36,rcurl=.32,lx=.7,rx=.9,ly=1.,ry=1.,lz=2.,rz=2.)
    if f>=DRIVER:
        settle=e(f,1247,1267)
        out.update(x=.37 if actor=='M' else -.37,y=.378,z=-.239,seat=1,bx=-2-11*settle,
                   yaw=22*(1-e(f,1251,1271))-6*e(f,1271,1280),pitch=12*(1-e(f,1251,1269))+2*bump(f,1266,1271,1278),
                   blink=blink(f,[1260]),gazeX=8*(1-e(f,1248,1256)),gazeY=-12*(1-e(f,1253,1264)))
        if f>=PLATE:
            out.update(z=-.239+travel(f))
            riding(actor,f,out)
    elif actor=='M':
        setdown=1-e(f,100,147)
        peek=e(f,1076,1121)-e(f,1162,1208)
        look=path(f,(0,41),(55,33),(79,6),(119,4),(143,41),(182,26),(225,21),(254,35),
                  (277,31),(292,16),(322,16),(346,36),(474,36),(510,5),(568,4),(611,33),
                  (748,32),(806,31),(861,12),(879,22),(891,34),(911,36),(1022,30),
                  (1052,31),(1115,43),(1142,41),(1174,1),(1208,4),(1240,38))
        out.update(x=1.33-.062*peek,z=1.55+.101*peek,hips=-82,
                   bx=10+29*setdown+26*peek+1.15*r+4*bump(f,136,153,177),by=-77+10*peek,
                   yaw=path(f,(0,-78),(48,-64),(89,-43),(121,-44),(150,-64),(239,-43),
                            (263,-57),(295,-41),(320,-39),(353,-52),(473,-54),(517,-36),
                            (576,-36),(607,-60),(832,-60),(869,-45),(904,-64),(1074,-62),
                            (1130,-81),(1143,-74),(1174,-32),(1209,-31),(1240,-62))+r,
                   pitch=look+.8*r,roll=1.5*r-7*peek-4*bump(f,258,294,336),
                   gazeY=path(f,(0,-15),(62,-16),(68,-2),(123,-2),(130,-18),(262,-15),
                             (274,0),(314,2),(325,-17),(484,-17),(491,1),(578,1),(588,-17),
                             (848,-16),(854,1),(874,1),(879,-18),(1144,-14),(1149,6),(1207,4),(1213,-14)),
                   gazeX=path(f,(0,0),(55,-6),(66,5),(260,0),(270,12),(311,9),(337,-4),(1064,-5),
                              (1112,6),(1135,-9),(1148,13),(1182,-1)),blink=blink(f,[54,136,240,302,452,530,754,872,1061,1189]),
                   brow=.12+.43*bump(f,254,292,340)+.46*bump(f,1104,1143,1206),smile=.05)
        if 880 <= f < 1064:
            # The eyes spot the name before he asks. A second look down
            # finds the bottle, then he turns the last question on Gus.
            doubt=bump(f,882,913,956)
            ask=bump(f,999,1030,1064)
            out.update(
                brow=.12+.65*doubt+.42*bump(f,930,952,985)+.73*ask,
                bx=out['bx']-4*doubt+3*ask,
                pitch=path(f,(880,23),(890,34),(902,24),(915,4),(934,9),
                            (950,6),(974,33),(1002,33),(1015,27),(1034,6),(1044,4),(1064,32))+.8*r,
                yaw=path(f,(880,-51),(892,-62),(911,-42),(947,-40),(974,-61),
                          (1005,-62),(1018,-53),(1033,-38),(1046,-41),(1064,-62))+r,
                gazeY=path(f,(880,-18),(889,-17),(898,5),(936,2),(951,4),(958,-15),
                           (1004,-16),(1013,3),(1033,2),(1049,3),(1064,-15)),
                gazeX=path(f,(880,-4),(890,-5),(899,12),(947,10),(957,-7),
                           (1006,-6),(1015,12),(1047,9),(1064,-5)),
                roll=1.5*r-6*doubt+7*ask,
                blink=blink(f,[922,995,1058]))
    else:
        down=e(f,147,190)-e(f,491,532)
        check=e(f,266,289)-e(f,312,340)
        work=down-.32*check
        h=e(f,207,257)-e(f,262,272)
        reach=e(f,539,573)-e(f,628,665)
        kit=e(f,1069,1099)-e(f,1222,1245)
        aimed=path(f,(0,160),(39,162),(59,131),(124,132),(162,168),(193,182),(257,182),
                   (286,128),(310,128),(337,191),(418,186),(451,181),(489,181),(526,130),(576,141),
                   (618,142),(680,130),(716,167),(739,169),(769,131),(859,127),(1020,132),(1066,133),
                   (1093,166),(1231,165))
        pitch=path(f,(0,34),(41,39),(60,1),(112,4),(133,6),(164,42),(204,24),(258,24),
                   (289,-12),(310,-12),(344,26),(413,25),(440,45),(486,43),(532,-5),(569,-6),
                   (622,-4),(678,0),(705,39),(747,35),(775,2),(794,-2),(826,3),(855,0),
                   (1015,1),(1068,3),(1096,39),(1159,29),(1204,42),(1233,29))
        out.update(x=.565+.035*kit+.07*bump(f,1186,1229,1252),z=2.526+.043*down-.05*reach-.093*bump(f,1186,1229,1252),hips=169,
                   y=.97-.228*work+.041*(e(f,409,431)-e(f,493,520))-.056*reach-.077*kit,
                   bx=path(f,(0,18),(42,39),(86,16),(138,18),(191,79),(266,79),(290,59),(312,59),
                           (340,78),(492,78),(528,11),(543,11),(574,42),(621,49),(661,20),
                           (779,17),(814,22),(850,15),(1064,17),(1092,51),(1141,40),(1204,51),(1233,51),(1246,42))
                      +.89*r,by=159+17*down+6*reach+9*kit,bz=-1.6*reach,
                   yaw=aimed+.73*r,pitch=pitch+.72*r,roll=path(f,(0,-2),(148,0),(191,-53),(261,-54),(292,-6),
                            (311,-6),(345,-48),(409,-46),(442,-19),(484,-19),(533,3),(659,2),(707,-4),(780,1),
                            (822,-5),(850,-4),(1035,-4),(1079,2),(1240,2)),
                   gazeY=path(f,(0,-15),(36,-16),(44,1),(130,1),(136,-15),(190,-10),(259,-8),(268,13),
                             (316,12),(321,-13),(490,-14),(497,9),(540,2),(664,2),(671,-20),(740,-18),(747,5),
                             (783,0),(1012,1),(1036,0),(1066,-2),(1074,-16),(1119,-12),(1202,-14)),
                   gazeX=path(f,(0,1),(39,-1),(44,-9),(151,-5),(199,-12),(259,-10),(265,-17),(311,-14),(350,-8),
                             (478,-9),(497,-18),(551,-11),(665,-12),(676,-1),(735,1),(742,-18),(791,-8),(1021,-7),
                             (1056,-8),(1064,3),(1210,1)),
                   smile=path(f,(0,.21),(50,.52),(124,.33),(151,.07),(485,.03),(511,.45),(539,.91),(670,.85),
                              (699,.69),(721,.01),(1059,.0),(1084,.18),(1246,.14)),
                   brow=.13+.26*h+.55*check+.27*bump(f,486,534,569)+.54*bump(f,675,708,747)
                        +.52*bump(f,755,788,842)+.58*bump(f,1014,1036,1067),
                   blink=blink(f,[48,142,323,453,505,659,726,851,1066,1182]))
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

def camera(f,shot):
    name=shot['id']
    if name=='win':
        u=e(f,495,533)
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
