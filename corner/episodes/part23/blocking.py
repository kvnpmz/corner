"""Keep Your Distance. One moving frame, two end rails. World +Z leads downstairs."""
from functools import lru_cache
from math import sin,cos,pi,asin,degrees,exp
import numpy as np
from model import A,X,Y,Z,rx,ry,rz,norm,mix
from directions import COLUMNS
from ensemble import hands,perform
from ensemble.bones import SIDES

EDGE=3.60
RUN=.39
DROP=.128
JAMB=.47
DEPTH=.075
RAIL=.423
END=1.183
RADIUS=.016
YAW=4.
# The outer edge of a splayed oak shoe touches the return of the casing.
TOUCH_X=(JAMB+.029-1.032*sin(YAW*pi/180))/cos(YAW*pi/180)
KNOCK=-DEPTH-(ry(YAW)@[TOUCH_X,0,1.032])[2]
INCH=.0254
FLIGHT=[1320,1364,1409,1451,1493,1541,1584,1628,1673]
START=-2.06
REST=1.915

# Frame pairs on the original blocking and the dialogue cut. Only the setup
# changes pace. From the match on Marv into the lift every interval is 1:1.
SHIFT=60
POINTS=((0,0),(69,69),(104,94),(134,117),(138,135),(151,235),(157,245),
        (175,263),(233,316),(312,386),(361,421),(365,425),(386,439),
        (415,468),(439,492),(442,495),(480,540))
MARKS,EDIT=zip(*POINTS)
def edit(f):
    return f+SHIFT if f>=480 else int(round(float(np.interp(f,MARKS,EDIT))))
def action(f):
    if f>=480+SHIFT:return f-SHIFT
    if f<=69:return f
    return float(np.interp(f,EDIT,MARKS))


def e(f,a,b):
    t=min(1.,max(0.,(f-a)/(b-a)))
    return t*t*(3-2*t)
def kf(f,*seq):
    for i in range(2,len(seq),2):
        if f<=seq[i]:
            return seq[i-1]+(seq[i+1]-seq[i-1])*e(f,seq[i-2],seq[i])
    return seq[-1]
def bell(f,c,w):
    return exp(-((f-c)/w)**2)
def climb(f,lag=0):
    return sum(e(f,a+6+lag,a+29+lag) for a in FLIGHT)
def floor(z):
    return -DROP*np.maximum(0,np.floor((z-EDGE)/RUN)+1)
def tug(f):
    return kf(f,550,0,573,1,628,.4,719,.4,749,.8,775,.37,822,1,843,.81,884,1,901,.43,925,.15,984,.8,1028,.3,1116,.7,1190,.49,1290,.52,1340,1,1372,.56,1714,.76)

def advance(f):
    if f<750:
        return START+(KNOCK-INCH-START)*e(f,610,736)
    if f<1090:
        return KNOCK-INCH+INCH*kf(f,782,0,822,.31,835,.26,870,.68,881,.67,896,1,941,1,953,.9,978,0)
    if f<1170:
        return KNOCK-INCH-.174*e(f,1092,1128)
    # High initial acceleration, then the two short catch-up steps.
    return KNOCK-INCH-.174+(REST-KNOCK+INCH+.174)*(
        .15*e(f,1170,1196)+.85*e(f,1174,1314))
@lru_cache(None)
def load(f):
    turn=YAW*(1-e(f,1118,1154))
    x=-.029*(1-e(f,1133,1166))-.038*sin(pi*e(f,1124,1166))
    down=climb(f)
    upper=max(0.,climb(f,2)-7.)-.98*e(f,1410,1583)
    pitch=degrees(asin(DROP*(down-upper)/(2*END)))
    z=advance(f)+RUN*down+END*(1-cos(pitch*pi/180))
    rise=e(f,578,624)
    rocking=.68*bell(f,581,6)*(1-rise)
    extra=.014*e(f,575,581)
    if f<581:rocking=degrees(asin(extra/1.032))
    if f<624:
        height=RAIL+extra+(.995-RAIL-.014)*rise
        pitch+=rocking
    else:
        height=.995-.5*DROP*(down+upper)+.010*sin(f*.118)+.004*sin(.46*f)*tug(f)
        height+=.007*sin(f*.87)*tug(f)*e(f,789,850)*(1-e(f,899,907))
        height-=.054*bell(f,1345,7)+.036*bell(f,1188,5)
    Q=ry(turn)@rx(pitch)
    return A([x,height,z]),Q,turn

