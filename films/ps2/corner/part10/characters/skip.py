"""Skip. The face adapter uses the original head topology, replacing scalp and brows."""
from math import sin,cos,pi
import numpy as np
from types import SimpleNamespace
A=np.array
height=1.644
iris=(148,172,164)

def paint(key):
    import paint as maps
    from company import readtex,register,Image,ImageDraw,ImageFont,bell
    maps.IRIS[key]=iris
    for i in '23':register(key+i,maps.eyes(key))
    face=readtex('M0')*[.935,.895,.918]
    atlas=face.transpose(1,0,2)[:,::-1]
    y,x=np.mgrid[:1024,:1024]
    r=abs(x-495)
    mask=bell(((y-833)/13)**4)*bell(((r-37)/26)**4)
    atlas[:]=atlas*(1-mask[:,:,None])+atlas[np.maximum(0,y-24),x]*mask[:,:,None]
    grain=np.random.default_rng(108).normal(.2,.07,x.shape)
    atlas*=1-(bell((y-957)/27)*bell((r/75)**4)*grain)[:,:,None]
    register('T0',Image.fromarray(np.uint8(np.clip(face,0,255))))
    register('curls',Image.fromarray(np.uint8(readtex('Mhair')*[.44,.46,.54])))
    belt=Image.new("RGB",(1536,64),"#151423")
    d=ImageDraw.Draw(belt)
    d.text((0,6),"   after hours     "*8,"#a4a2aa",font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans.ttf',42))
    d.line((0,3,1536,3),fill='#938d9b',width=2)
    register('band',belt)
    y,x=np.mgrid[:512,:512]
    denim=.78+.09*np.cos(1.63*x+.76*y)+.06*np.random.default_rng(42).standard_normal(x.shape)
    denim+=.09*np.sin(.052*x+.03*y)+.09*np.cos(.38*y+.05*x)*bell((y-462)/35)
    register('denim',Image.fromarray(np.uint8(255*np.clip(denim,0,1))))
    return dict(skin=A([.856,.548,.426]),jeans=A([.167,.17,.201]))

def cast(key,materials):
    from company import Actor,bell,smooth
    import copy
    # Actor builds the original maps, so keep the existing hero untouched by adapting a shallow clone.
    from company import originals
    a=copy.copy(originals["M"])
    a.role=key
    a.r=copy.copy(a.r)
    a.r.geo=a.r.geo.copy()
    p,*rest=a.r.geo[0]
    p=p.copy()
    x,y,z=p.T
    u=x-.006
    x+=u*.187*bell((y-.731)/.052)*smooth((abs(u)-.012)/.04)
    z+=.015*bell((y-.782)/.02)*bell(u/.015)*smooth((z-.105)/.032)
    y-=.006*bell((y-.778)/.018)*bell(u/.014)*smooth((z-.11)/.027)
    z+=.009*bell((y-.706)/.021)*bell(u/.044)*smooth((z-.1)/.034)
    y-=.009*bell((y-.701)/.027)
    a.r.geo[0]=(p,*rest)
    a.skin=materials['skin'];a.lip=A([.64,.282,.235]);a.materials=materials
    return a

def pose(row,frame):
    from rig import rot
    R=rot(*row[3:6])
    H=row[:3]
    Q=rot(*row[6:9])
    p=SimpleNamespace(H=H,R=R,Q=Q,head=H+R@[0,.027,0],row=row,frame=frame)
    p.at=lambda x:H+A(x)@R.T
    p.face=lambda x:p.head+A(x)@Q.T
    return p

def build(b,a,p):
    from company import Batch,ball,tube,box,hand,rot,mix
    c=a.skin
    row=p.row
    jaw,fr,rnd,wide,sm,bl,br,gx,gy=row[9:18]
    pocket,brace=row[21:23]
    h=Batch()
    laugh=max(0,sm-.6)
    a.head(h,p.head,p.Q,min(1,jaw+1.12*laugh),sm,bl-.71*br*(1-bl),br,(gx*.84,gy),min(1,fr+.95*laugh),0,rnd+.19*(1-min(1,sm*2)),wide+.38*laugh)
    for (t,m),(v,f,n) in h.parts.items():
        if t=='Thair':continue
        for data,indices in zip(v,f):
            b.add(data[:,:3],data[:,3:6],data[:,6:8],indices-indices.min() if t=='' else indices,data[:,8:],t,m)
    at=p.at
    fc=p.face
    dark=[.12,.085,.081]
    # Dense cap, scalloped edge and loose corkscrews
    ball(b,fc([0,.097,-.024]),[.101,.079,.108],[1]*3,"curls",3,res=12,R=p.Q)
    for i in range(24):
        ang=i*2*pi/24
        x,y,z=.079*sin(ang),.092+.022*cos(ang)+.007*sin(i*7),-.021+.103*cos(ang)
        ball(b,fc([x,y,z]),[.029,.028+.006*sin(ang*3),.028],[.84+i%4*.1]*3,"curls",3,res=6,R=p.Q@rot(10,i*15,i*36))
    for i in range(11):
        x=(i-5)*.016
        ball(b,fc([x,.137+.013*sin(2*i),.053+.008*cos(i*3)]),[.023,.024,.027],[1.53,1.34,1.31],"curls",3,res=5,R=p.Q@rot(22,i*42))
    for i in range(7):
        x=(i-3)*.016
        y=.103+.009*sin(2*i)
        tube(b,fc([[x,y+.018,.081],[x+.009,y+.002,.097],[x+.004,y-.011,.098],[x-.005,y-.012,.096],[x-.008,y-.006,.096]]),[.009,.008,.006,.004,.001],[.194,.127,.097],"hide",3,res=5)
    for s in (-1,1):
        up=br*(.011 if s<0 else .004)-.003
        # Locate the brow along the moving face itself, including its asymmetric lift.
        data,idx,_=h.parts["T0",1]
        face=(np.concatenate(data)[:,:3]-p.head)@p.Q
        v=face[np.concatenate(idx).reshape(-1,3)]
        v=v[(v[:,:,2].max(1)>.021)&(v[:,:,1].max(1)>.038)]
        m=v[:,0]
        u=v[:,1]-m
        t=v[:,2]-m
        det=u[:,0]*t[:,1]-u[:,1]*t[:,0]+1e-19
        points=A([[s*.011,.066+up],[s*.026,.069+up],[s*.036,.071+up],[s*.046,.073+up*.84],[s*.056,.071+up*.73],[s*.063,.068+up*.49],[s*.068,.063]])
        chain=[]
        for x,y in points:
            ax=((x-m[:,0])*t[:,1]-(y-m[:,1])*t[:,0])/det
            ay=((y-m[:,1])*u[:,0]-(x-m[:,0])*u[:,1])/det
            valid=(ax>=0)&(ay>=0)&(ax+ay<=1)
            depth=np.max((m[:,2]+ax*u[:,2]+ay*t[:,2])[valid],initial=.036)
            chain.append([x,y,depth+.0033])
        tube(b,fc(chain),[.0057,.007,.007,.0065,.005,.003,.001],dark,"hide",res=7)
    tube(b,at([[0,.024,-.024],[0,-.074,-.021],[0,-.182,-.022],[0,-.27,-.015]]),[.069,.082,.123,.119],c,'hide',res=12)
    # Shared seams along ribs and sternum. Contours are offsets of one skin.
    v,y=np.meshgrid(np.r_[-pi,-2.5,-1.98,np.linspace(-1.57,1.57,21),1.98,2.5,pi],
        [.077,.103,.139,.174,.203,.241,.263,.276,.289,.306,.333,.352,.369,.393,.424,.439,.456,.483,.514,.544,.589,.67])
    radius=np.interp(y,[.077,.14,.196,.269,.352,.46,.54,.67],[.082,.218,.256,.238,.201,.166,.151,.166])
    depth=np.interp(y,[.077,.14,.21,.33,.5,.67],[.088,.132,.163,.146,.119,.122])
    x=radius*np.sin(v)
    def dome(x0,y0,rx,ry):
        return np.exp(-((abs(x)-x0)/rx)**2-((y-y0)/ry)**4)
    chest=dome(.113,.215,.113,.071)
    abswall=sum(dome(.057,.326+.077*i,.048,.034) for i in range(3))
    groove=np.exp(-(x/.012)**2-((y-.29)/.203)**4)
    front=np.maximum(0,np.cos(v))
    z=depth*np.cos(v)-.015+front*(.052*chest+.026*abswall-.006*groove)
    shade=(.947+.067*chest+.048*abswall-.12*groove-.08*dome(.112,.293,.123,.014))
    b.grid(at(np.stack([x,-y,z],2)),shade[:,:,None]*c,'hide',flip=True)
    for s in [-1,1]:
        shrug=.033*bl
        ball(b,at([.145*s,-.253,.153]),[.012,.01,.004],c*[.73,.53,.49],'hide',res=6,R=p.R@rot(0,39*s))
        S=at([s*.226,-.168+shrug,-.009])
        E=at([s*.269,-.424+shrug,-.041])
        W=at([s*.125,-.7,.1])
        arm=1-pocket
        W=mix(W,at([s*.51,-.302,.251]),arm)
        E=mix(E,at([s*.396,-.341,.023]),arm)
        if s==1:
            W=mix(W,p.feet[1]+p.baseR@[.006,.632,.149],brace)
            E=mix(E,(W+S)/2+p.baseR@[.038,0,-.088],brace)
        ball(b,S,[.113,.111,.121],c,'hide',res=8,R=p.R)
        tube(b,[S,.48*S+.52*E,E,.75*E+.25*W,.27*E+.73*W,W],[.099,.093,.061,.071,.047,.034],c,'hide',res=11,axis=p.R[:,0])
        # Fingers fold into the slit. In the bend the right hand spreads on the thigh.
        spread=brace if s==1 else 0
        hand(b,W,p.baseR@rot(213-96*arm-39*spread,-s*9,-11*s*(1-spread)),c,"wave" if arm>.4 or spread>.6 else "loose",s)
    ball(b,at([0,-.538,.107]),[.009,.012,.004],c*.51,res=5,R=p.R)

def dress(b,a,p):
    from company import ball,tube,box,rot
    at,fc=p.at,p.face
    black=A([.064,.058,.068]); denim=a.materials['jeans']
    for s in (-1,1):
        ball(b,fc([s*.046,.142,.083]),[.048,.026,.008],[.1,.105,.119],m=21,res=9,R=p.Q@rot(-37,s*17))
        tube(b,fc([[s*.08,.15,.054],[s*.098,.117,0],[s*.089,.054,-.034]]),.004,black,res=5)
    tube(b,fc([[-.028,.141,.083],[.028,.152,.074]]),.005,black,res=5)
    v=np.linspace(-pi,pi,17)
    def ring(y,w,d):
        return at(np.stack([w*np.sin(v),0*v-y-.016*np.cos(v),d*np.cos(v)-.01],1))
    b.grid(A([ring(.567,.161,.126),ring(.614,.164,.129)]),[1]*3,'band',flip=True)
    b.grid(A([ring(.605,.167,.134),ring(.658,.181,.143)]),black,'hide',21,flip=True)
    box(b,at([0,-.647,.136]),[.035,.021,.005],[.49,.43,.328],m=7,R=p.R)
    box(b,at([0,-.647,.14]),[.028,.015,.006],black,R=p.R)
    b.grid(A([ring(.656,.18,.142),ring(.735,.193,.143),ring(.803,.182,.113)]),denim,'denim',flip=True)
    for s,F in zip((-1,1),p.feet):
        Q=p.baseR@rot(0,s*7)
        tr=lambda x:F+Q@x
        c=a.skin
        ball(b,tr([0,.015,.042]),[.067,.014,.149],black,res=9,R=Q)
        ball(b,tr([0,.055,.022]),[.054,.04,.119],c,'hide',res=8,R=Q)
        for i in range(5):
            ball(b,tr([s*(i-2)*.021,.04,.149-.004*i]),[.013,.018,.032-.002*i],c,'hide',res=5,R=Q)
        tube(b,[tr([-.058,.022,.035]),tr([-.045,.074,.061]),tr([0,.066,.132]),tr([.045,.074,.061]),tr([.058,.022,.035])],.011,black,res=5)
        hip=at([s*.088,-.68,0])
        q=[]
        for u,w in [(0,.089),(.1,.119),(.32,.107),(.46,.104),(.51,.113),(.57,.104),(.76,.11),(.84,.107),(.89,.122),(.935,.11)]:
            rad=w+.006*np.sin(v*4+u*19)
            off=np.stack([rad*np.sin(v),.014*np.cos(3*v+u*41),rad*1.11*np.cos(v)+(.038+F[1])*sin(pi*u)],1)
            q.append((1-u)*hip+u*F+off@Q.T)
        b.grid(A(q),denim,'denim',flip=True)
        rim=at([[s*.096,-.672,.133],[s*.135,-.722,.146],[s*.184,-.761,.108]])
        tube(b,rim,.005,denim*1.75,res=5)
        b.grid(A([rim,at([[s*.098,-.745,.149],[s*.131,-.782,.142],[s*.194,-.79,.084]]),at([[s*.096,-.842,.132],[s*.135,-.836,.131],[s*.184,-.84,.086]])]),denim,"denim",flip=s>0)
        tube(b,A(q)[1:,12 if s>0 else 4],.003,denim*1.48,res=4)
