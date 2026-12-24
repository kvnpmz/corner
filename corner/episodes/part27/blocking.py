"""Acting and inverse kinematics on the 30-frame edit."""
from math import sin, pi, cos
import numpy as np
from model import A, rx, ry, rz, mix
from ensemble import hands
from directions import COLUMNS
import marv_pistol

STREET = 54
PLANT = 833
TURN = 1260


def inputs():
    return marv_pistol.inputs() + ["library/vehicles/pink_coupe/v1/"+name for name in
        ["actors.glsl","coupe.glsl","rig.json","maps.npz"]]


def ease(f,a,b):
    return hands.smooth((f-a)/(b-a))


def keys(f,*knots):
    for (a,u),(b,v) in zip(knots,knots[1:]):
        if f < b:
            return u+(v-u)*ease(f,a,b)
    return knots[-1][1]


def pulse(f,a,b,c,d):
    return ease(f,a,b)-ease(f,c,d)


def stride(k,f):
    return (f-(24 if k=="G" else 40))/10.


def street(k,f):
    u = stride(k,f)
    return .565*u, -.14 if k=="G" else .21


def base(k,f,events,speech):
    d = dict.fromkeys(COLUMNS,0.)
    x = dict(M=-.304,G=.322,B=0.)[k]
    breath = sin(f*.055+"MGB".index(k)*1.73)
    d.update(x=x,y=.954,bx=1.5+breath,ly=.88,ry=.88,lx=x+.25,rx=x-.25,lz=.15,rz=.14)
    def q(*pts):
        return keys(f,*pts)
    def beat(a,b,c,d):
        return pulse(f,a,b,c,d)
    if f<STREET and k!="B":
        x,z = street(k,f)
        d.update(x=x,y=.92-.028*cos(2*pi*stride(k,f)),z=z,hips=90,by=90+7*sin(pi*stride(k,f)),
                 yaw=82,bz=-10,pitch=7,walk=sin(pi*stride(k,f)))
    elif k=="M":
        nod = q((723,0),(729,-5),(737,25),(744,-2),(750,0))
        no = q((763,0),(770,-42),(776,8),(782,-45),(788,8),(795,-29),(802,0))
        turn = beat(665,691,815,860)
        pocket = beat(204,226,248,272)
        shrug = beat(1137,1151,1160,1198)
        pitch = q((54,4),(86,-3),(152,0),(170,17),(199,5),(204,6),(226,23),(250,18),
                  (274,0),(310,4),(346,2),(375,-6),(409,3),(446,2),(467,-1),(544,4),
                  (567,0),(599,-5),(617,3),(654,5),(678,-2),(698,0),(746,1),
                  (760,-7),(809,2),(847,5),(880,-1),(894,4),(915,-4),
                  (982,2),(1059,6),(1098,18),(1140,16),(1154,-8),(1179,-5),
                  (1194,0),(1212,-5),(1280,1),(1301,7),(1332,0),(1354,4),
                  (1376,-2),(1400,3),(1420,0))
        yaw = q((54,25),(76,48),(140,45),(168,-16),(196,-17),(218,15),(266,7),
                (304,24),(354,42),(369,21),(393,-16),(414,-6),(479,3),(560,0),
                (620,-8),(665,-10),(693,60),(815,58),(875,30),(891,20),(911,40),
                (944,40),(1010,5),(1077,2),(1102,45),(1142,39),(1159,-13),
                (1187,6),(1222,0),(1295,-9),(1331,-4),(1355,12),(1391,5),(1413,2))
        d.update(by=8+18*turn-18*shrug-14*beat(373,404,634,678),hips=10,yaw=yaw+no,
                 pitch=pitch+.86*breath+nod,roll=-3*turn+6*shrug-4*beat(1159,1178,1214,1254),
                 gazeX=q((54,18),(151,26),(163,-9),(200,-15),(209,9),(269,1),(283,13),
                         (359,21),(371,-13),(441,-4),(469,4),(597,-8),(655,-6),(677,27),
                         (740,27),(755,6),(787,10),(818,19),(897,11),(914,22),
                         (987,4),(1101,19),(1147,-12),(1171,-6),(1209,5),(1262,-4),
                         (1356,0),(1394,-6),(1406,5)),
                 gazeY=nod*.68-10*pocket-13*beat(1081,1098,1142,1152)-8*beat(343,352,366,378),
                 bz=2+8*shrug-4*turn, bx=1.4+breath+5*pocket-5*shrug+3*beat(1354,1387,1414,1433),
                 brow=.12+.51*beat(340,350,365,372)+.5*beat(591,603,619,631)
                      +.84*beat(746,757,807,818)+.5*beat(890,909,924,938)+.78*beat(1135,1154,1205,1235)
                      +.31*beat(1354,1369,1398,1420))
    elif k=="G":
        lean = beat(621,661,731,750)
        lift = beat(738,758,813,835)
        grab = beat(1069,1098,1140,1167)
        y = q((54,-23),(67,-49),(81,-48),(104,-31),(142,-17),(161,8),(201,4),(224,-28),
              (260,-24),(281,-30),(306,-20),(328,5),(347,-17),(378,-26),
              (620,12),(642,-17),(667,-37),(693,-58),(738,-58),(758,2),
              (777,-39),(791,-45),(809,-15),(840,-17),(859,-31),(896,-25),(926,-20),(945,-30),
              (974,-27),(988,4),(1071,11),(1085,-14),(1101,-22),(1126,-28),
              (1142,-29),(1161,13),(1246,8),(1284,-6),(1303,2))
        d.update(hips=16+29*lift, by=-13+35*lift-9*grab-8*lean, yaw=y,
                 gazeX=q((54,-15),(61,-24),(81,-24),(135,-21),(145,9),(165,18),(211,-24),
                         (278,-22),(307,17),(328,15),(336,-25),(386,-23),
                         (615,12),(632,-20),(674,-29),(739,-29),(749,24),(774,-25),
                         (833,-10),(844,-23),(910,-11),(945,-23),(967,-24),(979,25),
                         (1075,16),(1081,-18),(1116,-20),(1126,17),(1142,-16),
                         (1153,21),(1277,16),(1307,22)),
                 gazeY=-14*beat(194,210,242,258)-10*beat(907,924,935,948)-13*beat(1268,1277,1305,1324),
                 pitch=1+.9*breath+q((55,1),(92,-3),(102,-1),(141,4),(164,2),(206,3),
                     (224,12),(247,0),(278,3),(308,0),(322,-3),(349,1),(631,3),(650,-4),
                     (672,4),(690,-1),(736,0),(750,10),(778,-9),(792,-5),(815,17),(840,8),(853,-3),
                     (869,1),(927,7),(944,0),(964,-5),(990,1),(1086,-4),(1110,3),(1138,-4),
                     (1165,14),(1278,13),(1298,8)),
                 x=x-.03*lift, bz=-1+10*lift+5*lean+7*grab, bx=1+breath+5*lean+5*grab,
                 y=.954-.045*beat(733,745,752,763)-.038*beat(822,836,838,850),
                 smile=-.27*beat(238,269,301,329)-.35*beat(622,647,664,679)-.45*beat(741,781,849,871)-.32*beat(1068,1086,1136,1150),
                 brow=.16+.44*beat(206,223,283,302)+.28*lean+.84*beat(758,779,852,868)
                      +.4*beat(930,948,978,990)+.82*beat(1046,1075,1142,1154)+.8*beat(1254,1281,1311,1344))
    else:
        d.update(by=-11,yaw=-5+q((480,0),(517,-6),(544,-1),(990,4),(1022,-2),(1062,4),
                 (1220,-4),(1242,3),(1429,4),(1456,-1),(1489,-2)),
                 pitch=1+.58*breath+q((485,5),(502,0),(515,-3),(535,2),(548,1),
                 (994,9),(1012,1),(1037,4),(1050,2),(1216,1),(1231,-3),(1249,2),(1435,3),(1460,0),(1495,1)),
                 gazeX=-4+4*beat(1428,1443,1450,1466),roll=2+5*beat(1205,1226,1242,1260),
                 smile=.34*beat(489,508,535,552)+.21*beat(994,1005,1036,1060),
                 brow=.35*beat(485,508,540,557)+.41*beat(1213,1224,1249,1256)+.19*beat(1461,1472,1492,1501))
    return list(d.values())


