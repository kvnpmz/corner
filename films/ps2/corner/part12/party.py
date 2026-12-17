"""Loggia and independent rigid props, in metres."""
from villa import *
def instance(b,model,P,R=np.eye(3)):
    for key,(vs,fs,n) in model.parts.items():
        dest=b.parts.setdefault(key,[[],[],0])
        v=np.concatenate(vs).copy()
        v[:,:3]=v[:,:3]@R.T+P
        v[:,3:6]=v[:,3:6]@R.T
        dest[0].append(v);dest[1].append(np.concatenate(fs)+dest[2]);dest[2]+=n
def disk(b,P,r,d,c,m=0):
    tube(b,[P-[0,d,0],P+[0,d,0],P+[0,d+.001,0]],[r,r,.0001],c,m=m,res=28,axis=[1,0,0])
def glass(b,P):
    disk(b,P,.034,.003,brass,7)
    tube(b,[P,P+[0,.078,0],P+[0,.104,0],P+[0,.168,0],P+[0,.169,0]],[.004,.005,.033,.031,.001],[1,.74,.36],m=7,res=12)
def settings(b,P,r,n):
    floor=P-[0,P[1],0]
    tube(b,[floor+[0,.026,0],P-[0,.053,0],P,P+[0,.001,0]],[r+.04,r+.008,r,.0001],ivory*.93,'silk',23,res=38,axis=[1,0,0])
    disk(b,P-[0,.09,0],r+.02,.024,brass,7)
    for i in range(n):
        R=rot(0,i*360/n)
        q=P+R@[0,.014,r-.185]
        disk(b,q,.143,.008,brass,7);disk(b,q+[0,.012,0],.131,.004,ivory)
        box(b,q+[0,.024,0],[.047,.005,.103],[.56,.127,.208],'silk',23,R)
        glass(b,q+R@[.14,0,-.139])
        for s in (-1,1):
            box(b,q+R@[s*.152,.004,0],[.006,.004,.094],brass,m=7,R=R)
    if n>=4:
        urn(b,P,.114);spray(b,P+[0,.22,0],.169,21,6,True)
def loggia():
    b=Batch()
    rng=np.random.default_rng(77)
    y,x=np.mgrid[:1024,:1024]
    u=np.where((x//256+y//256)%2,x,y);v=x+y-u
    grain=.92+.065*np.sin(u*.32+.9*np.sin(v*.032))+.043*rng.normal(size=x.shape)+rng.uniform(-.135,.135,(16,4))[u//64,v//256]
    grain*=np.where((u%64<2)|(v%256<2),.48,1)
    register('parquet',Image.fromarray(np.uint8(np.clip(grain[:,:,None]*[174,104,66],0,255))))
    box(b,[0,-.037,0],[11,.036,11],[1.08,1.05,1.14],'parquet',21,scale=12)
    box(b,[0,3,0],[10.5,8,10.5],[.004,.068,.258],m=6)
    for i in range(52):
        a=rot(0,i*360/52);p=a@[0,.45,9+rng.uniform(-1,1)]
        ball(b,p,[1.6,rng.uniform(1,4.7),1],A([.05,.17,.155])*rng.uniform(.61,1.34),'stone',5,res=8)
        for j in range(5):ball(b,p+a@[rng.uniform(-.7,.7),rng.uniform(0,2.4),-1.11],.024,[1.1,.64,.31],m=6,res=5)
    for k in range(4):
        R=rot(0,k*90)
        at=lambda v:A(v)@R.T
        for i in range(-2,3):
            p=at([i*3,0,-6])
            box(b,p+[0,1.53,0],[.17,1.53,.17],stone*.83,'stone',scale=4)
            for h in [.16,2.29,2.4]:
                box(b,p+[0,h,0],[.234,.068,.234],brass if h==2.29 else stone,'stone',7 if h==2.29 else 0)
            if i==2:continue
            for j in range(15):
                a=(j+.5)*pi/15
                box(b,p+at([1.5+1.49*cos(a),2.42+1.49*sin(a),0]),[.178,.157,.194],stone*(.87+.09*(j%2)),'stone',R=R@rot(0,0,90+a*180/pi))
            for s in [-1,1]:
                panel(b,p+at([s*.74,.56,.47]),.92,.88,R,'sprig',m=27)
    for z in [-5,-3,-1,1,3,5]:
        path=[A([x,2.44+.043*x*x+.06*sin(z*3),z-.19*x]) for x in np.linspace(-5.6,5.6,29)]
        tube(b,path,.009,oak,res=4)
        for P in path:
            tube(b,[P,P-[0,.078,0]],.01,brass,res=5)
            ball(b,P-[0,.096,0],[.052,.067,.052],[1.56,1.01,.473],m=6,res=7)
    for x,z in [(-3.72,-2.36),(3.68,-2.48),(-3.72,2.18),(3.81,2.36),(.1,-4.64)]:
        settings(b,A([x,.807,z]),.818,8)
    settings(b,A([-1.57,.79,-1.7]),.67,4)
    settings(b,A([.12,.745,-1.72]),.34,1)
    for x in [-1.76,-1.09]:chair(b,A([x,0,-2.59]),2)
    chair(b,A([1.37,0,-1.63]),2)
    box(b,[-1.95,.092,-3.93],[1.33,.092,.66],oak,'wood')
    box(b,[-2.63,.65,-3.46],[.64,.42,.174],[.113,.065,.052],'wood')
    for i in range(28):
        x=-3.22+i*.043
        box(b,[x,1.077,-3.46],[.02,.022,.132],ivory)
        if i%7 not in (2,6):box(b,[x+.023,1.103,-3.498],[.012,.025,.073],[.06]*3)
    for x,h in [(-1.85,.99),(-1.07,.91),(-.79,1.23)]:
        q=A([x,h,-3.4])
        tube(b,[q,q-[0,h,0]],.018,brass)
        disk(b,q,.194,.015,brass,7)
        if h<1.1:disk(b,q-[0,.116,0],.183,.095,rose)
    return b