def rail(f,k,s):
    a=1 if k=='M' else -1
    o,Q,_=load(f)
    return o+Q@[a*s*.246,0,-a*END],Q@ry(0 if a==1 else 180)
def rest(k,f):
    a=1 if k=='M' else -1
    o,Q,yaw=load(f)
    h=o+Q@[0,0,-a*END]
    return h+ry(yaw)@[0,0,-a*.373],yaw+(0 if a>0 else 180)
def stance(k,s,f):
    c,yaw=rest(k,f)
    a=1 if k=='M' else -1
    return c[[0,2]]+(ry(yaw)@[s*.148,0,.060+.034*s])[[0,2]]

# Footprints are fixed. Interpolate only the airborne foot. Each stairs pair travels
# on one tread, the rear sole peels off only once the other boot has taken the load.
@lru_cache(None)
def footprints(k,s):
    shift=0 if k=='G' else 2
    lead=(s>0)==(k=='G')
    out=[]
    def step(a,b,target,d=0):
        out.append((a,b,A([target[0],-d*DROP,target[1]])))
    step(0,1,stance(k,s,480)-(ry(rest(k,480)[1])@[0,0,.146])[[0,2]])
    for i,(a,b) in enumerate([(610,632),(633,655),(656,678),(679,701),(702,720),(721,738),
                              (1094,1123),(1124,1147),(1148,1168)]):
        if (i%2==0)==lead:
            step(a+shift,b+shift,stance(k,s,min(b+10,740 if i<6 else 1169)))
    for i,(a,b) in enumerate(zip([1171,1181,1192,1204,1216,1228,1240,1252,1264,1276,1288,1300],
                                  [1180,1191,1203,1215,1227,1239,1251,1263,1275,1287,1299,1313])):
        if (i%2==0)==lead:
            tgt=stance(k,s,b+6)
            if i>=10:tgt=A([(.15*s if k=='M' else -.15*s),.40 if k=='M' else 3.47])
            step(a+shift,b+shift,tgt)
    for i,a in enumerate(FLIGHT,1):
        start=a+shift+(0 if lead else 18)
        z=3.47+i*RUN if k=='G' else (.40+RUN*i-2*END*(1-cos(asin(DROP*min(7,i)/(2*END)))))
        if k=='M' and i>=7:z=3.35+RUN*(i-7)
        step(start,start+17,[(.15*s if k=='M' else -.15*s),z],i if k=='G' else max(0,i-7))
    return out

def boot(k,s,f):
    if f<480 or k=='R':
        x,y,z,yaw=mark(k,f)
        if k=='R':
            if f>=480:
                t=e(f,1701 if s<0 else 1721,1720 if s<0 else 1738)
                return A([x+s*.137,.092+.065*sin(pi*t)-DROP*e(t,.70,1),3.328+.419*e(t,0,.68)]),ry(s*4),None
            a=424 if s<0 else 436
            t=e(f,a,a+11)
            return A([.042-.31*t,.092+.065*sin(pi*t),-.06-.25*t])+ry(yaw)@[s*.133,0,.054],ry(yaw+s*5),None
        start=198 if k=='M' else 207
        t0=start+(0 if s>0 else 12)
        end=238 if k=='M' else 251
        t1=start+25 if s>0 else end-2
        def planted(n):
            x0,_,z0,y0=mark(k,n)
            return A([x0,.092,z0])+ry(y0)@[s*.133,0,.054]
        return (mix(planted(start),planted(t1),e(f,t0,t0+11))+
                (planted(end)-planted(t1))*e(f,start+25,start+39)+
                Y*(.079*sin(pi*e(f,t0,t0+11))+.05*sin(pi*e(f,start+25,start+39))*(s>0))),ry(yaw+s*5),None
    prev=None
    for a,b,to in footprints(k,s):
        if a>f:break
        if b<=f or prev is None:
            prev=to
            continue
        t=(f-a)/(b-a)
        u=e(t,0,.70 if to[1]<prev[1] else 1)
        pt=mix(prev,to,u)
        pt[1]=prev[1]+(to[1]-prev[1])*e(t,.72,1)+(.052 if a>=1320 else .069)*sin(pi*t)
        prev=pt
        break
    lead=(s>0)==(k=='G')
    yaw=rest(k,0)[1]-YAW*e(f,1100 if lead else 1127,1121 if lead else 1146)
    return prev+[0,.092,0],ry(yaw+s*4),None

