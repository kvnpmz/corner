from acting import *
from bay import *
def elbow(S,W,s,R,dist=.306):
    v=unit(W-S);pole=R@[s*.74,-.53,-.22]+[0,-.34,0]
    h=np.sqrt(max(.0004,dist**2-(np.linalg.norm(W-S)*.5)**2))
    return (S+W)*.5+unit(pole-v*(pole@v))*h
def grip(d,normal=(0,0,-1)):
    y=unit(A(d));x=unit(np.cross(y,normal))
    return np.column_stack([x,y,np.cross(x,y)])
def orient(a,b,u):return a@Rot.from_rotvec(Rot.from_matrix(a.T@b).as_rotvec()*u).as_matrix()
def fist(P,D):return P-D@[0,.063,.028]
def fingertip(s):return A([-.036*s,.144,.019])
def finger(P,D,s):return P-D@fingertip(s)
def span(f,w):
    frame=986 if w=='M' else 1599
    return (frame-f)
def coronet(f,r,w):
    h=span(f,w)
    tilt=(1 if w=='M' else -1)*(4+19*ease(f,1666,1697))
    return face(r,[0,.098,.0])+[0,.29*ease(h,0,14),0],rot(*r[6:9])@rot(0,0,tilt)
def crown(b,P,R):
    tr=lambda q:P+A(q)@R.T
    a=np.linspace(0,2*pi,21)
    def ring(rx,y):return np.stack([rx*np.sin(a),y+0*a,rx*1.07*np.cos(a)],1)
    lower=ring(.109,0);rim=ring(.117,.066);tips=ring(.143,.138+.066*np.cos(a*10))
    b.grid(tr([lower,rim,tips]),goldpaper,'silk',7)
    b.grid(tr([ring(.111,.004),ring(.117,.022)]),[1,.88,.273],m=7)
    b.grid(tr([ring(.116,.042),ring(.118,.058)]),cherry,m=3)
    for j in range(0,20,2):
        ball(b,tr(tips[j]),.012,brass,m=7,res=5)
        ball(b,tr(rim[j]),[.018,.023,.017],jade if j%4 else ox,m=7,res=6,R=R)
def platepos(f):return A([.279,1.176+.036*sin(.061*f),.427])
def tongs(f):
    pick=window(f,413,441,450,464)
    shift=ease(f,445,475)
    base=A([-.055,1.318+.034*sin(f*.172),.487])
    Q=mix(base,[.018,1.122,.508],pick)
    Q=mix(Q,platepos(f)+[-.043,.066,-.017],shift)+[0,.16*pulse(f,460,8)*window(f,445,451,469,475)+.202*ease(f,475,487),0]
    V=unit(A([-.34-.5*shift,.74,-.82]))
    return Q,Q+.201*V,.058-.052*(pulse(f,272,1.56)+pulse(f,279,1.5))-.019*window(f,435,442,471,478)
def clicker(f,r):
    Q=local(r,[.114,-.241+.379*ease(f,898,912),.308])
    return Q,Q+[-.032,-.199,.091],.064-.058*(pulse(f,913,1.45)+pulse(f,920,1.5))
def steel(b,q,p,w):
    for s in [-1,1]:
        end=q+[s*w,0,0]
        tube(b,[p+.32*(p-q),p,end],[.014,.012,.008],iron,m=22,res=6)
        ball(b,end,[.011,.039,.026],iron,m=22,res=8,R=rot(24))
    ball(b,p+.32*(p-q),.016,dark,res=6)
def piece(f):
    return tongs(max(441,min(f,475)))[0] if f<475 else platepos(f)+[-.043,.066,-.017]
def utensil(f,r):
    if f>=1706:
        v=ease(f,1718,1738)
        q=mix([-.325,.836,.438],[-.066,1.049,.574],v)
        return q,q+[-.142,.017,-.058]
    u=mouthful(f)
    q=mix([-.305,.856,.469],face(r,[0,-.023,.112]),u)
    return q,q+[-.078,-.043*u+.101*(1-u),.095*u-.079*(1-u)]
def fork(b,q,p):
    v=unit(p-q)
    tube(b,[p+.066*v,p,q+.034*v],[.009,.007,.005],iron,m=22,res=6)
    for i in [-1,0,1]:tube(b,[q+.036*v,q+[.009*i,0,0]],.0022,iron,m=22,res=4)
