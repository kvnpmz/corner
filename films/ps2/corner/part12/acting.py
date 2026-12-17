"""Frame numbers are those of the once-conformed board. Acting anchors are collars."""
from company import *
from functools import lru_cache
carry=json.load(open('part12/reference/continuity.json'))
B=json.load(open('part12/shots.json'))
N=B['frames']
shots=B['shots'];start={s['id']:s['start'] for s in shots}
cut=[s for s in shots for i in range(s['duration'])]
events=json.load(open('part12/performance.json'))
art=json.load(open('part12/articulation.json'))
t={e['id']:e['start'] for e in events}
end={e['id']:e['end'] for e in events}
columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat travel gait pocket brace".split()
def eye(row):
    return row[:3]+rot(*row[3:6])@[0,.027,0]+rot(*row[6:9])@[.0019,.046,.070]
def target(row,point):
    local=rot(*row[6:9]).T@unit(point-eye(row))
    return np.degrees([np.arctan2(local[0],local[2]),np.arcsin(local[1])])+[-1.3,-7]
def window(f,l,m,n,o):return ease(f,l,m)-ease(f,n,o)
def line(f,*ks):return keys(f,ks)[0]
def chair_at(f):
    if f<116:return A([.813,.26*ease(f,98,120),14.66+.22*ease(f,91,119)])
    return keys(f,[(116,-.754,.249,-1.47),(133,-.48,0,-1.29),(1081,-.48,0,-1.29),(1095,-1.188,.21,-.941),(1111,-1.396,0,-.831)])
def lip(r,w):
    return r[:3]+rot(*r[3:6])@[0,.027,0]+rot(*r[6:9])@([0,-.025,.1235] if w=='B' else [-.002,-.021,.1045])
def kissrow(w,f):
    s=-1 if w=='B' else 1
    u=window(f,28,47,63,76)
    r=np.zeros(23)
    r[3:6]=[4+11*u,-s*83,s*1]
    r[6:9]=[-17*u,-s*90,0]
    r[:3]=A([-.26+s*.153*(1-u),1.557+.014*s*(1-u),16.01])-lip(r,w)
    r[13:16]=[.5*(1-u),window(f,33,45,63,74),.17]
    return r