def mark(k,f):
    if k=='R':
        if f>=480:
            return .593,.939+.009*sin(f*.22)-DROP*e(f,1712,1729),3.263+.42*e(f,1704,1731),-12.
        return (.042-.31*e(f,424,448),.921-.015*bell(f,433,6),-.06-.25*e(f,425,445),29-26*e(f,423,448))
    if k=='M':return (.56-.46*e(f,199,238),.939+.017*sin(f*.34)*e(f,196,201)*(1-e(f,235,240)),1.86-.66*e(f,198,237),174+24*e(f,27,56)-21*e(f,194,235))
    return (1.255-.55*e(f,207,251),.936+.017*sin(f*.34)*e(f,205,211)*(1-e(f,248,253)),1.99-.68*e(f,207,251),155+57*e(f,27,56)-5*e(f,200,243))

@lru_cache(None)
def body(k,f):
    if k=='R' or f<480:
        x,y,z,yaw=mark(k,f)
        return x,y,z,yaw
    c,yaw=rest(k,f)
    a=1 if k=='M' else -1
    bend=e(f,484,546)*(1-e(f,578,622))
    c+=ry(yaw)@[.024*sin(f*.178)*e(f,590,632),0,-.119*bend-.147*(1-e(f,581,623))]
    c[1]=.908-.404*bend-.026*tug(f)+.009*sin(f*.118)
    c[1]+=.038*bell(f,570,6)-.034*bell(f,557,5)
    c[1]-=DROP*(climb(f) if k=='G' else max(0,climb(f,2)-7))
    c[1]-=(.124 if k=='M' else .098)*bell(f,1345,9)+.064*bell(f,1189,5)
    # Limit pelvis altitude by the longer reach of this particular pair of boots.
    for s,side in SIDES:
        ankle=boot(k,s,f)[0]
        hip=ry(yaw)@[s*.117,.00662,.0561]
        v=ankle-c-hip
        c[1]=min(c[1],ankle[1]-hip[1]+max(.05,.906**2-v[0]**2-v[2]**2)**.5)
    return *c,yaw

def base(k,frame,events,speech):
    f=action(frame)
    return acting(k,f,frame)