def lensbox(f,r):
    up=window(f,1070,1100,1428,1484)
    return local(r,[0,-.304+.347*up,.343-.133*up]),rot(9*up,183)
def card(f):
    return A([.033,.853,.43])+[.53*ease(f,890,924),0,.34*ease(f,890,924)]
def printer(f):
    return A([.635,.974,.279])
def photograph(f,r,j=1):
    if j==1:
        a=keys(f,[(1330,.635,.94,.315,-7,0),(1353,.635,1.12,.315,-7,0),(1363,.596,1.136,.349,-8,-3),(1378,.258,1.01,.386,-32,-18),(1393,.24,1.018,.373,-37,-21),(1411,.138,.9,.51,-62,-9),(1427,-.068,.758,.612,-90,8)])
    else:
        a=keys(f,[(1706,.635,.961,.315,-7,0),(1723,.635,1.12,.315,-7,0),(1739,.418,1.047,.33,-7,-9),(1751,.391,.986,.241,0,-3),(1763,.39,.892,.224,0,-3)])
        align=ease(f,1739,1750)
        pocket=local(r,[.120,-.155-.092*ease(f,1750,1763),.130])
        return mix(a[:3],pocket,align),orient(rot(a[3],0,a[4]),rot(*r[3:6]),align)
    return a[:3],rot(a[3],0,a[4])
def pinch(f,r,j):
    P,R=photograph(f,r,j)
    return P+R@[.079,.048,.003]
def slidegrip(f,r):
    return local(r,[-.118,-.196,.114])
