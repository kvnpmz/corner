from acting import *
from party import *
def owners(f):
    return dict(bag='M',bagSingles=2,single='D',double='X',bouquet='D',receipt='M',ring='trunk',navy='trunk',
        chair='aisle' if f<95 else 'M' if f<134 else 'D' if f<1106 else 'clear',
        glasses='Q' if f<1003 else 'G',fork='P' if f<1463 else 'B',plate='P',
        cake='whole' if f<1422 else 'broken',glass='H' if f<287 else 'B' if f<322 else 'table')
def positions(f,rows):
    if f<116:
        p,d,c,q=A(carry['food'])
        return p,mix(d,rows['M'][:3]+[.236,-.467,.18],ease(f,0,22)),c,q
    return tuple(map(A,([.19,.81,-1.532],[-1.758,.938,-1.279],[-1.191,.871,-2.059],[.054,.846,-1.832])))
def single(b, P):
    a = np.linspace(-pi, pi, 23)
    q = []
    for y, r in [
        (-0.044, 0),
        (-0.043, 0.059),
        (-0.028, 0.071),
        (0.016, 0.071),
        (0.037, 0.062),
        (0.044, 0.031),
        (0.052, 0),
    ]:
        rad = r * (1 + 0.058 * np.cos(7 * a + y * 40))
        q.append(np.stack([rad * np.sin(a), y + 0.004 * np.cos(5 * a + 34 * y), rad * np.cos(a)], 1))
    b.grid(A(q) + P, [1.19] * 3, "singlePaper")


def bouquet(b, P):
    spray(b, P + [0, 0.134, 0], 0.124, 774, 9, True)
    tube(b, [P - [0, 0.097, 0], P + [0, 0.107, 0]], 0.022, ivory, "silk", res=7)
    for s in [-1, 1]:
        tube(
            b,
            [P + [0, 0.068, 0], P + [s * 0.063, 0.034, -0.023], P + [s * 0.03, -0.123, -0.031]],
            0.012,
            rose,
            "silk",
            res=5,
        )

def elbow(S, W, s, R, dist=0.302):
    line = unit(W - S)
    pole = R @ [s * 0.37, -0.77, -0.79]
    h = np.sqrt(max(0.0004, dist**2 - (np.linalg.norm(W - S) * 0.5) ** 2))
    return (S + W) * 0.5 + unit(pole - line * (pole @ line)) * h

def local(r,p):return r[:3]+rot(*r[3:6])@p
def face(r,p):return local(r,[0,.027,0])+rot(*r[6:9])@p
def specs(f,rows):
    q,g=rows['Q'],rows['G']
    transfer=A([-.756,1.235,.355])
    u=ease(f,981,1002);v=ease(f,1005,1021)
    at=mix(mix(face(q,[0,.048,.095]),transfer,u),face(g,[0,.049-.047*ease(f,1650,1668),.088]),v)
    ang=(1-u)*q[6:9]+v*g[6:9]
    return at,rot(*ang)
def flute(f,rows):
    h,b=rows['H'],rows['B']
    p=local(h,[-.212,-.448+.508*window(f,198,219,269,290),.32])
    p=mix(p,A([1.051,1.151,-1.145]),ease(f,267,286))
    return mix(p,A([.32,.752,-1.596]),ease(f,290,322))
def dish(f):
    return keys(f,[(116,1.87,1.017,.224),(1418,1.87,1.017,.224),(1453,1.87,1.141,.249),(1462,1.864,1.105,.255),(1510,1.886,1.063,.087)])
def fork(f):
    return keys(f,[(116,2.184,1.37,.102),(1424,2.184,1.37,.102),(1457,1.898,1.474,-.221),(1464,1.898,1.474,-.221),(1480,1.535,1.512,-.324)])
def tier(f,i):
    a=1.396
    if i==0:return A([a,.201,0]),np.eye(3)
    if i==1:
        v=ease(f,1419,1444)
        return mix([a,.522,0],[.992,.769,-.093],v)+A([0,.239,0])*sin(v*pi),rot(22*v,16*v,81*v)
    v=ease(f,1423,1457)
    return mix([a,.807,0],dish(f)+[0,.018,0],v)+A([0,.401,0])*sin(v*pi),rot(0,0,-18*sin(v*pi))
