"""Acting and inverse kinematics on the 30-frame edit."""
from math import sin, pi
import numpy as np
from model import A, rx, ry, rz, mix
from ensemble import hands
from directions import COLUMNS
import marv_pistol

BUZZ = 236
PEEL = 263
PHONE = 351
TURN = 1262


def inputs():
    return ["episodes/part27/PROMPT.md"] + marv_pistol.inputs() + ["library/vehicles/pink_coupe/v1/"+name for name in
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


def base(k,f,events,speech):
    d = dict.fromkeys(COLUMNS,0.)
    x = dict(M=-.265,G=.260,B=0.)[k]
    breath = sin(f*.055+"MGB".index(k)*1.73)
    d.update(x=x,z=dict(M=-.35,G=.25,B=0.)[k],y=.954,bx=1.5+breath,ly=.88,ry=.88,lx=x+.25,rx=x-.25,lz=.15,rz=.14)
    def q(*pts):
        return keys(f,*pts)
    def beat(a,b,c,d):
        return pulse(f,a,b,c,d)
    if k=="M":
        pocket=beat(252,291,378,417)
        flinch=beat(648,672,696,736)
        affront=beat(788,827,865,947)
        cold=beat(1165,1197,1438,1511)
        d.update(hips=5,by=6-11*pocket-7*flinch+8*affront,
                 yaw=q((38,19),(75,32),(102,27),(138,20),(211,15),(243,17),(274,5),
                       (324,7),(371,9),(405,-6),(437,-10),(465,-3),(527,-8),(561,3),
                       (580,8),(641,4),(664,-6),(686,-6),(715,21),(755,15),
                       (823,6),(851,19),(878,26),(914,10),(975,-5),(1021,3),
                       (1067,9),(1158,10),(1194,-4),(1215,-8),(1291,-12),(1331,1),
                       (1350,2),(1441,-6),(1470,-3),(1507,-10),(1542,1),(1575,3)),
                 gazeX=q((38,23),(79,23),(95,19),(121,24),(240,20),(253,8),(367,0),
                         (388,-12),(448,-7),(462,7),(534,3),(555,12),(625,9),(651,-7),
                         (681,-5),(696,22),(732,18),(808,3),(831,17),(888,16),(903,-9),
                         (980,-10),(1008,9),(1051,14),(1161,16),(1177,-8),(1260,-6),
                         (1299,8),(1344,6),(1435,1),(1457,-8),(1514,-7),(1530,6),(1584,5)),
                 gazeY=-16*pocket+4*flinch-7*beat(1436,1455,1502,1523),
                 pitch=1+.7*breath+17*pocket-6*flinch-3*affront+4*beat(1423,1463,1504,1543),
                 roll=3*pocket-5*flinch+6*affront-4*cold+3*beat(1491,1524,1566,1585),
                 bx=1.3+breath+4*pocket-6*flinch+4*affront+2*cold,bz=1.2+3*pocket-3*flinch+2*cold,
                 brow=.14+.34*beat(91,104,122,137)+.33*beat(240,253,270,291)
                      +.49*beat(538,562,588,603)+.85*beat(642,659,720,752)
                      +.60*affront+.48*beat(989,1007,1035,1056)+.22*cold+.29*beat(1526,1543,1566,1584),
                 smile=-.28*beat(501,546,594,620)-.55*beat(648,675,922,969)-.43*cold
                       -.24*beat(1455,1491,1571,1587))
    elif k=="G":
        listening=beat(918,968,1065,1093)
        alarm=beat(1250,1277,1304,1338)
        glare=beat(241,279,418,446)+beat(800,845,914,938)
        d.update(hips=-6,by=-6-4*glare+7*listening,
                 yaw=-11*beat(25,38,48,60)+7*beat(48,66,258,295)+q((37,5),(55,-10),(80,-19),(117,-25),(141,-20),(163,-5),(182,16),(212,6),
                       (238,9),(276,-27),(308,-29),(325,-9),(350,-25),(405,-29),(577,-4),
                       (729,-18),(842,-32),(870,-24),(896,-30),(914,-17),(965,18),(1041,24),
                       (1073,6),(1095,-20),(1122,-24),(1183,10),(1269,19),(1288,8),(1304,-19)),
                 gazeX=q((38,22),(54,-12),(79,-21),(137,-22),(161,21),(226,18),
                         (245,-23),(301,-24),(316,17),(332,-23),(410,-18),
                         (710,-14),(830,-26),(894,-23),(907,20),(1048,22),(1072,-22),
                         (1113,-24),(1172,19),(1284,20),(1293,-22),(1307,-26)),
                 gazeY=-13*beat(234,252,277,302)-17*listening-12*beat(1249,1261,1284,1297),
                 pitch=1+.78*breath+3*glare+8*listening+5*alarm,roll=-3*glare+5*listening-3*alarm,
                 bx=1+breath+4*glare+3*listening+2*alarm,bz=-1+3*glare-3*listening,
                 smile=-.35*glare-.31*listening-.43*alarm,
                 brow=.14+.33*beat(138,175,201,222)+.63*beat(237,256,280,315)
                      +.32*glare+.56*beat(1051,1072,1119,1147)+.83*alarm)
    else:
        worry=beat(1275,1348,1422,1461)
        d.update(by=-11,yaw=-5+6*worry+q((480,0),(517,-6),(544,-1),(589,3),(612,0),(649,-4),
                         (750,-3),(809,6),(943,0),(972,-6),(1117,3),(1155,-3),(1219,1),
                         (1241,4),(1291,-1),(1367,-5),(1400,3),(1440,4)),
                 pitch=1+.58*breath+q((485,5),(502,0),(515,-3),(535,2),(548,1),
                         (595,3),(630,-1),(755,3),(798,-2),(926,6),(954,1),(989,3),
                         (1137,3),(1166,-2),(1216,0),(1231,-3),(1249,2),(1367,1),(1409,4),(1447,1)),
                 gazeX=-4-8*beat(915,940,951,970)+4*worry,roll=2+4*beat(1128,1155,1178,1223)+2*worry,
                 smile=.21*beat(485,503,536,552)+.31*beat(733,758,809,848)
                      +.30*beat(923,950,978,1001)+.42*beat(1119,1148,1241,1289)-.36*worry,
                 brow=.31*beat(485,508,540,557)+.34*beat(599,619,642,679)+.20*beat(943,966,989,1020)
                      +.41*beat(1213,1224,1249,1256)+.41*worry+.32*beat(1404,1417,1437,1458))
    return list(d.values())


def call(p,side,amount):
    # The wrist and receiver travel together around a single rigid frame.
    s = 1 if side=="L" else -1
    head = p["R"]["head"]
    up = head @ ry(s*87) @ rz(-s*23)
    near = p["H"] + head @ [s*(.105 if s==1 else .112),-.052,.039]
    at,R,arc = near,up,0.
    if amount<1:
        phase=ease(amount,.10,.94)
        arc=1-ease(amount,.78,1.)
        R = head @ ry(87+36*(1-phase)) @ rz(132-155*phase)
        low = p["origin"]+[.226,-.041,.18]
        at = mix(low,near,amount)+A([.011+.043*ease(amount,.5,.78),-.032,.297])*sin(pi*amount)
    wrist = at+R@[-s*.035,-.076,.042]
    arm = hands.spec(wrist,[s*(.21+.71*arc),-1.,.94-.28*arc],
                     R@[s*.64,.74,0],-R[:,2],"lap")
    # Rest the fingertips against the back while the thumb supports the edge.
    arm["curl"] *= .14
    return arm,at,R


def raised(p,k,f):
    # Mirror the two grips so the silhouettes sit outside the pair.
    s=-1 if k=="M" else 1
    mirror=np.diag([-s,1.,1.])
    fall=ease(f,279,384) if k=="M" else 0.
    sink=ease(f,666,775) if k=="M" else 0.
    breath=sin(.055*f+(k=="G")*1.73)
    a=7*fall-2*sink+.6*breath
    h=-.133*fall-.226*sink+.004*breath
    Q=rx(3) @ rz(7+a) @ ry(-42) @ rz(90)
    R=mirror @ Q @ np.diag([1.,1.,-s])
    if k=="G":
        W=p["origin"]+A([.206,.587+h,.284+.017*pulse(f,935,977,1044,1069)])
    else:
        W=p["origin"]+A([-(.176+.053*fall+.046*sink),.608+h,
                          .295+.04*fall+.06*sink+.024*pulse(f,226,253,300,347)])
    D=mirror@Q
    gun=hands.spec(W,[s*(.88-.33*fall-.54*sink),-1.,-.42-.32*fall],R[:,0],s*R[:,2],"wheel")
    gun["curl"][0]=[-15,5,6]
    off=hands.spec(W+D@[-.003,-.095,-.107],[-s*.9,-.44+.225*pulse(f,96,130,208,226) if k=='G' else -.22,1.],
                   D@[.86,-.04,.51],D@[-.35,.55,.81],"cup")
    return gun,off,R,D


GRIPS={"M":[.158,-.060,-.029],"G":[.163,-.055,-.030]}


def solve(k,row,f):
    p=hands.body(dict(zip(COLUMNS,row)),f)
    if k=="B":
        side="R"
        phone,at,up=call(p,side,1.)
        arms={"L":hands.hang(p,1),"R":phone}
    else:
        gun,off,R,D=raised(p,k,f)
        primary,brace=("R","L") if k=="M" else ("L","R")
        if k=="M":
            p["arch"]=.78*pulse(f,644,661,720,758)+.54*pulse(f,797,823,854,897)
            side="L"
            phone,at,up=call(p,side,ease(f,PHONE,414))
            off=hands.blend(off,(ease(f,PEEL,331),hands.hang(p,1),[.148,.075,.085]))
            off=hands.blend(off,(ease(f,331,PHONE),phone,[.013,0,.04]))
        arms={primary:gun,brace:off}
    hands.repose(p,arms)
    if k=="B" or (k=="M" and f>=PHONE):
        p["phone"]=p["P"]["wrist."+side]+up@[.035 if side=="L" else -.035,.076,-.042],up
    if k!="B":
        p["gun"]=p["P"]["wrist."+primary]+D@GRIPS[k],R
    return p