def secondgrip(f,r):return local(r,[.122,-.162,.117])
def targets(w,f,rows):
    r=rows[w];R=rot(*r[3:6]);tr=lambda p:local(r,p)
    for s in [-1,1]:
        S=tr([s*(.183 if w in 'MGWT' else .158),-.158,-.012])
        D=R@rot(158);style='loose';W=tr([s*.225,-.716,.109])
        if w in 'MG':
            if f<197:
                if w=='G':
                    u=window(f,5,17,86,136)
                    D=orient(D,R@rot(12,0,36*s),u);W=mix(W,face(r,[.109*s,.041,.031]),u)
                    style='touch'
                    if s==-1 and f>136:
                        v=window(f,139,156,175,195)
                        W=mix(W,tr([-.137,-.126,.233]),v);D=orient(D,rot(8,13,18),v);style='grip' 
                elif s==1:
                    u=window(f,1,21,91,122)
                    W=mix(W,A([.437,1.482-.026*sin(.15*f),.693]),u)
                    D=orient(D,grip([1,.124,-.61],[0,-1,.48]),u);style='pinch'
            elif f<266:
                W=tr([.238*s,-.69,.067+s*.216*sin(.213*f)])
            elif f<488:
                if w=='M' and s==1:
                    q,p,_=tongs(f);D=grip([.86,-.02,.334],[0,-1,.2]);W=fist(p,D);style='grip'
                if w=='G':
                    D=grip([-s*.83,.27,.65],[0,1,0])
                    W=fist(platepos(f)+[s*.142,.002,0],D);style='grip'
            else:
                D=grip([-s*.54,.04,.843],[0,-1,0])
                W=tr([s*.212,-.303,.199])
                if (w,s) in [('M',1),('G',-1)]:
                    dx=.189*slide(f)+.041*ease(f,1696,1734) if w=='G' else 0
                    W=A([-.115*s+dx,.804+.003*sin(f*.057+s),.303])
                elif W[2]>.19:
                    W[1]=max(W[1],.801)
                if w=='M':
                    if s==-1:
                        if f<989:
                            q,p=utensil(f,r);D=grip([.71,.29,.31],[0,-1,0])
                            W=mix(fist(p,D),W,ease(f,955,983));style='grip'
                        if f>=1706:
                            q,p=utensil(f,r)
                            D=grip([.71,.29,.31],[0,-1,0])
                            W=mix(W,fist(p,D),ease(f,1706,1718));style='grip'
                    if s==1:
                        v=window(f,1120,1139,1328,1366)
                        D=orient(D,grip([.24,.78,.29]),v)
                        W=mix(W,fist(slidegrip(f,rows['G']),D),v)
                        if v>.15:style='grip'
                        if 1540<=f<1615:
                            v=window(f,1549,1567,1588,1614)
                            D=orient(D,grip([.91,.35,.07],[0,-1,.65]),v)
                            W=mix(W,finger([.182,1.079,.324],D,s),v);style='pinch'
                        if f>=1706:
                            v=ease(f,1717,1744)
                            D=grip([.24,.01,1],[0,-1,0]);W=mix(W,[-.085,.851,.521],v)
                            style='wave'
                else:
                    if s==-1:
                        if 826<=f<913:
                            v=window(f,834,853,887,910);p=ease(f,860,874)
                            D=orient(D,grip(mix([-.365,-.673,.42],[-.951,.14,-.02],p),mix([0,0,-1],[0,-1,.65],p)),v)
                            W=mix(W,finger(mix(card(f)+[.066,.106+.019*pulse(f,858,2),.004],[-.19,1.023,.328],p),D,s),v);style='pinch'
                        if f>=1647:
                            v=window(f,1647,1669,1705,1733)
                            D=orient(D,grip([-.39,.75,.22]),v)
                            W=mix(W,fist(secondgrip(f,rows['M']),D),v);style='grip'
                    elif 1330<=f<=1454 or f>=1706:
                        j=1 if f<1455 else 2
                        v=window(f,1340,1355,1427,1453) if j==1 else window(f,1706,1720,1763,1775)
                        hold=grip([-.64,.51,.01])
                        if j==1:hold=orient(hold,grip([-.78,-.175,.026],[0,-1,-.23]),ease(f,1400,1420))
                        D=orient(D,hold,v)
                        W=mix(W,fist(pinch(f,r,j),D),v);style='grip'
        elif w=='T':
            if f>=972:
                j='M' if f<1450 else 'G'
                P,Q=coronet(f,rows[j],j)
                v=1-ease(-span(f,j),1,13)
                D=grip([.1*s,-.7,.5],[-s,0,0]);W=mix(tr([.338*s,-.17,.28]),fist(P+Q@[s*.13,.052,-.012],D),v);style='grip'
            else:W=tr([s*.223,-.416,.392]);style='grip';D=R@rot(94)
        elif w=='H':
            if f<1000:
                if s==1:
                    q,p,_=clicker(f,r);D=grip([-.71,.2,-.5],[0,-1,0]);W=fist(p,D);style='grip'
            else:
                P,Q=lensbox(f,r);D=Q@grip([-s*.25,.97,.03],[0,0,1]);W=fist(P+Q@[s*.104,-.01,0],D);style='grip'
        else:
            r0=rise(w,f)
            v=(f-(940 if f<1500 else 1609)-regulars.index(w)*.49)%26.49
            clap=pulse(v,3,2.06)+pulse(v,10,2.06)
            D=R@grip([-.36*s,.943,.56],[-s,0,0])
            if w=='K':
                W=fist(tr([.1*s,-.261,.36]),D);style='grip'
            else:
                W=tr([s*(.192-.139*clap*r0),-.297+.21*r0,.318]);style='wave'
        E=elbow(S,W,s,R)
        if w in 'MG' and f>=488:
            E[2]=max(-.058,E[2])
            if (w,s) in [('M',1),('G',-1)]:
                brace=ease(W[2],.201,.292)*(1-ease(W[1],.808,.93))
                E[0]=mix(E[0],W[0]+.032*s,brace)
            E[1]=max(E[1],.678+.14*ease(E[2],.045,.182))
        yield S,E,W,D,style
def footprints(w,f,r):
    hip=local(r,[0,-.61,-.02])
    if w in 'MG' and 197<=f<266:
        return walk(w,f)[1]+[2.56+(.29 if w=='M' else -.29),0,0]
    if w in 'MG' and f<197:
        return A([[s*.129+(.251 if w=='G' else -.251)+.052*ease(f,164,197),0,.511 if w=='G' else .32] for s in (-1,1)])
    if w in 'MG' and f>=488:
        return A([[s*.102+(-.274 if w=='M' else .274+.175*slide(f)),0,.392+.041*s] for s in [-1,1]])
    R=rot(*r[3:6])
    return A([hip*[1,0,1]+(R@[s*.109,0,.375*r[18]])*[1,0,1]for s in [-1,1]])