def join(f,rows,lead):
    m=rows['M'];o=rows[lead]
    base=(m[:3]+o[:3])/2
    if lead=='Y':
        base+=A([.014,-.361+.627*window(f,347,378,404,439)+.537*window(f,557,590,647,687),.319])
        base[2]-=.272*window(f,345,368,405,434)
    else:base+=A([-.021,-.131+.068*sin(f*.117),.327])
    return base
def lift_points(r,w):
    hip=local(r,[0,-.61,0])
    back=local(r,[0,-.282,0])
    knee=hip+rot(0,r[4])@[.366,.091,.171]
    return hip,back,knee
def pads(f,rows,w):
    r=rows[w]
    hip,back,knee=lift_points(r,w)
    return back+[.013,-.106,-.047],knee+[-.079,-.078,-.125]
middle=A([-.011305,.132,.0201])
def wipe(f,rows):
    m=rows['M']
    return face(m,[.033-.067*ease(f,1609,1629),.073,.112]),rot(*m[6:9])@rot(-96)
def arm_targets(w,f,r,rows,shoulder=None):
    R=rot(*r[3:6]);tr=lambda p:local(r,p)
    female=w in women
    out=[]
    for s in (-1,1):
        S=tr([(shoulder or (.158 if female else .204 if w in 'JX' else .218 if w=='Q' else .19))*s,-.163,-.019])
        W=tr([s*(.211 if female else .246),-.661,.078+.048*sin(f*.084+ord(w))*s])
        handR=R@rot(166,73*s)
        style='loose'
        def reach(at,angle,amt=1,grip='grip'):
            nonlocal W,handR,style
            if amt<=0:return
            W=mix(W,at,amt)
            if amt>.38:handR=angle;style=grip
        if r[18]>.01:
            reach(tr([s*.152,-.488,.296]),R@rot(103),r[18],'touch')
        if f<116:
            if w=='M':
                if s==-1:
                    reach(tr([-.32,-.041,.31]),rot(15,-38),window(f,0,15,51,83),'wave')
                    reach(chair_at(f)+[.166,1.005,-.142],rot(112,-63),ease(f,77,96))
                else:reach(positions(f,rows)[1]+[.018,.126,.024],rot(123,44))
            if w=='G' and s==-1:reach(A([1.979,.70,14.958]),rot(165,-80))
            if w=='X' and s==-1:reach(positions(f,rows)[2]+[.124,-.042,-.059],rot(89,-86))
            if w=='B':
                reach(local(rows['H'],[-s*.118,-.192,.18]),R@rot(42,0,-14*s),window(f,20,34,73,91))
            if w=='H':
                reach(local(rows['B'],[-s*.155,-.444,.024]),R@rot(73,5),window(f,32,49,67,90))
            if w=='P' and s==-1:reach(tr([-.323,.183-.375*ease(f,22,44),.235]),R@rot(4),1,'wave')
        else:
            if w=='M' and s==1:
                if 320<f<347:W+=.041*(refclip('M','Reach',(f-320)/27,34)[4]-clip('M','Reach',0)[4])
                reach(chair_at(f)+[-.18,1.014,-.149],rot(98,81),1-ease(f,136,157))
                reach(tr([.334,.046+.043*sin(.38*f),.162]),R@rot(5,3,18*sin(.26*f)),window(f,391,413,432,457),'wave')
                reach(local(rows['Y'],[-.143,-.338,.041]),R@rot(63),window(f,485,552,723,767),'touch')
            if w=='Y':
                if s==1:reach(tr([.257,-.01-.361*ease(f,277,296),.341]),R@rot(93,20),window(f,221,256,300,326),'wave')
                if s==-1:reach(local(rows['M'],[.049,-.229,-.143]),R@rot(75),window(f,467,544,745,779),'touch')
                if s==-1:reach(tr([-.234,.021,.19]),R@rot(-4,-15,21*sin(f*.453)),window(f,1553,1576,1591,1611),'wave')
            if (w,s) in [('M',-1),('Y',1)]:
                q=window(f,316 if w=='M' else 335,347,771,789)
                reach(join(f,rows,'Y')+[.051*(-1 if w=='M' else 1),0,0],rot(58,90 if w=='M' else -90),q)
            if (w,s) in [('Q',1),('M',-1)]:
                if w=='Q':
                    reach(tr([.196,-.31,.403]),R@rot(87,-34,82),window(f,722,750,770,787),'wave')
                reach(join(f,rows,'Q')+[.049*(-1 if w=='Q' else 1),0,0],rot(65,90 if w=='Q' else -90),window(f,771,786,911,938))
            if (w,s) in [('Q',-1),('M',1)]:
                reach(local(rows['M' if w=='Q' else 'Q'],[s*-.17,-.265,-.05]),R@rot(65),window(f,776,794,912,938),'touch')
            if (w,s) in [('H',-1),('B',1)]:
                reach(flute(f,rows)+[.066 if w=='H' else -.059,.029,0],rot(65,-73 if w=='H' else 73),1-ease(f,287,308) if w=='H' else window(f,265,285,322,339))
            if w=='H':reach(pads(f,rows,'B')[int(s>0)],rot(72,0,78*s),window(f,821,848,961,988),'touch')
            if w=='B':
                reach(local(rows['H'],[s*.174,-.14,.108]),R@rot(37),wedding(f),'grip')
                if s==1:reach(fork(f)+[-.047,-.044,0],rot(42,64),ease(f,1445,1461))
            if w=='P':
                reach(dish(f)+[.084,-.036,-.104] if s<0 else fork(f)+[.049,-.05,.006],rot(73,-76,27) if s<0 else rot(25,-44),1 if s<0 else 1-ease(f,1464,1478),'touch' if s<0 else 'grip')
            if w=='D':
                if s==-1:reach(chair_at(f)+[-.041+.248*ease(f,1081,1095),1.014,-.142],rot(114,-57),window(f,1059,1081,1106,1121))
                if s==-1:reach(tr([-.248,.067,.335]),R@rot(56,-37),window(f,1121,1140,1166,1188),'pinch')
                if s==1:
                    brow,U=wipe(f,rows)
                    reach(brow-U@middle,U,window(f,1585,1609,1629,1650),'touch')
            if (w,s) in [('Q',-1),('G',1)]:
                p,U=specs(f,rows)
                reach(p+U@[(-.117 if w=='Q' else .119),-.041,.014],U@rot(19,-s*44),window(f,961,981,1003,1014) if w=='Q' else window(f,982,1002,1023,1044))
            if w=='G' and s==1:
                reach(tr([.211,-.196,.454]),R@rot(87,-16),window(f,1319,1345,1435,1456),'pinch')
            if w=='M':
                reach(tr([s*.267,-.363,.445]),R@rot(78,-12*s,68*s),window(f,1126,1170,1203,1218),'touch')
                reach(pads(f,rows,'Q')[int(s>0)],rot(78,2,70*s),window(f,1201,1217,1415,1434),'touch')
            if w=='Q':
                reach(tr([s*.19,-.385,.27+.198*s*sin(.38*f)]),R@rot(31),window(f,1157,1169,1194,1211))
                reach(local(rows['M'],[s*.136,-.452,.216]) if s>0 else local(rows['M'],[-.212,-.108,-.075]),rot(115),window(f,1207,1222,1398,1420),'touch')
            if w in dancers:
                part=1-ease(f,124,159) if w in 'IK' else 0
                reach(tr([s*.168,-.227+.119*sin(f*.12+ord(w))-.062*part,.305-.201*part]),R@rot(45),1,'touch')
            if w in 'EJ':
                reach(tr([s*.181,-.59+.073*sin(f*.42+s),.432]),R@rot(96),1,'touch')
        delta=W-S;d=np.linalg.norm(delta)
        if d>.632:W=S+unit(delta)*.632
        E=elbow(S,W,s,R,.278 if female else .3)
        out.append((S,E,W,handR,style))
    return out
