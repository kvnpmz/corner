from linen import *
from roster import order
B=json.load(open('part13/shots.json'))
N=B['frames']
shots=B['shots'];start={s['id']:s['start'] for s in shots}
cut=[s for s in shots for i in range(s['duration'])]
events=json.load(open('part13/performance.json'))
art=json.load(open('part13/articulation.json'))
columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat".split()
def window(f,a,b,c,d):return ease(f,a,b)-ease(f,c,d)
def line(f,*ks):return keys(f,ks)[0]
def local(r,p):return r[:3]+rot(*r[3:6])@p
def face(r,p):return local(r,[0,.027,0])+rot(*r[6:9])@p
def eye(r):return face(r,[0,.051,.085])
def up(w,f):
    return ease(f,272,312)*.39+.61*ease(f,*((479,506)if w=='M' else (389,449)))
def stand(w,f):
    i=int(np.clip(f-839-(w=='G')*3,0,36))
    return min(1,max(0,(clip(w,'StandUp',i)[0,1]-.236)/.514))
def wake(w,f):
    s=1 if w=='M' else -1
    sit=up(w,f)
    u=ease(f,4,30)
    c=clip(w,'SitRearLean',f%61)
    roll=8 if s>0 else -31+42*u
    pitch=-87+sit*85
    R=rot(0,turn(f))
    hip=A([s*(.261+.035*sit),1.203,-.125])
    r=rot(pitch,0,roll*.29*(1-sit))
    H=hip+r@[0,.605,.023]
    H[1]+=(c[0,1]-.674)*1.35+.028*(1-sit)
    H[0]+=s*(-.072*ease(f,-5,14)+.081*ease(f,54,186))
    if s<0:H[0]-=.082*(1-u)
    if s>0:
        yaw=line(f,(0,-27),(10,-43),(29,-23),(68,-13),(116,-34),(134,7),(175,-14),(272,-26),(298,-52),(343,-49),(427,-8),(464,-20),(486,7),(504,3),(528,-3),(547,31),(576,32),(616,23),(631,17),(646,-56),(789,-45),(815,1))
        tilt=line(f,(0,-5),(6,6),(15,24),(36,7),(106,11),(136,-3),(273,6),(298,8),(326,4),(445,9),(471,2),(508,39),(531,37),(550,5),(585,4),(602,13),(618,5),(646,-2),(771,6),(815,11))
        lean=6*pulse(f,13,8)-6*pulse(f,652,24)
    else:
        yaw=line(f,(0,-61),(30,28),(76,13),(120,32),(149,-9),(189,32),(213,39),(268,15),(349,46),(384,18),(424,53),(468,40),(500,2),(546,22),(597,27),(643,57),(691,16),(815,-3))
        tilt=line(f,(0,3),(29,11),(67,8),(106,3),(152,18),(196,11),(227,15),(338,7),(362,13),(407,6),(458,17),(506,32),(552,6),(632,8),(670,1),(819,14))
        lean=roll*(1-sit)+4*sin(f*.048)
    Q=R@rot(pitch*.84)@rot(0,yaw,0)@rot(tilt,0,lean*.51)
    return R@H,R@r,Q
def boys(w,f):
    s=1 if w=='M' else -1
    if f<818:return wake(w,f)
    rise=stand(w,f)
    around=ease(f,1239,1334)
    together=ease(f,1322,1366)
    down=window(f,1392,1427,1476,1502)
    x,z=keys(f,[(818,.27,s*.26),(846,1.13,s*.18),(875,1.318,.002),(1230,1.328,-.016),(1286,1.233,-.593),(1326,.566,-.957),(1368,.292,-.964),(1480,.301,-.948),(1506,1.27,-.937),(1531,1.48,.35),(1559,.835,1.411),(1583,.386,1.57)])
    if w=='M' and f>1480:x,z=.301,-.948
    angle=-s*(84-84*around+24*together-23*down)
    if f>1480 and s<0:angle=line(f,(1480,1),(1497,-65),(1512,0),(1544,28),(1598,22))
    squat=ease(f,1550,1588) if s<0 else 0
    bend=window(f,856,878,946,981)*41+down*46+7+17*squat+window(f,1247,1279,1356,1382)*14
    bend-=18*window(f,886,905,936,952) if s<0 else 0
    if f<874:bend+=21*pulse(f,845,10)
    R=rot(0,angle)@rot(bend,0,1.9*sin(.057*f))
    H=A([x*s,1.153+.121*rise-.433*squat,z])+R@[0,.61,.02]
    H[1]+=.008*sin(.113*f)-.112*down-.122*window(f,860,878,947,978)
    if s<0:
        yaw,dip=keys(f,[(831,92,22),(885,83,54),(899,34,18),(920,28,14),(944,42,20),(978,81,39),(987,79,6),(1042,91,8),(1097,81,3),(1145,84,12),(1161,115,43),(1175,53,44),(1185,54,39),(1204,83,5),(1244,82,2),(1270,87,-3),(1310,56,12),(1352,56,8),(1381,53,11),(1417,14,43),(1477,9,43),(1494,-58,0),(1514,12,4),(1538,41,28),(1578,27,17),(1607,20,17),(1646,24,4)])
    else:
        yaw,dip=keys(f,[(831,-76,21),(898,-80,53),(937,-85,41),(984,-91,21),(1081,-87,4),(1110,-75,31),(1129,-79,25),(1144,-89,2),(1195,-85,9),(1215,-79,0),(1240,-86,4),(1291,-74,3),(1336,-54,14),(1364,-60,4),(1394,-59,6),(1412,-12,39),(1479,-8,44),(1498,-26,6),(1536,-10,14)])
    Q=rot(0,yaw)@rot(dip+1.2*sin(f*.21),0,3.9*sin(.058*f)+5*pulse(f,1173,13))
    if f<855:
        h0,r0,q0=wake(w,min(f,838))
        v=ease(f,818,855)
        def blend(a,b):
            return a@Rot.from_rotvec(Rot.from_matrix(a.T@b).as_rotvec()*v).as_matrix()
        H=mix(h0,H,v)
        R=blend(r0,R);Q=blend(q0,Q)
    return H,R,Q
