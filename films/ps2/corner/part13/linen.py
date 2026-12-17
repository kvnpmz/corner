"""The same material grid, from the four bed corners to a trifold. U spans the bed length."""
from club import *
top=1.02
def turn(f):
    return -90+max(0,827-f)*.79+3.19*pulse(f,822,6)-1.31*pulse(f,831,4)
def bedR(f):return rot(0,turn(f)+90)
def pad(b):
    box(b,[0,.524,0],[1.073,.2,.71],ox,'silk',23)
    for y in [.38,.672]:
        box(b,[0,y,0],[1.076,.006,.714],brass,m=7)
    for s in [-1,1]:
        for i in range(-7,8):
            ball(b,[i*.139,.534,s*.71],.013,brass,m=7,res=5)
        for i in range(-4,5):ball(b,[1.073*s,.534,i*.139],.013,brass,m=7,res=5)
    box(b,[0,.872,0],[1.047,.148,.683],[.702,.647,.596],'twill',0,scale=4)
    for x in np.arange(-1,1.01,.113):
        tube(b,[[x,top+.001,-.673],[x,top+.001,.673]],.002,[.46,.408,.38],res=4)
@lru_cache(None)
def base():
    b=Batch();pad(b);return b
@lru_cache(None)
def pillows():
    b=Batch()
    for s in [-1,1]:
        for i in [0,1]:
            a,v=np.meshgrid(np.linspace(-1,1,19),np.linspace(-1,1,17))
            puff=((1-v*v)*(1-a*a))**.43
            y=1.078+(1 if i==0 else -.42)*(.092*puff+.009*np.sin(31*a+9*v)*np.cos(v*12))-.035*np.exp(-4*(a*a+v*v))
            q=np.stack([.789+.24*v+.012*np.cos(7*a),y,s*.322+.331*a+.013*np.cos(v*7)],2)
            b.grid(q,[.857,.333,.33],'silk',3,flip=i==1)
            if i==0:
                for k in (0,-1):
                    tube(b,q[k],.005,bulb,res=4);tube(b,q[:,k],.005,bulb,res=4)
    return b
def pocket(s,p,f):
    lift=ease(f,881,906) if s<0 else ease(f,926,952)
    peel=ease(f,953+3*s,979+3*s)
    p0=A([s*1.061,.854,.683*p])
    p1=A([s*1.103,1.166,.398*p])
    p2=A([s*(.953+.013*sin(f*.15)),1.375-.067*p+.018*sin(.11*f+s)+.11*pulse(f,970+4*s,4)+.103*pulse(f,1166+10*p,8),.349*p-.039])
    q=mix(mix(p0,p1,lift),p2,peel)
    if f<1253:return q
    q=mix(q,[s*.834,1.398-.129*p,.201*p-.454],ease(f,1253,1298))
    q=mix(q,[s*(.313+.068*p),1.488-.122*p,.064*p-.535],ease(f,1298,1331))
    meet=ease(f,1346+11*p,1376+11*p)
    q=mix(q,[s*.014,1.486-.119*p-.016*s,.068*p-.514+.015*s],meet)
    q[1]+=.043*pulse(f,1373+11*p,8)
    return q
def drape(f,u,v):
    L,R=(np.stack([pocket(s,p,f)for p in (-1,1)]) for s in (-1,1))
    q=(1-u)*(L[0]*(1-v)+L[1]*v)+u*(R[0]*(1-v)+R[1]*v)
    a,b=u[...,0],v[...,0]; h=np.sin(pi*a);w=np.sin(pi*b)
    bow=ease(f,952,986)
    fold=ease(f,1270,1388)
    q[...,1]-=(.181*h+.131*w+.052*np.sin(13*b+8*a)*h)*bow
    q[...,1]+=bow*.028*np.sin(a*42+b*15+f*.22)*w
    q[...,0]+=fold*-.173*np.sin(2*pi*a)
    q[...,2]+=fold*(-.094*h+.028*np.sin(23*a)*w)
    q[...,1]-=fold*.234*h
    q[...,0]+=fold*.026*np.sin(a*45+b*7)*h
    flat=1.033+.006*np.sin(39*a+5*b)*np.sin(23*b)+.015*(abs(2*b-1)**8)*np.sin(39*a)
    q[...,1]=np.maximum(q[...,1],np.maximum(1.028,flat))
    return q