paths={
'M':[(116,-1.105,-1.305,85),(151,-1.0,-1.285,64),(198,-.974,-1.12,47),(267,-.97,-.45,27),(324,-.56,.014,60),(354,-.55,.147,74),(385,-.438,.579,170),(421,-.24,.835,395),(452,-.26,.824,411),(494,-.31,.805,425),(532,-.18,.805,433),(563,-.12,.825,426),(647,-.14,.757,423),(705,-.092,.807,411),(765,.023,.8,360),(787,.103,.696,310),(805,.12,.438,295),(829,.175,.123,325),(874,.09,.04,332),(919,.071,.016,304),(954,.035,.01,297),(1006,0,0,272),(1145,0,0,268),(1199,-.08,0,285),(1219,0,0,340),(1234,.025,.02,360),(1294,.025,.02,360),(1326,.055,.012,363),(1346,.212,-.025,366),(1361,.169,.018,354),(1380,.381,-.045,376),(1399,.485,.08,402),(1424,.714,.04,440),(1443,.77,.007,402),(1472,.75,.062,393),(1555,.666,.127,363),(1603,.563,.142,331),(1655,.539,.173,310),(1704,.54,.174,304),(1747,.54,.174,302),(1770,.521,.183,267)],
'D':[(116,-.42,-.968,0),(134,-.44,-1.05,0),(153,-.48,-1.25,0),(1041,-.48,-1.25,0),(1071,-.49,-.91,-8),(1097,-.704,-.67,-49),(1127,-.76,-.675,-48),(1198,-.716,-.64,-49),(1312,-.514,-.737,25),(1429,-.229,-.628,31),(1538,.12,-.559,29),(1608,.258,-.321,31),(1649,.211,-.36,26),(1697,.135,-.571,26),(1724,.053,-.88,26),(1743,-.081,-1.26,26),(1770,-.21,-1.89,26)],
'Y':[(116,.004,-.094,9),(210,.004,-.094,11),(256,.029,-.107,56),(284,.028,-.106,54),(305,.015,-.115,-1),(345,-.035,-.028,-45),(380,.098,.244,-25),(419,.268,.656,-54),(486,.245,.696,-66),(553,.211,.8,-71),(630,.218,.776,-69),(700,.254,.884,-91),(753,.337,.827,-78),(793,.735,.79,-59),(864,1.08,1.16,-56),(1000,1.746,1.42,-64),(1395,2.38,1.12,-80),(1483,2.265,.58,-65),(1621,2.231,.596,-66)],
'G':[(116,-2.16,-.835,48),(446,-2.01,-.375,49),(547,-1.282,.87,94),(584,-.662,1.38,104),(616,-.021,1.215,173),(638,-.401,1.246,154),(671,-.672,1.096,121),(717,-.76,1.12,94),(766,-.962,.821,108),(852,-1.22,.66,92),(970,-.998,.656,126),(1007,-1.001,.633,115),(1063,-.636,.861,111),(1193,-.63,.992,133),(1267,-1.04,.697,111),(1424,-.79,.15,77),(1588,-.45,.177,75),(1655,-.135,.19,63),(1713,-.123,.191,60),(1770,-.14,.213,62)],
'Q':[(116,-2.63,-.677,71),(631,-2.06,-.382,68),(712,-1.172,.119,55),(753,-.573,.432,48),(776,-.424,.617,57),(803,-.363,.464,74),(830,-.324,.08,68),(878,-.392,.023,51),(920,-.479,-.015,54),(976,-.518,.055,41),(1009,-.562,.028,28),(1028,-1.068,.022,72),(1053,-2.25,0,89),(1082,-3.23,0,89),(1159,-3.23,0,89),(1172,-2.88,0,90),(1182,-2.23,0,90),(1193,-1.384,0,90),(1204,-.751,.098,48),(1217,-.442,.347,0),(1328,-.426,.352,0),(1438,1.39,0,-12)],
'H':[(116,1.37,-1.587,-12),(290,1.37,-1.587,-10),(397,1.19,-1.278,-38),(680,1.392,-1.447,-28),(824,1.402,-1.391,-48),(857,1.358,-1.218,1),(1021,1.359,-1.301,8),(1204,1.44,-1.986,26),(1468,1.51,-1.988,24)],
'B':[(116,.717,-1.43,17),(306,.754,-1.416,32),(416,.624,-1.219,49),(791,.796,-1.341,58),(835,.923,-1.212,37),(942,.835,-.947,7),(1142,.962,-1.34,13),(1316,1.377,-1.097,43),(1418,1.58,-.832,37),(1467,1.71,-.623,31)],
'P':[(116,2.136,-.41,-47),(828,2.291,-.21,-45),(1115,2.16,-.201,-36),(1423,2.112,-.232,-38),(1447,2.156,-.121,-46),(1490,2.175,-.207,-56)],
'X':[(116,-1.095,-2.55,-4)],'S':[(116,-1.76,-2.55,9)],
'T':[(116,4.52,-1,283)],'J':[(116,-2.63,-3.89,0)],'E':[(116,-1.32,-3.92,0)]}
dancers='IKNVRLFOCAW'
pairs=[(-3.33,-.74),(-2.32,1.59),(2.914,-1.069),(2.85,1.52),(.0,-3.33),(-4.68,.22)]
def floor(w,f):
    if w in dancers:
        j=dancers.index(w);s=1 if j%2 else -1
        x,z=pairs[j//2]
        cycle=2*pi*(f+14*j)/120
        swap=window(f,465,570,900,1005) if j in (4,6) else 0
        if swap:
            other=pairs[3 if j==4 else 2]
            x=mix(x,other[0],swap)+(.414 if j==4 else -.412)*sin(pi*swap)
            z=mix(z,other[1],swap)
        a=cycle*.5+j%2*pi+j//2*1.03+swap*(1 if j==4 else -1)*(1.03+28*pi/120)
        x,z,yaw=float(x+.337*sin(a)),float(z+.337*cos(a)),180+np.degrees(a)
        if j<2:
            q=ease(f,113,159)
            pl= A([-1.024-.9*q,-.918+.749*q,120+122*q]) if j==0 else A([-.146+.935*q,-.765+.712*q,271+157*q])
            x,z,yaw=mix(pl,[x,z,yaw],ease(f,160,301))
        return x,z,yaw
    x,z,yaw=keys(f,paths[w])
    if w in 'MY' and 389<f<762:
        a=(f-392)*pi/15
        h=window(f,390,428,729,767)
        x+=.053*sin(a)*h;z+=.087*cos(a)*h
        yaw+=7*sin(a)*h
        if w=="M":yaw-=38*window(f,605,663,717,751)
    return x,z,yaw
def refclip(w,name,v,n):
    i=round(min(1,max(0,v))*n)
    return clip(w,name,i)
def sitcurve(w,f,a,up=False):
    if not a<f<a+23:return float(f<=a if up else f>=a+23)
    k='StandUp' if up else 'SitDown'
    y=refclip(w,k,(f-a)/23,44)[0,1]
    bot,top=sorted([clip(w,k,i)[0,1] for i in (0,44)])
    return float(np.clip((top-y)/(top-bot),0,1))
def held(f):return window(f,1198,1217,1395,1439)
def wedding(f):return window(f,830,856,959,991)
def hop(f):return .156*max(0,1-((f-984)/8)**2)
def torso(w,f):
    x,z,yaw=floor(w,f);sit=0;pitch=roll=0
    y=heights[w]+.004*sin(f*.092+ord(w))
    if w in 'XS':sit=1
    if w=='H':
        sit=1-ease(f,197,215)+window(f,280,302,332,359)
        y-=.147*pulse(f,836,9)+.054*pulse(f,854,7)
    if w=='B':
        x,y,z=A([x,y,z])+A([-.194,-.161,0])*window(f,294,318,323,350)
    if w=='D':
        z-=.131*pulse(f,1083,7)
        z+=.066*window(f,1587,1608,1633,1656)
        sit=sitcurve(w,f,131)-1+sitcurve(w,f,1046,True)
        y-=.088*window(f,1579,1603,1642,1662)
        pitch=21*window(f,1579,1603,1642,1662)+9*pulse(f,1073,11)
        roll=-7*pulse(f,134,9)
    if w=='G':
        y-=.392*pulse(f,614,15)+.115*window(f,1640,1665,1697,1718)
        pitch=29*pulse(f,614,15)+12*window(f,1637,1661,1707,1731)
    if w=='M':
        pitch=13*window(f,115,118,134,151)+14*window(f,528,562,697,724)+9*window(f,1154,1189,1218,1235)
        roll=10*pulse(f,538,6)+7*pulse(f,1357,12)-11*pulse(f,1408,11)
        y+=hop(f)-.082*pulse(f,974,6)-.071*pulse(f,994,5)-.119*pulse(f,537,6)
        y-=.124*window(f,1150,1192,1205,1222)+.174*pulse(f,1219,7)
        y-=.08*pulse(f,1352,8)+.119*pulse(f,1380,8)+.421*window(f,1403,1438,1633,1676)+.19*ease(f,1756,1772)
        sit=.52*window(f,1405,1438,1633,1678)+.22*ease(f,1755,1772)
    if w in 'MYQ' and 360<=f<942:
        strength=window(f,360,400,908,942)
        y+=strength*.033*sin(f*pi/15)
        roll+=strength*6*sin(f*pi/15+.73)
    if w in 'YM' and 516<f<734:
        roll+=window(f,516,556,695,734)*(11 if w=='Y' else -10)*sin(f*pi/15)
        pitch+=window(f,516,556,695,734)*(4 if w=='Y' else -8)*cos(f*pi/15)
    if w in 'MQ' and 786<=f<919:
        q=window(f,786,801,902,919);y-=.061*q*pulse(f,813,7)
        pitch+=(9 if w=='Q' else -12)*q*cos((f-813)*pi/30)
    if w in dancers:
        y+=.029*sin((f+ord(w))*pi/15);roll=6*sin(f*pi/30+ord(w))
    if w in 'JE':
        y+=.184+.021*sin(f*pi/7.5);pitch=9+4*sin(f*pi/15)
    if w=='M' and 364<f<422:
        y+=.6*(refclip(w,'Turn',(f-364)/58,36)[0,1]-.78)
    if w=='Q':
        pitch+=23*window(f,1050,1081,1175,1201)
        y-=.259*window(f,1044,1083,1159,1171)
        y+=.061*abs(sin((f-1160)*pi/8))*window(f,1159,1165,1194,1202)
        if f>=1198:
            h=held(f);drop=ease(f,1395,1439)
            m=movement('M',f)
            piv=ease(f,1378,1420)
            P=m[:3]+rot(0,72*piv)@[-.544,.029+.033*pulse(f,1241,23)+.053*pulse(f,1284,24),.327]
            P+=A([.156,0,-.53])*piv
            result=mix([x,y,z],P,h)
            result=mix(result,[1.39,1.112+.014*sin(f*.139),0],drop)
            result[1]+=.16*pulse(f,1207,7)-.068*pulse(f,1439,5)
            return [*result,0,yaw*(1-h)*(1-drop)+h*(24+5*piv)-15*drop,58*h,drop]
    if w=='B' and 830<f<991:
        h=wedding(f)
        anchor=movement('H',f)[:3]+[-.411,.012,.303]
        return [*mix([x,y,z],anchor,h),0,yaw*(1-h),64*h,0]
    if w!='M':y=mix(y,1.217,sit)
    return [x,y,z,pitch,yaw,roll,sit]
looks={
'M':[(116,'seat'),(139,'D'),(177,'Y'),(390,'D'),(406,'Y'),(634,'G'),(750,'Q'),(851,'B'),(879,'Q'),(1074,'D'),(1147,'Q'),(1207,'arms'),(1286,'Q'),(1395,'tier'),(1456,'Q'),(1561,'Y'),(1590,'D'),(1650,'G'),(1751,'D')],
'G':[(116,'M'),(735,'Q'),(766,'M'),(960,'Q'),(1008,'spec'),(1042,'M'),(1330,'tier'),(1406,'M')],
'Y':[(116,'H'),(195,'floor'),(237,'H'),(298,'M'),(748,'Q'),(797,'M'),(1466,'Q'),(1556,'M')],
'Q':[(116,'Y'),(768,'M'),(827,'shoes'),(919,'M'),(984,'G'),(1014,'M'),(1205,'floor'),(1243,'M'),(1386,'tier'),(1461,'M'),(1544,'Y'),(1608,'D')],
'D':[(116,'heel'),(133,'Y'),(153,'M'),(172,'Y'),(362,'M'),(1031,'Q'),(1072,'M'),(1109,'Q'),(1222,'M'),(1430,'tier'),(1514,'M')],
'B':[(116,'Y'),(201,'H'),(1373,'tier'),(1440,'P')],
'H':[(116,'Y'),(289,'B'),(1228,'M')],'P':[(116,'Y'),(710,'M'),(1357,'tier'),(1455,'B')],
'X':[(116,'S'),(188,'Y'),(470,'S'),(946,'M')],'S':[(116,'X'),(172,'Y'),(396,'X'),(918,'M')]}
def aimpoint(key,f):
    marks={'heel':A([-.351,.107,-.76]),'seat':chair_at(f)+[0,.62,0],'floor':A([-.264,1.51,2.4]),'spec':A([-.764,1.28,.389]),'tier':A([1.397,1,0]),'arms':A([.041,1.439,.357]),'shoes':A([2.24,1.05,-.91])}
    return marks[key] if key in marks else movement(key,f)[:3]+[0,.07,.04]
def watching(w,f):
    prev=None
    for i,k in looks.get(w,[]):
        if i>f:break
        before=prev;prev=k;last=i
    return (prev,before,last) if prev else (None,None,0)
@lru_cache(None)
def movement(w,f):
    if f<116:
        if w in 'BH':return kissrow(w,f)
        r=A(carry['actors'].get(w,[-2.2 if w=='Q' else -1.53,1.56,16.91,0,155,0,0,149,0,0,0,0,0,.4,0,.1,0,-6,0,0,0,0,0]),float)
        if w=='M':
            sit=sitcurve('M',f,0,True)
            h=ease(f,0,22);reach=ease(f,76,97)
            r[:9]=mix(r[:9],[1.365,1.568,14.964,1,-29,0,-6,-53,4],h)
            r[1]=mix(1.568,carry['actors']['M'][1],sit)+.061*pulse(f,20,7)
            r[18]=sit
            r[3]+=14*sin(h*pi)
            r[:9]=mix(r[:9],[1.14,1.391+.128*ease(f,98,115),14.9,19,-110,-3,31,-121,-6],reach)
            r[13:16]=[.795+.27*h,pulse(f,69,2),.175+.6*pulse(f,7,5)]
        elif w=='G':
            r[7]=mix(r[7],-64,ease(f,52,68));r[6]-=13*ease(f,52,68)
            r[13]-=.65*ease(f,56,72)
        elif w=='P':r[:9]=[-.498,1.624,16.641,0,180,0,12,181,0]
        if w in art:r[9:13]=art[w][f]
        return r
    r=np.zeros(23)
    x,y,z,pitch,yaw,roll,sit=torso(w,f)
    r[:9]=[x,y,z,pitch,yaw,roll,3+1.5*sin(f*.075+ord(w)),yaw,roll*.39]
    r[18]=sit;r[21]=1
    if w=="Q" and 1217<=f<1395:r[5]+=2.9*sin(f*.14)
    r[13]=.45+.13*sin(f*.083+ord(w));r[15]=.18+.09*cos(f*.086)
    if w in art:r[9:13]=art[w][f]
    if w=='M':
        r[13]=line(f,(116,.87),(160,.93),(188,.12),(290,.16),(348,.51),(411,1),(457,.43),(534,.13),(573,.68),(626,.18),(696,.04),(774,.65),(815,.21),(889,.51),(923,.97),(974,1),(1011,.21),(1049,.02),(1203,.12),(1244,.86),(1283,.62),(1307,1.11),(1364,.85),(1403,.04),(1470,.01),(1546,.29),(1610,.46),(1659,1.04),(1709,.97),(1747,.84),(1770,.41))
        r[15]+=.62*sum(pulse(f,j,11) for j in [183,439,536,617,741,779,927,1032,1145,1294,1377,1601,1757])
    if w=='D':
        r[13]=line(f,(116,.14),(137,.51),(152,.06),(221,.12),(322,.65),(739,.29),(1068,.08),(1118,.44),(1156,.93),(1441,.17),(1597,.06),(1625,.12),(1641,.64),(1714,.47),(1770,.58))
        r[15]+=.51*pulse(f,154,9)+.36*pulse(f,1139,16)+.45*pulse(f,1629,11)
    if w=='G':
        r[13]=.07+.19*pulse(f,1018,11)+.28*ease(f,1684,1760);r[15]+=.55*window(f,605,615,681,707)+.7*pulse(f,1414,29)
    if w=='Q':
        r[13]=.38+.45*pulse(f,885,20)+.53*window(f,1207,1228,1361,1413)+.42*pulse(f,1569,25)
        r[15]+=.49*pulse(f,879,21)+.43*pulse(f,1406,15)
    if w=='Y':r[13]=.71+.28*sin(.043*f);r[15]+=.49*pulse(f,271,17)
    if w=='H':r[13]=.28+.78*window(f,199,210,270,300)+.47*wedding(f)
    j=ord(w)
    r[14]=max([pulse(f,i,2) for i in range(149+j%43,N,112+j%45) if abs(f-i)<7]+[0])
    if w=='D' and f>1600:r[14]=pulse(f,1625,2)
    if w=='M' and 1280<=f<1350:r[14]=pulse(f,1306,2)
    return r
@lru_cache(None)
def expression(w,f):
    r=movement(w,f).copy()
    if f<116:
        if w=="M" and f>0:r[16:18]=mix(r[16:18],np.clip(target(r,aimpoint('B' if f<79 else 'seat',f)),[-30,-33],[30,17]),ease(f,0,7))
        if w=='G' and f>52:r[16:18]=mix(r[16:18],np.clip(target(r,eye(movement('M',f))),[-32,-32],[32,17]),ease(f,52,64))
        return r
    k,prev,last=watching(w,f)
    if k:
        origin=r[:3]+[0,.07,.012]
        def angles(key):
            u=unit(aimpoint(key,f)-origin)
            yaw=np.degrees(np.arctan2(u[0],u[2]))
            pitch=-np.degrees(np.arcsin(u[1]))
            delta=(yaw-r[4]+180)%360-180
            if w=='M' and 355<=f<426 and key=='Y':
                delta=mix(delta,34.,window(f,359,379,410,424))
            if w=='M' and key=='D' and 403<=f<426:delta=-112
            if w=='P' and key=='B':delta=-abs(delta)
            if w=='D' and key=='tier':delta=max(-103,min(103,delta))
            if w=='B' and key=='H' and f>780:delta=74
            if w=='Q' and 1210<f<1254 and key=='floor':delta=46
            if w=='M' and 1207<f<1297 and key=='arms':delta=12
            return A([.71*np.clip(pitch,-46,45),r[4]+np.clip(delta*.83,-72,72)])
        v=angles(k)
        if prev and f<last+11:v=mix(angles(prev),v,ease(f,last,last+11))
        r[6:8]=v
        r[6]+=1.7*sin(.126*f+ord(w))+r[9]*2.33
        r[8]+=4*sin(.072*f+ord(w))
        if w=='Q':r[8]-=held(f)*7
        if w=='M':
            r[6]-=10*pulse(f,1301,12)
            r[8]+=11*window(f,527,558,593,627)+8*pulse(f,1315,15)
        gaze=target(r,aimpoint(k,f))
        if prev and f<last+4:gaze=mix(target(r,aimpoint(prev,f)),gaze,ease(f,last,last+4))
        r[16:18]=np.clip(gaze,[-32,-32],[32,15])
    return r

def motion(w,f):
    r=expression(w,f).copy()
    if f<116:return r
    k,prev,last=watching(w,f)
    if k and len(k)==1:
        aim=eye(expression(k,f))
        v=ease(f,last,last+5) if prev else 1
        g=target(r,aim)
        r[16:18]=mix(r[16:18],np.clip(g,[-32,-32],[32,15]),v)
    return r