def acting(k,f,frame):
    x,y,z,yaw=body(k,f)
    breath=sin(.103*f+ord(k))
    by=yaw
    bx=3+breath
    bz=roll=gazeX=gazeY=0
    smile=.04
    brow=.08
    pitch=1+breath
    look=yaw
    if k=='R':
        bx=6+5*bell(f,10,18)+breath
        look=kf(f,0,19,10,30,115,32,215,12,239,6,265,-12,300,7,412,6,427,9,448,1,1610,-13)
        pitch=kf(f,0,4,8,-6,26,-3,241,-3,260,4,273,-5,387,-3,414,-4,423,5,433,-2,1610,14)+.9*breath
        roll=2+6*bell(f,269,12)
        smile=.54+.19*bell(f,19,12)-.27*e(f,210,240)+.34*bell(f,429,13)
        brow=.42+.44*bell(f,9,9)-.3*e(f,247,282)
        gazeX=5*sin(f*.043)
    elif f<480:
        if k=='M':
            look=kf(f,19,119,32,133,48,201,110,198,134,105,158,107,178,176,214,191,312,180,332,146,365,100,383,180,460,180)
            by-=36*bell(f,146,33)+23*bell(f,362,18)
            gazeX=-21*bell(f,145,29)-23*bell(f,364,16)
            gazeY=-3.8*bell(f,365,11)
            smile=kf(f,326,.02,351,.14,367,.99,381,.46,409,.72,437,.82,461,.81,479,.57)
            brow=kf(f,333,.03,357,.59,374,.12,402,.3,423,.08,449,.83,479,.66)
            roll=5*bell(f,361,15)-3*bell(f,403,17)
            pitch+=4*bell(f,159,8)-4*bell(f,407,11)
        else:
            look=kf(f,27,108,47,215,61,217,81,215,121,211,144,216,174,198,195,158,215,205,307,209,325,237,338,243,357,224)
            pitch+=44*e(f,54,73)*(1-e(f,99,116))+20*bell(f,166,24)+9*bell(f,195,9)
            gazeY=-13*bell(f,86,15)
            gazeX=14*bell(f,329,18)
            by+=14*bell(f,337,25)-29*bell(f,192,18)
            brow=-.33*bell(f,335,26)
            roll=-4*bell(f,335,22)
    else:
        M=k=='M'
        strain=tug(f)
        bx=16-7*bell(f,571,6)+4*bell(f,555,7)+48*e(f,487,548)*(1-e(f,575,623))+breath*1.6+3*strain+10*bell(f,1344,9)
        bz=.93*sin(.154*f)+1.5*strain*sin(.289*f)
        smile=(.53*(1-e(f,488,521)) if M else 0)-.52*strain
        brow=-.7*strain+.28*breath+.82*bell(f,1069 if M else 1005,14)
        if M:
            look=yaw+kf(f,480,0,521,9,598,9,626,0,729,19,758,6,804,18,932,11,1025,4,1060,0,1084,-9,1129,20,1201,4,1330,10,1352,0,1430,6,1495,14,1524,1,1634,9,1739,12)
            pitch=kf(f,480,1,540,46,609,15,653,4,750,10,815,19,890,12,913,1,950,2,990,19,1051,4,1077,-3,1103,18,1224,12,1338,24,1430,13,1494,14,1523,8,1640,22)
            roll=7*bell(f,1068,14)
        else:
            look=yaw+kf(f,484,-4,546,-18,609,-6,657,-15,705,-9,755,-26,940,-23,997,-26,1019,-16,1034,-2,1081,2,1167,-27,1212,-13,1290,-21,1356,-31,1440,-8,1543,-16,1561,-7,1610,-8,1655,-24)-6*bell(f,1575,32)
            pitch=kf(f,480,3,547,39,604,4,645,12,698,3,760,26,996,22,1014,43,1029,1,1046,0,1127,24,1205,3,1301,36,1341,19,1421,-9,1544,-6,1561,-18,1612,-19,1660,5)
            gazeY=-12*bell(f,1008,9)+6*bell(f,1556,7)
            gazeX=-3*bell(f,1575,32)
            roll=-6*bell(f,1003,16)+3*bell(f,1580,25)
        pitch+=1.4*breath+1.1*sin(f*.72)*strain
    # Eyes and expressions carry the aside. The feet, hands and route stay put.
    if 117<=frame<263:
        listen=e(frame,134,154)*(1-e(frame,224,245))
        if k=='G':
            look+=23*listen
            gazeX+=18*e(frame,129,142)*(1-e(frame,219,234))
            gazeY+=5.2*listen+3*bell(frame,181,10)
            brow+=.60*bell(frame,164,13)-.28*bell(frame,211,11)
            pitch+=4*bell(frame,181,10)-3*bell(frame,192,9)
            roll-=3.3*bell(frame,196,20)
        elif k=='M':
            brow+=.49*bell(frame,209,11)
            pitch+=3.5*bell(frame,196,11)-2.4*bell(frame,213,6)
            roll+=2.7*bell(frame,225,14)
            gazeY-=2*listen
    if k=='M':
        if 492<=frame<540:
            smile=.80-1.08*e(frame,492,500)
            brow+=.26*bell(frame,502,8)-.49*e(frame,518,529)
            gazeY-=8*e(frame,512,531)
        elif 540<=frame<581:
            smile-=.81*(1-e(f,488,521))
    return perform.row(x=x,y=y,z=z,hips=yaw,bx=bx,by=by,bz=bz,pitch=pitch,yaw=look,roll=roll,
        gazeX=gazeX,gazeY=gazeY,smile=smile,brow=brow,seat=0)

