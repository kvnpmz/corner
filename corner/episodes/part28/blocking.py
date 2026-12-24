"""The five places at the table. Local axes face the other diners."""
from math import sin, cos, radians
from directions import COLUMNS
from model import ry
import numpy as np

PLACES = {"M":(.335,-.75,0), "F":(-.335,-.75,0),
          "C":(-.335,.75,180), "D":(.335,.75,180), "G":(1.145,0,-90)}
CUFF = (1.52,1.009,-1.637)

def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]

def ease(f,a,b):
    x=max(0.,min(1.,(f-a)/(b-a)))
    return x*x*(3-2*x)

def curve(f,*keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            return x+(y-x)*ease(f,a,b)
    return keys[-1][1]

def camera(f,shot):
    u=ease(f,1504,1538)
    v=ease(f,1510,1541)
    eye=np.array([.08,1.286,.78]) + v*np.array([1.002,-.17,-.45])
    aim=(1-u)*np.array([.315,1.142,-.537])+u*np.array(CUFF)
    return eye,aim,32-10.4*v

def lift(k,f):
    # Pause the fork in the air, not halfway through the return journey.
    if k=="M":
        return ease(f,1080,1116)-ease(f,1154,1198)
    if k=="D":
        return 1-ease(f,206,214)
    return 1-ease(f,882,909)

def dish_z(f):
    return .151-.22*ease(f,-3,29)-.109*ease(f,39,58)

def base(k,f,events,speech):
    x,z,d=PLACES[k]
    i="MGCDF".index(k)
    breath=sin(f/(17.5+1.25*i)+i*3.5)
    def at(*keys):
        return curve(f,*keys)
    def pulse(a,b,c,e):
        return ease(f,a,b)-ease(f,c,e)
    r=dict.fromkeys(COLUMNS,0.)
    r.update(x=x,y=.554,z=z,hips=d,seat=1,by=d,bx=2+.82*breath,
             yaw=d,pitch=1+.82*breath,roll=.65*sin(f/25+i),
             smile=.02,brow=.02,lcurl=.24,rcurl=.24)
    if k=="C":
        # Her kindness never extends the extra seat to Marv.
        turn=ease(f,108,124)
        bowl=pulse(450,469,482,495)
        sidelong=pulse(686,709,717,736)+pulse(1388,1414,1418,1441)
        r.update(yaw=d+3-27*turn+12*bowl-23*sidelong+at((124,0),(140,-3),(162,3),(187,-4),(204,0)),
                 by=d-7*turn,bx=r["bx"]+9*pulse(-19,13,28,49)+5*turn-5*bowl-7*pulse(821,846,896,942),
                 smile=.82+.39*ease(f,19,37)-1.78*ease(f,107,119)-.39*pulse(821,847,884,939),
                 brow=.52-1.47*ease(f,109,122)+1.63*pulse(829,842,865,886)+.67*bowl,
                 gazeX=-19*ease(f,104,108)+14*turn-11*sidelong+9*bowl,
                 pitch=at((0,17),(11,11),(24,1),(105,0),(121,6),(148,3),(177,6),(201,4),
                          (449,3),(467,18),(482,19),(494,2),(742,4),(830,6),(854,-5),(897,3))+breath,
                 gazeY=4*turn-18*pulse(454,459,476,489)-6*(1-ease(f,5,11)))
    if k=="F":
        t=ease(f,205,252)
        r.update(smile=1.23-.87*ease(f,132,209),brow=.54+.3*t,
                 bx=2+breath+8*pulse(18,39,49,73),
                 pitch=at((31,24),(44,19),(55,-1),(63,5),(71,-1),(222,0),(245,4),(265,-2),(432,17)),
                 yaw=d-13+14*ease(f,41,55)+39*t-52*ease(f,309,401),
                 gazeX=13*t-17*ease(f,309,401),gazeY=-7*(1-ease(f,38,45)))
        if f>520:
            catches=ease(f,695,727)
            r.update(yaw=22+24*catches,gazeX=10+14*ease(f,697,704)-4*catches,
                     pitch=3+breath-5*catches,roll=-3+11*catches,
                     smile=.94-.77*ease(f,700,733),brow=.41+.49*catches)
    if k=="D":
        warm=1-ease(f,106,132)+pulse(558,593,612,631)
        shake=at((201,5),(209,-10),(220,9),(232,-5),(242,3),(260,0),
                 (660,0),(697,14),(712,-4),(729,5),(742,-2),(789,0),(1402,0),(1423,25),(1440,28))
        r.update(smile=-.57+1.95*warm,brow=-.89+1.61*warm+.92*ease(f,1379,1424),
                 yaw=d+23*warm+shake,by=d+7*warm,bx=r["bx"]+5*pulse(199,216,236,250),
                 gazeX=8*warm-.42*shake+16*ease(f,1403,1408),
                 pitch=3+breath+6*pulse(199,216,220,233)-3*warm,
                 roll=4*warm-3*pulse(197,207,222,241))
    if k=="G":
        shut=pulse(343,355,369,386)+pulse(945,959,979,993)+pulse(1267,1278,1306,1342)
        drop=pulse(878,910,955,1002)
        r.update(bx=5+breath+7*drop+6*ease(f,1263,1290),by=d-14,blink=.95*shut,
                 pitch=5+breath+at((315,12),(332,-1),(357,6),(885,-1),(910,4),(941,1),(966,14),
                                  (999,2),(1026,5),(1258,-1),(1291,13)),
                 yaw=d-32+4*drop+3*sin(f/19),gazeX=-9,gazeY=5-12*pulse(300,315,320,326),
                 smile=-.36-.3*drop,brow=-.48+1.15*pulse(898,914,934,956)+1.34*pulse(972,993,1011,1030),
                 roll=2-7*pulse(892,922,950,996)+6*ease(f,1264,1292))
    if k=="M":
        plate=pulse(1043,1075,1125,1147)
        look=pulse(233,243,251,279)
        prize=pulse(386,413,468,499)
        realization=pulse(1119,1134,1158,1185)
        pride=ease(f,1217,1302)
        # He expects agreement from one guest, then puts the question to Claire.
        hurt=pulse(1346,1365,1417,1445)
        question=pulse(1370,1388,1414,1440)
        r.update(yaw=at((0,-10),(238,-1),(268,-24),(292,-13),(312,-27),(379,-24),(401,-51),
                        (446,-54),(507,-26),(520,-25),(553,-21),(568,-6),(610,0),(667,2),
                        (710,-19),(741,-28),(787,-19),(839,-2),(889,-22),(919,8),(948,37),
                        (1043,40),(1074,-2),(1123,-2),(1150,28),(1176,34),(1208,21),(1243,-13),
                        (1293,-22),(1337,-7),(1361,-1),(1369,-2),(1390,-23),(1415,-24),
                        (1436,-15),(1472,-13),(1488,3),(1504,36)),
                 by=-6-5*prize+11*plate+12*pulse(1061,1140,1161,1202)+9*ease(f,1475,1505),
                 bx=r["bx"]+3*prize+5*pulse(275,310,335,360)+10*pulse(1051,1095,1128,1156)
                    -4*pride+5*hurt+4*ease(f,1448,1469),
                 pitch=r["pitch"]+42*plate+16*prize-5*realization
                       +at((236,0),(264,-4),(298,5),(330,1),(503,-2),(540,3),(560,-4),
                           (674,3),(764,-4),(782,4),(809,-4),(860,1),(1190,1),(1223,-3),(1315,-4),
                           (1347,-2),(1365,5),(1374,3),(1393,-4),(1415,-2),(1460,3),(1507,-1)),
                 gazeX=at((238,-3),(250,-18),(266,-5),(293,9),(310,-4),(366,-6),(390,-16),
                          (415,-7),(543,-4),(563,16),(584,3),(663,-3),(708,-12),(748,-2),(807,9),
                          (856,-9),(899,14),(1033,13),(1042,-8),(1075,1),(1114,1),(1124,19),
                          (1149,11),(1196,-2),(1229,-13),(1251,-6),(1344,1),(1357,0),
                          (1368,0),(1375,-17),(1388,-5),(1417,-4),(1445,-11),(1484,17),(1504,14)),
                 gazeY=1-8*pulse(285,298,308,322)-17*pulse(379,389,470,497)-23*pulse(1033,1041,1107,1123)
                       +15*pulse(1113,1121,1127,1143)-4*pride+4*hurt,
                 roll=-4*look+6*pulse(295,318,368,386)-6*pulse(528,555,568,579)
                       +5*pulse(745,779,819,855)-4*realization+4*pride-10*question-6*ease(f,1480,1503),
                 smile=.42*look-.31*pulse(477,510,555,594)+.47*pulse(584,631,668,705)
                       -.24*plate+.97*pride-1.16*hurt-.32*pulse(1446,1465,1480,1500),
                 brow=.08+.8*look+.65*pulse(316,357,381,396)-.52*pulse(456,484,518,566)
                      +.69*pulse(632,658,758,788)+.38*pulse(810,832,905,954)
                      -.63*plate+1.25*realization+.46*pride-.94*hurt+1.43*question)
    for side,sign in [("l",1),("r",-1)]:
        xx,yy,zz=.218*sign,.813,.31
        if side=="r" and k in "MDG":
            h=lift(k,f)
            xx=-.186+(.046 if k=='D' else -.042 if k=='G' else .068)*h
            yy=.807+(.091 if k=='G' else .158 if k=="M" else .186)*h
            zz=.3+(.036 if k!="M" else .043)*h
            r["rcurl"]=.97
        if side=="l" and k=="C":
            reach=1-ease(f,26,48)
            zz+=reach*(.054+.221*ease(f,-3,28))
            yy+=.076*reach+.043*pulse(25,31,33,44)
            xx+=.039*reach
        if side=="r" and k=="F":
            reach=pulse(19,37,56,79)
            zz+=reach*(.139-.109*ease(f,39,58))
            yy+=.077*reach+.038*pulse(57,63,64,74)
            xx-=.049*reach
        if side=="l" and k=="M":
            gesture=pulse(395,424,454,486)+pulse(635,662,682,703)+pulse(738,765,794,827)+pulse(1440,1477,1508,1536)
            zz+=.07*gesture
            yy+=.137*gesture
            xx+=.01*gesture
            r["lopen"]=.9*gesture
            r["lcurl"]-=.09*gesture
        r[side+"x"],r[side+"y"],r[side+"z"]=np.array([x,0,z])+ry(d)@[xx,yy,zz]
    return list(r.values())