def call(p,side,amount):
    # The wrist and receiver travel together around a single rigid frame.
    s = 1 if side=="L" else -1
    head = p["R"]["head"]
    up = head @ ry(s*87) @ rz(-s*23)
    near = p["H"] + head @ [s*(.105 if s==1 else .112),-.052,.039]
    at,R = near,up
    if amount<1:
        phase = ease(amount,.27,.975)
        R = head @ ry(s*87) @ rx(147*(1-phase)) @ rz(-s*23*phase)
        low = p["origin"]+[s*.258,-.075,.12]
        at = mix(low,near,amount)+A([s*.043,-.06,.286])*sin(pi*amount)
    wrist = at+R@[-s*.035,-.076,.042]
    arm = hands.spec(wrist,[s*.21,-1.,.94],
                     R@[s*.64,.74,0],-R[:,2],"lap")
    # Rest the fingertips against the back while the thumb supports the edge.
    arm["curl"] *= .14
    return arm,at,R


def hurry(p,k,f):
    u = stride(k,f)
    x,z = street(k,f)
    arms,ankles = {},{}
    for s,side in [(1,"L"),(-1,"R")]:
        n = (u+(s<0))%2
        h = max(0., n-1)
        reach = .565*(.5-n+2*hands.smooth(h))
        ankle = A([x+reach, .092+.146*sin(pi*h), z-.115*s])
        ankles[side] = ankle,ry(90+s*5)@rx(9*sin(pi*h)),ry(90)
        swing = -.27*cos(pi*u)*s
        arms[side] = hands.spec([x+.13+swing,1.04+.4*swing,z-s*.238],
                                   [-.8,-1,-s*.43],[.81,-.58+swing,0],[0,0,s],"hold")
    return hands.repose(p,arms,ankles)