def pose_at(w,f):
    if w in 'MG':return boys(w,f)
    if w=='W':
        u=min(f,1414);a=sin(.181*u)
        return A([-.66+.042*a,1.946+.029*cos(.362*u),-1.705]),rot(6,28,6*a),rot(0,28-31*ease(f,1406,1418))@rot(9+21*ease(f,1404,1415),0,-9*ease(f,1408,1425))
    x,z,yaw=seats[w]
    j=ord(w)
    applaud=window(f,1476+j%7,1491+j%7,1511,1549)
    dx=.018*sin(.074*f+j)
    tilt=-9+2*sin(.072*f+j)
    look=yaw+4*sin(.048*f+j)
    body=0
    if w=='Q':
        body=window(f,1536,1560,1612,1642)*14+window(f,1641,1654,1668,1686)*9
        tilt=line(f,(1528,-15),(1578,-11),(1608,-4),(1624,-9),(1640,-2),(1650,11),(1666,-3),(1693,-4),(1702,-1),(1725,-2),(1752,-4),(1765,-1),(1777,-4))
        look=185+7*window(f,1553,1574,1601,1622)-6*ease(f,1655,1680)
    if w=='Y':
        look=166+line(f,(497,1),(553,-4),(575,9),(589,0),(680,-4),(746,1),(757,-24),(782,-27),(800,1),(932,-6),(1644,-7),(1700,-19),(1738,-16),(1755,4))
        tilt=line(f,(545,-16),(568,-12),(606,-14),(691,-18),(731,-9),(758,-8),(799,-16),(810,-12),(927,-14),(944,-9),(1538,-13),(1642,-6),(1720,-4),(1755,17),(1776,4))
    h=1.147+(.364 if w in 'ICRF' else 0) if w!='Q' else 1.225
    H=A([x+dx,h+.007*sin(.12*f+j)+applaud*(.041+.019*cos(.39*f+j)),z])+rot(0,yaw)@[0,-.021*body/14,.01*body]
    return H,rot(0,yaw)@rot(body,0,2*sin(f*.051+j)),rot(0,look)@rot(tilt,0,4*sin(f*.072+j)+5*pulse(f,571,18))
def expression(w,f):
    j=ord(w)
    bl=pulse((f+17*j)%137,48,2.26)
    sm=.39+.16*sin(f*.127+j);br=.13;gx=4*sin(.055*f+j);gy=0
    if w=='M':
        sm=-.36+.6*window(f,589,604,623,638)+.47*ease(f,1246,1390)
        bl=max(1-ease(f,-1,4),window(f,8,13,34,57),bl if f>71 else 0,.39*window(f,42,58,160,205))
        br=1.44*pulse(f,6,5)-.75*window(f,13,23,129,150)+1.43*pulse(f,518,11)+1.5*pulse(f,645,24)+.55*pulse(f,1121,19)
        gx=-12+20*window(f,125,137,228,287)+18*window(f,478,490,627,638)
        gy=-10*window(f,491,509,538,550)+5*window(f,122,130,170,200)
    elif w=='G':
        sm=-.43+.62*ease(f,1182,1254)
        bl=max(1-.67*ease(f,30,53)-.33*ease(f,112,174),bl if f>98 else 0,.37*pulse(f,183,20))
        gx=line(f,(18,1),(39,14),(147,9),(153,-16),(184,17),(213,11),(1060,9),(1147,4),(1152,17),(1165,15),(1170,-17),(1181,-14),(1194,14),(1396,16),(1417,0),(1550,4))
        gy=7-20*window(f,1143,1156,1186,1195)-17*window(f,1398,1418,1511,1577)
        br=.81*pulse(f,50,19)+.74*pulse(f,201,18)+1.25*pulse(f,426,19)+1.41*pulse(f,1172,29)+.94*pulse(f,1522,10)
    elif w=='Y':
        sm=.47+.46*pulse(f,576,9)+.33*pulse(f,946,16)-.56*pulse(f,811,13)
        bl=max(bl,pulse(f,564,2.36),pulse(f,1750,2.62))
        gx=3-18*window(f,564,570,582,593)-19*window(f,741,750,771,790)-14*window(f,1663,1683,1738,1750)
        gy=6-21*ease(f,1739,1758)
        br=.7*pulse(f,552,16)+.9*pulse(f,793,23)
    elif w=='Q':
        sm=-.24;bl=.43*(1-ease(f,1630,1640))+pulse(f,1657,2.9)+pulse(f,1717,2.5)
        gx=-2+8*window(f,1630,1645,1671,1679)
        gy=6-19*window(f,1633,1646,1658,1666)
        br=-.49+.96*pulse(f,1696,12)+1.17*ease(f,1748,1765)
    elif w=='W':sm=.71-.86*ease(f,1403,1415);br=1.43*pulse(f,1419,11)
    else: sm+=.62*window(f,1476,1488,1515,1547)
    return [sm,min(bl,1.),br,gx,gy]
@lru_cache(None)
def motion(w,f):
    H,R,Q=pose_at(w,f)
    return np.r_[H,Rot.from_matrix(R).as_euler('xyz',degrees=True),Rot.from_matrix(Q).as_euler('xyz',degrees=True),art[w][f] if w in art else [0]*4,expression(w,f),float(w in seats)]