def tea(f):
    x,y,z,yaw=mark('R',f)
    q=ry(yaw)
    lift=kf(f,-5,.23,6,.38,14,.375,50,.286,267,.28,313,.30,437,.31,1641,.276,1719,.282,1727,.27,1732,.273)
    dish=A([x,y,z])+q@[.014,lift-.02+.004*sin(f*.21),.36]
    cup=dish+q@[-.014,.012+.082*bell(f,8,21)+.005*bell(f,1724,3),.0]
    return cup,dish,q
def pad(f):
    a=e(f,51,73)*(1-e(f,169,191))
    b=e(f,173,199)
    turn=155+57*e(f,27,56)
    start=A([1.255,.963,1.99])+ry(turn)@[.01,.19+.16*a,.405]
    return mix(start,[1.712,1.199,1.848],b),ry((turn-180)*(1-b))@rx(-67+27*a-20*b)
def picture(f):
    o,q=pad(f)
    t=e(f,153,179)
    return o+q@[-.005,.041-.131*t,.019-.008*t],q@rz(-7+5*t)

def arm(k,f,p,s,side):
    C=p['C']
    free=hands.spec(p['origin']+p['seat']@[s*.254,-.014,.09+.045*sin(f*.12+s)],C@[.5*s,-1,-.55],C@[-.05*s,-1,.14],C@[-s,0,.1],'loose')
    if k=='R':
        cup,dish,q=tea(f)
        if s<0:
            return hands.touching(side,cup+q@[-.073,.052,0],q@[-.5,-1,-.4],q@[.65,.18,.83],q@[.9,.1,-.6],'hold','pinch')
        return hands.touching(side,dish+q@[.037,-.025,0],q@[.6,-1,-.4],q@[-.84,-.298,.6],Y,'flat','palm')
    if f<480:
        if k=='M':return free
        o,q=pad(f)
        if s>0:
            u,v=picture(f)
            grip=hands.touching(side,u+v@[-.073,-.055,.008],C@[.7,-1,-.2],v@[.84,.3,-.2],-v[:,2],'pinch','pinch')
            return hands.blend(free,(e(f,23,64)*(1-e(f,167,183)),grip))
        grip=hands.touching(side,o+q@[.102,-.046,0],C@[-.7,-1,-.5],-q[:,0],q[:,2],'hold','pinch')
        return hands.blend(free,(1-e(f,194,211),grip))
    target,Q=rail(f,k,s)
    g=hands.touching(side,target+Q@[0,-.003,.016],p['seat']@[.52*s,-1,-.64],Q@[0,-.46,.89],Q@[0,.89,.46],'cup','pinch')
    return hands.blend(free,(e(f,497,548),g,p['seat']@[s*.059,-.067,-.028]))

def solve(k,row,f):
    c=dict(zip(COLUMNS,row))
    p=hands.body(c,f)
    arms={side:arm(k,f,p,s,side) for s,side in SIDES}
    hands.repose(p,arms,{side:boot(k,s,f) for s,side in SIDES})
    p.update(arms=arms,arch=.36*bell(f,365,14)+.47*bell(f,1067,18))
    if k=='R':
        cup,dish,q=tea(f)
        def serve(side,xyz):
            if side=='L':
                d=(xyz-dish)@q
                w=np.linalg.norm(d[:,[0,2]],axis=1)
                d[:,1]=np.minimum(d[:,1],-.009+.015*np.clip((w-.054)/.051,0,1))
                xyz[:]=d@q.T+dish
        p['touch']=serve
    if k!='R' and f>=537:
        def touch(side,q):
            s=1 if side=='L' else -1
            o,Q=rail(f,k,s)
            thumb,faces=hands.hand_data(side)
            u=(q-o)@Q
            cross=u[:,1:].copy()
            for i in range(4):hands.wrap(cross,faces,RADIUS+.00054)
            u[:,1:]=cross
            q[:]=o+u@Q.T
        p['touch']=touch
    return p