def point(b,W,D,w,s):
    def tr(local):return W+A(local)@D.T
    c=A(skin[w])
    ball(b,W,[.03,.035,.026],c,'hide',res=6,R=D)
    ball(b,tr([0,.039,0]),[.041,.053,.022],c,'hide',res=8,R=D)
    for i in range(4):
        x=(i-1.5)*.017*s
        if i==0:
            chain=[(x,.052,0),(-.032*s,.094,.003),(-.036*s,.12,.012),(-.036*s,.144,.019)]
        else:
            l=[0,.099,.094,.085][i]
            chain=[(x,.054,0),(x,l,.012),(x,l-.007,.04),(x,.059,.044)]
        pts=tr(chain)
        tube(b,pts,[.011,.010,.009,.0075],c,'hide',res=6,axis=D[:,0])
        ball(b,pts[-1],.0078,c,'hide',res=6)
        if i==0:ball(b,pts[-1]+D@[0,-.005,-.008],[.0049,.007,.002],c*[1.04,1.12,1.18],R=D,res=5)
    thumb=tr([[-.023*s,.025,0],[-.043*s,.044,.02],[-.032*s,.061,.049],[-.008*s,.073,.05]])
    tube(b,thumb,[.019,.015,.012,.009],c,'hide',res=7)
    ball(b,thumb[-1],.009,c,res=5)
def arms(b,w,f,r,rows):
    result=[]
    for s,(S,E,W,D,style) in zip([-1,1],targets(w,f,rows)):
        if w in 'MG':
            if style=='pinch':
                sleeve(b,w,S,E,W,D,s,'custom')
                point(b,W,D,w,s)
            else:sleeve(b,w,S,E,W,D,s,style)
            if w=='G' and s==-1 and 140<f<192:
                v=window(f,140,150,179,192)
                A0=W+D@[.012,.072,.017]
                tube(b,[A0,A0+[-.038*v,.046*v,.009],A0+[-.058*v,.084*v,-.056*v]],[.021,.017,.012],skin[w],'hide',res=7)
                ball(b,A0+[-.058*v,.084*v,-.056*v],.012,skin[w],res=6)
        else:
            c=A(skin[w])
            ball(b,S,.067,cloth[w],'twill',res=6)
            tube(b,[S,.54*S+.46*E,E,.78*E+.22*W,W],[.043,.046,.039,.046,.029],c,'hide',res=8)
            tube(b,[S,.53*S+.47*E,.27*S+.73*E,.23*S+.77*E],[.059,.068,.062,.054],cloth[w],'twill',res=9)
            if w=='T':tube(b,[.32*S+.68*E,.29*S+.71*E,.19*S+.81*E],[.066,.069,.067],ivory,'twill',res=9)
            hand(b,W,D,c,style,s)
        result.append([S,E,W])
    return A(result)
def uniform(b,w,p):
    R=p.R
    tr=lambda x:A(x)@R.T+p.H
    a=np.linspace(-pi,pi,14)
    q=lambda y,rx,rz:np.stack([rx*np.sin(a),a*0-y,rz*np.cos(a)],1)
    b.grid(tr([q(.006,.052,.049),q(.136,.06,.064)]),skin[w],'hide',flip=True)
    b.grid(tr([q(y,x,z)for y,x,z in [(.085,.077,.067),(.114,.185,.09),(.174,.204,.127),(.261,.19,.144),(.406,.152,.113),(.611,.185,.129),(.689,.194,.138)]]),cloth[w],'twill',flip=True)
    for s in [-1,1]:
        b.grid(tr([[[0,-.098,.081],[s*.083,-.083,.041]],[[s*.022,-.178,.138],[s*.111,-.124,.093]]]),jade if w=='H' else ivory,'silk')
    for i in range(3):ball(b,tr([0,-.154-.036*i,.136+.006*i]),.007,ivory,m=7,res=6)
    box(b,tr([.103,-.214,.126]),[.049,.02,.005],brass,m=7,R=R)
    b.grid(tr([q(.519,.187,.137),q(.621,.196,.139),q(.846,.202,.152)]),teal,'twill',flip=True)
    for s,pt in zip([-1,1],p.feet):
        tube(b,[tr([s*.103,-.641,0]),pt+[0,.476,.03],pt+[0,.078,0]],[.09,.078,.062],dark,'twill')
        ball(b,pt+[0,.053,0],[.071,.054,.13],dark)
    return arms(b,w,p.frame,p.row,p.rows)