def arms(b,w,f,row,rows,shoulder=None):
    result=[];female=w in women;c=skin[w]
    for s,(S,E,W,handR,style) in zip([-1,1],arm_targets(w,f,row,rows,shoulder)):
        custom=False
        if female:
            ball(b, S, [0.057, 0.058, 0.055], c, "hide", res=8)
            tube(
                b,
                [S, E * 0.57 + S * 0.43, E, E * 0.78 + W * 0.22, W],
                [0.054, 0.048, 0.04, 0.042, 0.028],
                c,
                "hide",
                res=9,
            )
            if w == "D":
                tube(b, [W * 0.88 + E * 0.12, W * 0.84 + E * 0.16], 0.034, gold, m=7, res=9)
            if not custom:
                hand(b, W, handR, c, style, s)
        else:
            sleeve(b, w, S, E, W, handR, s, "custom" if custom else style)
        result.append([S, E, W])
    return A(result)
def footprints(w,f,r):
    if f<116:
        if w in 'BH':return A([[-.26+(-.305 if w=='B' else .301),0,16.01+s*.117] for s in [-1,1]])
        if w=='M':return A([[1.45+s*.119,0,15.08+s*.028] for s in [-1,1]])
        if r[18]:return A([[r[0]+s*.119,0,r[2]+.38+s*.028] for s in [-1,1]])
        return A([[r[0]+s*.119,0,r[2]] for s in [-1,1]])
    if w in 'XS' or (w=='H' and f<359):
        return A([[r[0]+s*.115,0,r[2]+.38] for s in [-1,1]])
    if w=='D' and f<1074:
        return A([[-.48+s*.103,.057*window(f,116,124,145,156) if s>0 else 0,-.892+s*.024+.117*window(f,117,129,139,154) if s>0 else -.919] for s in [-1,1]])
    if w=='Q' and f>=1439:return A([[1.349+s*.158,0,.424] for s in [-1,1]])
    if w=="M" and 1383<f<=1410:return A([[.323+s*.127,0,s*.055-.11] for s in [-1,1]])
    if w=="M" and 1295<=f<=1405:
        return np.array([[.025+s*.127+.298*ease(f,1326 if s<0 else 1361,1349 if s<0 else 1383),.119*pulse(f,1337 if s<0 else 1371,5),s*.055-.11*ease(f,1329,1384)] for s in [-1,1]])
    if w=='M' and 1410<f<1678:
        h=window(f,1410,1438,1633,1678)
        return mix(A([[r[0]+s*.113,0,r[2]+s*.03] for s in [-1,1]]),[[.477,0,.409],[.903,0,-.359]],h)
    if w=='B' and wedding(f):
        hip,_,knee=lift_points(r,w)
        return mix(A([[r[0]+s*.11,0,r[2]+s*.052] for s in [-1,1]]),A([knee+[.428-.049*s,-.388-.064*s,s*.085] for s in [-1,1]]),wedding(f))
    interval=8 if w=='Q' and 1159<=f<1217 else 10 if w=='M' and 1193<f<1234 else 15
    off=ord(w)%11
    pts=[]
    for i,s in enumerate((-1,1)):
        j=((f+off)//interval-i)//2*2+i
        u=np.clip(((f+off)/interval-j-.05)/.91,0,1)
        def plant(idx):
            k=max(116,min(N-1,int((idx-.5)*interval-off)))
            x,z,yaw=floor(w,k)
            return A([x,.184 if w in 'JE' else 0,z])+rot(0,yaw)@[.115*s,0,.039*s]
        p,q=plant(j),plant(j+2)
        lift=min(1,np.linalg.norm(q-p)*6)
        height=.044+.29*abs(cycle(w,round(u*16))[2+i,1]-clip(w,'Walk',0)[2+i,1])
        shoe=mix(p,q,ease(u,0,1))+[0,height*lift*sin(pi*u)+(hop(f) if w=='M' else 0),0]
        if w=='M' and s==1:shoe+=A([-.12,.101,.21])*pulse(f,535,6)
        pts.append(shoe)
    return A(pts)
def caught_legs(b,p):
    f=p.frame
    if not 1197<f<1439:return False
    h=held(f);r=p.row
    hip,_,knee=lift_points(r,'Q')
    for s in [-1,1]:
        R=rot(0,r[4]);P=hip+R@[0,0,s*.081]
        K=knee+R@[0,0,s*.096]
        F=K+R@[-.1,-.401,.037*s]
        base=p.feet[int(s>0)] if f<1395 else A([1.349+s*.158,0,.424])
        F=mix(base,F,h)
        K=mix(base+[0,.534,.043],K,h)
        boot=rot(h*(35+7*s),r[4]+h*66,0)
        ball(b,F+boot@[0,.049,.043],[.065,.058,.154],[.126,.083,.061],'hide',21,res=9,R=boot)
        tube(b,[P,.82*P+.18*K,K,.76*K+.24*F,F+[0,.079,0]],[.109,.106,.086,.073,.064],[.132,.084,.126],'twill',res=11)
    return True
def figure(b, w, f, rows, actor):
    r = rows[w]
    strategy=registry.lookup(w)
    if strategy:
        state=strategy.pose(r,f)
        state.feet=footprints(w,f,r)
        state.baseR=rot(0,r[4])
        state.rows=rows
        state.legsR=rot(0,0 if f<116 and r[18] else r[4])
        strategy.build(b,actor,state)
        return strategy.dress(b,actor,state)
    H = r[:3]
    R = rot(*r[3:6])
    Q = rot(*r[6:9])
    jaw, fric, rnd, wide, sm, bl, br, gx, gy = r[9:18]
    if f<116 and w=="B":rnd=window(f,28,44,65,75)
    head = H + R @ [0, 0.027, 0]
    actor.head(b, head, Q, jaw, sm, bl, br, (gx, gy), fric, 0.005 * sin(f * 0.072), rnd, wide)
    coiffure(b, w, head, Q)
    if w in women:
        dress(b,w,H,R,f*.082+ord(w),r[18],footprints(w,f,r))
    else:upper(b, w, H, R, f * 0.082 + ord(w))
    if w not in women:
        legs(b, w, H, rot(0,0 if f<116 and r[18] else r[4]), footprints(w, f, r),r[18],R)
    return arms(b, w, f, r, rows)
@lru_cache(None)
def asset(name):
    b=Batch()
    if name=='chair':chair(b,A([0,0,0]),-1)
    if name=='bag':sack(b,A([0,0,0]),0)
    if name=='double':burger(b,A([0,0,0]),True,True,.44)
    if name=='single':single(b,A([0,0,0]))
    if name=='bouquet':bouquet(b,A([0,0,0]))
    if name=='glasses':
        dark=[.109,.064,.033]
        for s in (-1,1):
            p=A([s*.039,0,0])
            tube(b,p+A([[-.034,.022,0],[.03,.022,0],[.034,.018,0],[.032,-.019,0],[.028,-.023,0],[-.029,-.023,0],[-.034,-.019,0],[-.034,.022,0]]),.0043,dark,res=6)
            tube(b,[[s*.069,.013,0],[s*.087,.007,-.046],[s*.082,0,-.116]],.0033,dark,res=5)
        tube(b,[[-.008,.007,0],[0,.011,0],[.008,.007,0]],.0039,brass,res=6)
    if name=='mic':
        q=A([0,.02,0])
        disk(b,q,.123,.02,[.103]*3)
        tube(b,[q,q+[0,1.386,0]],.012,brass,m=7)
        tube(b,[q+[0,1.364,.07],q+[0,1.461,-.091]],.023,[.117]*3)
        ball(b,q+[0,1.46,-.09],.041,[.47,.47,.525],'twill',22)
    if name.startswith('cake'):
        i=int(name[-1]);r=[.419,.303,.181][i];h=[.318,.283,.226][i]
        P=A([0,h/2,0])
        disk(b,P,r,h/2,ivory,23)
        for y in (.019,h-.019):
            disk(b,A([0,y,0]),r+.005,.012,rose if y<.05 else brass,7)
        for j in range(12):
            q=rot(0,j*30)@[0,h*.59,r]
            ball(b,q,.018,brass,m=7,res=6)
            if j%3==0:blossom(b,q-[0,.053,0],.047,rose,j+7)
        if i==2:spray(b,A([0,h+.029,0]),.084,24,6)
    return b
def props(b,f,rows,show):
    for k,P in zip(('single','bag','double','bouquet'),positions(f,rows)):
        if f<116 and (k=='double' and 'X' not in show or k=='bag' and 'M' not in show):continue
        instance(b,asset(k),P)
    instance(b,asset('chair'),chair_at(f))
    if f<116:
        if 'M' in show:
            bag=positions(f,rows)[1]
            for s in [-1,1]:tube(b,bag+A([[-.061,.102,.016*s],[0,.209,.016*s],[.061,.102,.016*s]]),.006,buff,res=5)
        return
    if ('Q' if f<1003 else 'G') in show:instance(b,asset('glasses'),*specs(f,rows))
    instance(b,asset('mic'),mix([-.109,0,.245],[.447,0,-1.363],ease(f,345,386)))
    glass(b,flute(f,rows))
    disk(b,dish(f),.204,.014,ivory,23)
    disk(b,dish(f)-[0,.01,0],.209,.004,brass,7)
    F=fork(f)
    tube(b,[F-[0,.09,0],F+[0,.061,0]],.008,brass,m=7,res=6)
    for x in [-.013,0,.013]:tube(b,[F+[0,.048,0],F+[x,.066,0],F+[x,.104,0]],.003,brass,m=7,res=5)
    disk(b,A([1.396,.09,0]),.387,.089,oak)
    disk(b,A([1.396,.18,0]),.481,.019,brass,7)
    crash=ease(f,1420,1438)
    for i in range(3):
        P,R=tier(f,i)
        if i==0 and crash:
            disk(b,P+[0,.082,0],.442,.082,ivory,23)
            for j in range(14):
                a=j*2*pi/14
                ball(b,P+[(.341+.06*crash)*sin(a),.18+.04*sin(j*8),.381*cos(a)],[.124,.142,.133],rose if j%4==0 else ivory,'silk',23,res=7)
        else:instance(b,asset('cake'+str(i)),P,R)
    if 'E' in show:
        r=rows['E']
        for S,elbow_tip,wrist,pose,style in arm_targets('E',f,r,rows):
            tube(b,[wrist,wrist+[0,-.116,.253]],.009,buff,res=6)
    if f>1420:
        for j in range(47):
            u=min(1,(f-1420)/(24+j%17))
            x,z=.26+.018*j,j*7.81
            P=A([1.39+x*sin(z)*u,max(.031,.647*(1-u)+u*(1-u)*(1.7+j%6*.59)),x*cos(z)*u])
            ball(b,P,.014+.005*(j%6),[.96,.586,.225] if j%4==1 else ivory,res=5)
        for w in 'MQ':
            r=rows[w]
            for j in range(14):
                ball(b,local(r,[.118*sin(3.9*j),-.133-j*.029,.145]),.012+.009*(j%3),ivory,res=5)
        if f<1622:
            ball(b,face(rows['M'],[.033-.067*ease(f,1609,1629),.072,.09]),.023-.009*ease(f,1609,1622),ivory,res=6)
        if 'D' in show and 1615<=f<1657:
            S,E,W,U,kind=arm_targets('D',f,rows['D'],rows)[1]
            ball(b,W+U@middle,.013*ease(f,1615,1622),ivory,res=6)
        for j in range(5):ball(b,face(rows['Q'],[.051-.015*j,.129+.012*sin(j),.073]),.022,ivory,res=6)
