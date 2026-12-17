from types import SimpleNamespace
import copy,numpy as np
A=np.array
spec={'H':('D',[.96,.879,.787],[.67,.55,.45],[.049,.533,.398],(103,65,31),.052),
      'T':('M',[.795,.716,.65],[.235,.204,.198],[1,.959,.794],(68,47,34),.163)}
def paint(k):
    from company import readtex,register,Image,cloth,paint as textures
    base,tint,dye,color,iris,jaw=spec[k]
    cloth[k]=A(color)
    textures.IRIS[k]=iris
    for suffix,c in [('0',tint),('hair',dye)]:
        register(k+suffix,Image.fromarray(np.uint8(np.clip(readtex(base+suffix)*c,0,255))))
    for i in '23':register(k+i,textures.eyes(k))
    return dict(base=base,tint=A(tint),jaw=jaw)
def cast(k,materials):
    from company import originals,bell,smooth
    a=copy.copy(originals[materials['base']])
    a.role=k;a.r=copy.copy(a.r);a.r.geo=a.r.geo.copy()
    a.skin=a.skin*materials['tint']
    a.lip=A([.78,.12,.128]) if k=='H' else a.lip*materials['tint']
    p,*rest=a.r.geo[0];p=p.copy()
    x,y,z=p.T;u=x-.007
    x+=u*materials['jaw']*bell((y-.723)/.043)*smooth((abs(u)-.018)/.031)
    y-=materials['jaw']*.05*bell((y-.695)/.026)
    z-=.004*bell((y-.78)/.013)*bell(u/.013)*smooth((z-.105)/.032)
    a.r.geo[0]=(p,*rest)
    return a
def build(b,a,p):
    from company import ball,tube,gold
    j,fr,rnd,wd,sm,bl,br,gx,gy=p.face
    a.head(b,p.head,p.Q,j,sm,bl,br,(gx,gy),fr,0,rnd,wd)
    at=lambda v:p.head+A(v)@p.Q.T
    if a.role=='H':
        for s in (-1,1):ball(b,at([s*.081,-.026,.018]),.008,gold,m=7,res=5)
        ball(b,at([0,.119,-.065]),.052,gold,m=7,res=8)
        tube(b,at([[0,.12,-.048],[0,.167,-.119],[.043,.145,-.173],[.107,.039,-.17],[.14,-.132,-.124],[.13+.026*np.sin(p.frame*.16),-.205,-.09]]),[.035,.062,.054,.045,.028,.002],[.146,.077,.062],'silk',3,res=9)
def dress(b,a,p):
    from business import uniform
    return uniform(b,a.role,p)
def pose(row,frame):
    from rig import rot
    H=row[:3]
    R=rot(*row[3:6])
    return SimpleNamespace(H=H,R=R,Q=rot(*row[6:9]),head=H+R@[0,.027,0],
                           face=row[9:18],seat=row[18],row=row,frame=frame)