def figure(b,w,f,rows,actor):
    r=rows[w];strategy=registry.lookup(w)
    if strategy:
        p=strategy.pose(r,f);p.feet=footprints(w,f,r);p.rows=rows
        strategy.build(b,actor,p)
        return strategy.dress(b,actor,p)
    H=r[:3];R=rot(*r[3:6]);Q=rot(*r[6:9])
    j,fr,rnd,wd,sm,bl,br,gx,gy=r[9:18]
    if w=='M':j=max(j,chewing(f),.6*pulse(f,688,4)+.39*pulse(f,695,3))
    if w=='G':j=max(j,.31*window(f,1307,1322,1336,1372),.42*window(f,1677,1694,1708,1728))
    if w=='M':j=max(j,.23*window(f,1299,1314,1330,1352),.35*window(f,1677,1692,1706,1726))
    actor.head(b,H+R@[0,.027,0],Q,j,sm,bl,br,(gx,gy),fr,.002*sin(f*.11),rnd,wd)
    if w=='G' and 270<=f<316:
        lid=window(f,271,274,288,309)
        tmp=Batch()
        actor.head(tmp,H+R@[0,.027,0],Q,j,sm,1,br,(gx,gy),fr,.002*sin(f*.11),rnd,wd)
        for key in [('G0',1),('G2',2),('G3',2)]:
            p=b.parts[key][0][-1];target=tmp.parts[key][0][-1]
            m=((p[:,:3]-(H+R@[0,.027,0]))@Q[:,0])<0
            p[m,:3]+=lid*(target[m,:3]-p[m,:3])
    coiffure(b,w,H+R@[0,.027,0],Q)
    if w in 'MG':
        tr=suit(b,w,H,R,.063*sin(.048*f) if w=='M' else -.074)
        if w=='M':
            for i in range(10):
                ball(b,tr([(-1)**i*(.087+.025*sin(i*3)), -.183-.032*i,.114+.009*cos(i)]),[.012+.008*sin(i),.016,.012],[1.06,.966,.784],'silk',23,5,R@rot(0,0,i*43))
        legs(b,w,H,rot(0,180 if 197<=f<266 else 0),footprints(w,f,r),r[18],R)
    else:
        tr=lambda x:A(x)@R.T+H
        a=np.linspace(-pi,pi,13)
        b.grid(tr([np.stack([x*np.sin(a),a*0-y,z*np.cos(a)],1)for y,x,z in [(.014,.054,.055),(.084,.068,.062),(.123,.162,.104),(.216,.196,.139),(.456,.149,.118),(.64,.18,.129)]]),cloth[w],'silk',3,flip=True)
        legs(b,w,H,R,footprints(w,f,r),r[18],R)
        if w=='K':
            P=tr([0,-.278,.36])
            tube(b,[P-[0,.06,0],P+[0,.025,0]],[.042,.102],ivory,m=3)
            disk(b,P+[0,.019,0],.094,.002,skinny)
            tube(b,[P,P+[.127,.079,.011]],.007,iron,m=22)
    return arms(b,w,f,r,rows)