def camera(f,shot):
    id=shot['camera']
    u=(f-shot['start'])/max(1,shot['duration']-1)
    f=action(f)
    def view(eye,aim,w):
        return eye,aim,w
    def close(k,angle,distance,w,dy=-.10,high=.0):
        x,y,z,yaw=body(k,f)
        a=A([x,y+.725+dy,z])+ry(yaw)@[0,0,.155 if f<480 or k=='R' else .31]
        return a+ry(angle)@[0,high,distance],a,w
    if id=='hail':return close('R',38-9*u,.831+.365*u,46+7*u,-.103,.015)
    if id=='partners':
        return view(mix([.248,1.31,.075],[-.105,1.61,.14],e(u,0,1)),[1.13,1.29,1.95],65+11*u)
    if id=='cover':
        a,q=pad(f);return view(a+q@[.044,-.001,.309],a,78)
    if id=='identity':
        a,q=picture(f);return view(a+q@[.052,-.013,.253-.013*u],a,71)
    if id=='match':return close('R',32,.702,46,-.082)
    if id=='orders':return view([.621,1.61,.71],[.841,1.542,1.93],64)
    if id=='park':return view([.566-.45*u,1.65,.29-.37*u],[1.113-.71*u,1.186,1.97-.68*u],72)
    if id=='offer':return close('R',8,.956-.105*u,48,-.134)
    if id=='confer':return close('G',229,.834-.078*u,45,-.087)
    if id=='estimate':
        eye,aim,w=close('M',131+41*u,.845-.083*u,42,-.08)
        lead=A([.070,0,.054])*bell(f,364,17)
        return eye+lead,aim+lead,w
    if id=='sold':
        t=e(f,421,441)
        return view([.262,1.585,1.04+.35*t],[.124-.195*t,1.52-.18*t,.08],47+16*t)
    if id=='welcome':return close('M',174,.76,42,-.08)
    if id=='under':return close('M',13,.86+.209*u,45,-.043,.06)
    if id=='heave':return view([3.28-.165*e(f,545,580),1.32+.49*e(f,554,626),-.256],[0,.656+.16*e(f,567,626),-1.90+.12*e(f,567,626)],88)
    if id=='foot':return view([1.103,.138,-.877],[.39,.157,-1.107],47)
    if id=='tuck':
        a,q=rail(f,'G',-1);return view(a+q@[-.625,.054,-.175],a+[0,-.037,0],48-4*u)
    if id=='regret':return close('G',148,.854,47,-.092,.116)
    if id=='bind':return view([.31,2.16,2.4],[0,1,-.30],57)
    if id=='insist':return close('M',14,.821,46,-.079,.053)
    if id=='darn':return view([.774,1.12,-.319],[.466,1.112,-.098],44)
    if id=='knock':return view([.934,.666,-.483],[.469,.654,-.114],41)
    if id=='diagnosis':return close('G',148,.731,44,-.075,-.111)
    if id=='betrayal':return close('M',19,.823-.13*u,47,-.083,.027)
    if id=='gap':return view([-.12,2.121,1.02],[-.153,1.13,-.655],49)
    if id=='square':return view([1.21,2.46,-2.03],[.044,.865,-.38],66)
    if id=='runaway':return view([2.19,1.93,3.735+1.12*u],[0,.988,.10+1.97*u],69+10*u)
    if id=='feel':return view([1.942,1.60,5.66+.84*u],[0,.70,2.60+.98*u],76)
    if id=='save':return view([3.16,1.728,4.67+.82*u],[0,.659,3.101+.73*u],88)
    if id=='question':return close('M',26,.86,49,-.079,.022)
    if id=='treads':return view([1.41,.18,4.22+.135*u],[0,-.04,4.14+.135*u],58)
    if id=='report':return close('G',165,.87-.078*u,44,-.08,.146)
    if id=='escort':return view([1.042,1.08,8.158+.53*u],[.05,.65,4.58+.53*u],62)
    raise KeyError(id)