def thirds(f,u,v):
    a,b=u[...,0],v[...,0]
    x=(b-.5)*1.02
    z=-.514+.45*np.sin(a*pi)
    y=np.zeros_like(x)+1.048+.009*(a>.5)
    gather=ease(f,1421,1437)
    h=np.maximum(0,.13-np.sin(a*pi)*.45)
    z+=h*(1-np.cos(pi*gather))
    y+=h*np.sin(pi*gather)*.79
    for i,s in enumerate([-1,1]):
        t=pi*ease(f,1435+i*14,1450+i*14)
        d=np.maximum(0,s*x-.17)
        x-=s*d*(1-cos(t))
        y+=d*sin(t)+(.026+i*.029)*(d>.0001)*t/pi
    return np.stack([x,y,z],2)
def grid(f,n=31):
    a,b=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,19))
    u,v=a[:,:,None],b[:,:,None]
    q=drape(f,u,v)
    if f>1392:q=mix(q,thirds(f,u,v),ease(f,1392,1429))
    if f<=981:
        taut=np.stack([2.112*(a-.5),1.034+.003*np.sin(a*72)*np.cos(14*b),1.39*(b-.5)],2)
        k=np.maximum(ease(f,880,903)*(1-a)**5,ease(f,926,949)*a**5)
        q=mix(taut,q,np.maximum(k,ease(f,949,977))[...,None])
    return q
def corners(f):
    if f<=1392:return A([pocket(s,p,f) for s in (-1,1) for p in (-1,1)])
    return grid(f)[[0,-1,0,-1],[0,0,-1,-1]]
def seam(f,edge,i,j):
    hem=edge.copy()
    hem[:,1]-=(.183-.014*np.cos(33*edge[:,0]+25*edge[:,2]))*(1-ease(f,952,972))
    sgn=-1 if i==0 else 1
    if f<=981:
        t=np.linspace(0,1,len(edge))[:,None]
        for k in [-1,1]:
            dst=pocket(k,sgn,f) if j==0 else pocket(sgn,k,f)
            end=0 if k<0 else -1
            hem+=(dst-hem[end])*(1-t if k<0 else t)**6
    inside=(abs(hem[:,0])<1.05)&(abs(hem[:,2])<.685)
    hem[inside,1]=np.maximum(hem[inside,1],top+.005)
    return hem
def sheet(b,f):
    q=grid(f)
    if f>=1464:
        for i in range(4):
            y=1.044+i*.021
            box(b,[0,y,-.224],[.17,.012,.166],ivory,'twill')
            for s in [-1,1]:tube(b,[[-.17,y,-.224+s*.166],[.17,y,-.224+s*.166]],.004,cherry,res=5)
        return
    n=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    n*=np.where(n[:,:,1:2]<0,-1,1)
    b.grid(q,ivory,'twill',n=n)
    for k in [0,-1]:
        for j,edge in enumerate([q[k],q[:,k]]):
            hem=seam(f,edge,k,j)
            if f<972:b.grid(A([edge,hem]),ivory,'twill')
            tube(b,hem,.008,cherry,res=6)
    if 883<=f<=1426:
        for s in [-1,1]:
            for p in [-1,1]:
                P=pocket(s,p,f)
                if f>1392:P=mix(P,thirds(f,A([[[.5+s*.5]]]),A([[[.5+p*.5]]]))[0,0],ease(f,1392,1429))
                if P[1]<1.04:continue
                ang=np.linspace(0,2*pi,13)
                scale=.84 if s<0 else 1.07
                cups=A([P+np.stack([s*x+ang*0,scale*r*np.cos(ang),scale*r*np.sin(ang)],1) for x,r in [(.061,.032),(.035,.047),(.018,.052),(-.023,.054),(-.031,.049)]])
                b.grid(cups,ivory,'twill',flip=s>0)
                tube(b,cups[-1],.0055,cherry,res=5)
                tube(b,cups[1],.0025,[.939,.614,.34],res=4)
def bed(b,f):
    R=bedR(f)
    instance(b,base(),A([0,0,0]),R)
    if f<818:
        lift=-.603*ease(f,170,227)
        box(b,R@[1.144,1.147+lift,0],[.094,.484,.726],ox,'silk',23,R)
        for i in range(-5,6):
            tube(b,[R@[1.079,.917+lift,i*.129],R@[1.079,1.609+lift,i*.129]],.066,ox,'silk',3,res=9)
    if f<889:
        drop=ease(f,837,884)
        instance(b,pillows(),A([1.06*drop,-.611*drop,0]),R)
    if f<842:
        m=Batch();sheet(m,f)
        instance(b,m,A([0,0,0]),R)
    else:sheet(b,f)