def props(b,f,r,show):
    k=cut[f]['id']
    if f<197:
        R=rot(0,-(59+45*ease(f,-3,16)));P=A([-.67,0,.015])
        box(b,P+R@[.496,1,0],[.5,1,.034],ox,'silk',3,R)
        for y in [.1,1.04,1.94]:box(b,P+R@[.5,y,.04],[.499,.024,.018],brass,m=7,R=R)
        for x in [.04,.92]:box(b,P+R@[x,1,.04],[.024,1,.018],brass,m=7,R=R)
    if 266<=f<488:
        if 'M' in show:steel(b,*tongs(f))
        if 'G' in show:porcelain(b,platepos(f),.154)
        leg(b,piece(f))
    if f<488:return
    if 'H' in show:
        if f<1000:steel(b,*clicker(f,r['H']))
        else:
            P,R=lensbox(f,r['H'])
            box(b,P,[.112,.063,.046],dark,R=R)
            box(b,P+R@[0,.082,0],[.051,.021,.02],ivory,m=6,R=R)
            for z,radius,c in [(.045,.057,iron),(.069,.048,dark),(.095,.038,teal)]:
                tube(b,[P+R@[0,0,z],P+R@[0,0,z+.026],P+R@[0,0,z+.027]],[radius,radius,.001],c,m=7,res=18)
    if k=='wave':
        P=A([-.08,.75,cart(f)+.335])
        for y in [-.45,.161]:box(b,P+[0,y,0],[.42,.026,.276],ox,'silk')
        for s in [-1,1]:
            for z in [-.228,.228]:
                tube(b,[P+[s*.38,-.659,z],P+[s*.38,.35,z]],.015,brass,m=7)
                ball(b,P+[s*.38,-.664,z],.083,dark)
            ball(b,P+[s*.38,.35,.228],.064,cherry if (f//4+s//2)%2 else bulb,m=6)
        box(b,P+[0,.274,0],[.173,.106,.142],ivory)
        crown(b,P+[0,.387,0],np.eye(3))
    if k in ('wave','encore','conduct','squeeze','policy'):return
    if 794<=f<925:
        P=card(f);R=rot(-11)
        panel(b,P,.168,.1,R,'tent')
        panel(b,P+[0,0,-.039],.168,.1,rot(11),'tent')
    if 'M' in show:
        q,p=utensil(f,r['M'])
        fork(b,q,p)
        if mouthful(f)>0 and f<957:
            ball(b,q,[.027,.018,.019],skinny,m=7,res=7)
    for w,t in [('M',972),('G',1585)]:
        if f>=t and w in show:crown(b,*coronet(f,r[w],w))
    if 1136<=f<=1331 and 'G' in show:
        g=r['G'];R=rot(*g[3:6])
        tr=lambda v:local(g,v)
        for i in [-1,1]:
            tube(b,[tr([-.108,-.194,.127]),tr([-.149,-.203+.049*i,.098]),tr([-.165,-.211+.076*i,.062])],[.011,.006,.002],cloth['G']*1.28,'silk',res=4)
    if f>=1330:
        P=printer(f)
        if k in ('feed','give','keep'):
            box(b,P-[0,.124,0],[.164,.101,.101],teal,m=3)
            box(b,P-[0,.009,0],[.164,.021,.101],dark)
            box(b,P-[0,.211,0],[.178,.017,.124],ox)
            for dx in (-.149,.149):
                tube(b,[P+[dx,-.223,.083],P+[dx,-.078,.083]],.009,brass,m=7)
            box(b,P+[0,.017,0],[.167,.024,.105],ivory)
            box(b,P+[0,.043,.037],[.114,.006,.017],dark)
            ball(b,P+[.135,.043,.069],.009,cherry,m=6)
        for j in [1,2]:
            if j==2 and f<1706:continue
            P,R=photograph(f,r['G'],j)
            box(b,P,[.087,.092,.0016],ivory,R=R)
            panel(b,P+R@[0,.007,.002],.079,.077,R,'photo'+str(j))
        if f>=1706:
            g=r['G'];R=rot(*g[3:6])
            box(b,local(g,[.121,-.314,.144]),[.094,.055,.004],cloth['G'],'check',R=R)
            box(b,local(g,[.122,-.261,.146]),[.096,.006,.006],cloth['G']*1.5,'silk',R=R)
        if f>=1712:
            P,_=utensil(f,r["M"])
            leg(b,P,rot(0,0,-5),.69)
            v=ease(f,1740,1752)
            drop=min(1,max(0,(f-1751)/6))
            y=P[1]-.029-.034*v-.111*drop**2
            ball(b,P+[0,-.023,.013],[.036,.012,.026],[.91,.23,.018],m=7,res=8)
            ball(b,[P[0],y,P[2]+.014],[.016+.009*ease(f,1757,1761),.016+.028*pulse(f,1750,4)-.007*ease(f,1757,1761),.016],[1,.35,.035],m=7,res=9)
def owners(f):
    return dict(duck='tray' if f<441 else 'tongs' if f<475 else 'G',lapel='M' if 1139<=f<1329 else 'G',crowns=['T' if f<986 else 'M','T' if f<1599 else 'G'],prints=['printer' if f<1355 else 'G' if f<1427 else 'M','printer' if f<1720 else 'G hand' if f<1763 else 'G pocket'])
