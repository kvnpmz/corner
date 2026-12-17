"""Family face and costume adapters. Preserve the source eye and mouth meshes."""
from types import SimpleNamespace
from math import sin,cos
import copy,numpy as np
A=np.array
spec={
'Y':('D',[.96,.897,.87],[2.26,4.12,5.75],[.74,.069,.226],(92,151,98),.095),
'Q':('G',[.98,.925,.885],[.205,.223,.275],[1.045,1.012,.937],(114,135,81),.24),
'H':('M',[.84,.77,.71],[.37,.35,.36],[.086,.081,.111],(88,63,38),-.115)}
def paint(k):
    from company import readtex,register,Image,cloth,paint as textures
    base,tint,dye,color,iris,jaw=spec[k]
    cloth[k]=A(color)
    textures.IRIS[k]=iris
    face=readtex(base+'0')*tint
    if k!='H':
        atlas=face.transpose(1,0,2)[:,::-1]
        y,x=np.mgrid[:1024,:1024]
        u=abs(x-495)
        for i in (-1,0,1):
            atlas*=(1-.125*np.exp(-((y-840-i*.23*(u-68))/1.55)**2-((u-76)/13)**2))[:,:,None]
    for suffix,data in [('0',face),('hair',readtex(base+'hair')*dye)]:
        if k=='Y' and suffix=='hair':data=data.mean(2)[:,:,None]*A([1.02,1.05,1.11])
        register(k+suffix,Image.fromarray(np.uint8(np.clip(data,0,255))))
    for i in '23':register(k+i,textures.eyes(k))
    return dict(base=base,tint=A(tint),jaw=jaw)
def cast(k,materials):
    from company import originals,bell,smooth
    a=copy.copy(originals[materials['base']])
    a.role=k;a.r=copy.copy(a.r);a.r.geo=a.r.geo.copy()
    a.skin=a.skin*materials['tint']
    a.lip=A([.74,.113,.18]) if k=='Y' else a.lip*materials['tint']**.9
    p,*rest=a.r.geo[0];p=p.copy()
    x,y,z=p.T;u=x-.007
    x+=u*materials['jaw']*bell((y-.723)/.043)*smooth((abs(u)-.018)/.031)
    y-=materials['jaw']*.05*bell((y-.695)/.026)
    z+=dict(Y=.002,Q=.005,H=-.004)[k]*bell((y-.78)/.013)*bell(u/.013)*smooth((z-.105)/.032)
    a.r.geo[0]=(p,*rest)
    if k=='H':
        q,n,uv=a.hair
        q=q.copy()
        q[:,:,1]-=.013*smooth((q[:,:,1]-.846)/.05)
        a.hair=q,n,uv
    return a
def build(b,a,p):
    from company import ball,tube,gold,rot
    j,fr,rnd,wd,sm,bl,br,gx,gy=p.face
    if a.role=="H" and p.frame<116:
        from acting import window
        rnd=window(p.frame,28,44,65,75)
    a.head(b,p.head,p.Q,j,sm,bl,br,(gx,gy),fr,0,rnd,wd)
    at=lambda v:p.head+A(v)@p.Q.T
    if a.role=='Y':
        for s in (-1,1):
            ball(b,at([s*.081,-.026,.018]),.009,gold,m=7,res=6)
            for i in range(4):
                path=[[s*.012,.127-i*.008,.061-i*.044],[s*.055,.146-i*.011,.055-i*.04],[s*.084,.098-i*.016,.037-i*.036],[s*.088,.059-i*.021,.017-i*.032],[s*.072,.03-i*.024,-.032-i*.023]]
                tube(b,at(path),[.019,.03,.021,.017,.007],[.86,.855,.843],'silk',3,res=7)
        ball(b,at([0,.034,-.088]),[.086,.082,.062],[.79,.768,.72],'silk',3,res=10,R=p.Q)
    if a.role=='Q':
        for s in (-1,1):
            for i in range(4):
                tube(b,at([[s*.076,.029,.045-.012*i],[s*.087,.072,.036-.014*i],[s*.066,.104,-.041-.012*i],[s*.043,.085,-.078]]),[.004,.012,.013,.004],[.82,.81,.76],'silk',3,res=5)
        for s in (-1,1):
            tube(b,at([[.002,-.009,.099],[s*.015,-.011,.098],[s*.031,-.018,.088]]),[.005,.006,.002],[.28,.222,.21],res=6)
def dress(b,a,p):
    from company import upper,dress as gown,legs,ball,tube,box,gold
    from business import arms,caught_legs
    k=a.role
    if k=='Y':
        gown(b,k,p.H,p.R,p.frame*.13,p.seat,p.feet)
    else:
        def finish(b,tr):
            wine=[.49,.045,.099]
            for s in (-1,1):
                ball(b,tr([s*.028,-.112,.101]),[.035,.023,.013],wine if k=='Q' else [.06,.053,.08],m=3,R=p.R,res=7)
                if k=='Q':
                    path=A([[s*x,-y,z] for x,y,z in [(.126,.631,-.135),(.144,.34,-.147),(.14,.155,-.122),(.145,.097,-.052),(.146,.109,.063),(.142,.208,.121),(.128,.286,.137),(.115,.454,.119),(.104,.622,.122)]])
                    b.grid(tr(A([path-[.018,0,0],path+[.018,0,0]])),wine,'silk',23)
                    box(b,tr([s*.115,-.446,.123]),[.022,.015,.006],gold,m=7,R=p.R)
            if k=='H':
                for i in range(5):
                    ball(b,tr([.124+.017*sin(i*2.4),-.214+.016*cos(i*2.4),.117+i*.002]),.019,[1.22,1.19,1.11],m=23,res=6)
        upper(b,k,p.H,p.R,p.frame*.082,None,1.145 if k=='Q' else 1,finish)
        if k!='Q' or not caught_legs(b,p):legs(b,k,p.H,p.legsR,p.feet,p.seat,p.R)
    return arms(b,k,p.frame,p.row,p.rows,shoulder=dict(Q=.218,Y=.158,H=.19)[k])
def pose(row,frame):
    from rig import rot
    H=row[:3]
    R=rot(*row[3:6])
    return SimpleNamespace(H=H,R=R,Q=rot(*row[6:9]),head=H+R@[0,.027,0],
                           face=row[9:18],seat=row[18],row=row,frame=frame)