def pistol(p,f):
    t = ease(f,179,197)
    show = pulse(f,175,193,206,231)
    clear = pulse(f,166,181,182,197)
    at = p["origin"]+[-.249-.045*show, .052+.022*t+.058*show+.145*clear, .016+.244*t]
    R = ry(-111-42*t) @ rz(-90+45*t+17*t*show)
    gun = hands.spec(at,[-.72,-1.,-.5],R[:,0],-R[:,2],"wheel")
    gun["curl"][0]=[11,13,5]
    return gun,R


def hush(p):
    H,R = p["H"],p["R"]["head"]
    arm = hands.touching("R",H+R@[.001,-.061,.122],[-.6,-1,.33],
                         R@[.04,.99,-.11],R@[.95,0,-.33],"two","index")
    arm["curl"][1] = [71,84,45]
    arm["spread"][0] = -2
    return arm


def solve(k,row,f,partner=None):
    p = hands.body(dict(zip(COLUMNS,row)),f)
    if f<STREET and k!="B":
        return hurry(p,k,f)
    arms = {name:hands.hang(p,s) for name,s in [("L",1),("R",-1)]}
    ankles = {}
    if k in "MB":
        side = "L" if k=="M" else "R"
        amount = ease(f,215,273) if k=="M" else 1.
        arms[side], at, up = call(p,side,amount)
        if k=="B" or f>=224:
            p["phone"] = (at,up)
    if k=="M":
        p["arch"]=.48*pulse(f,341,357,381,402)+.76*pulse(f,1140,1164,1205,1230)
        gun,R = pistol(p,f)
        arms["R"] = hands.blend(arms["R"], (ease(f,128,165),gun))
    if k=="G":
        lift = pulse(f,744,766,810,PLANT)
        extend = pulse(f,758,773,807,828)
        ankle = A([.45+.265*extend,.092+.435*lift+.105*extend,.02+.088*lift])
        ankles = {"L":(ankle,ry(27+51*lift)@rx(-21*lift),ry(16+52*lift)),
                  "R":([.213,.092,.114],ry(17),None)}
        shush = pulse(f,205,224,255,282)
        ready = pulse(f,627,665,833,865)
        caught = pulse(f,1075,1098,1142,1166)
        at = p["S"]
        fist = hands.spec(at+[-.103,-.216,.268],[-.63,-1,-.18],[.22,.18,.94],[.81,-.27,-.11],"fist")
        sleeve = partner["P"]["lowerarm01.L"] if partner else at+[-.36,-.08,.295]
        aim = hands.spec(sleeve+[.122,-.041,.09],[-.30,-1,-.3],[-.95,.31,-.06],[-.17,-.2,-1],"cup")
        # Reach with spread fingers, then close on the outside of the sleeve.
        aim["curl"] *= .34+.66*pulse(f,1092,1099,1141,1147)
        arms["R"] = hands.blend(arms["R"],(shush,hush(p)),(ready,fist), (caught,aim,[0,.02,.1]))
        arms["L"] = hands.blend(arms["L"],(ready,hands.spec(at+[.24,-.18,.26],[.81,-1,.02],
            [0,.21,1],[-.76,0,-.1],"hold")))
        flinch=pulse(f,765,783,817,850)
        if flinch:
            arms["L"]=hands.blend(arms["L"],(flinch,hands.spec(at+[.34,-.009,.212],
                [.65,-1.,-.2],[.57,.83,.15],[.39,-.21,.96],"flat")))
            arms["R"]=hands.blend(arms["R"],(flinch,hands.spec(at+[-.036,-.108,.245],
                [-.25,-1.,-.2],[.45,.69,.36],[-.24,.32,-.82],"cup")))
    hands.repose(p, arms, ankles)
    if "phone" in p:
        # Carry the set from the wrist even at the limit of arm reach.
        p["phone"] = p["P"]["wrist."+side]+up@[.035 if side=="L" else -.035,.076,-.042],up
    if k=="M":
        if f>=165:
            p["gun"]=(p["P"]["wrist.R"]+R@[.148,-.062,-.008],R)
    return p
