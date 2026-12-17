"""The passenger. +Z is forward, Y is up. Coordinates relative to the rail."""
from model import A,O,X,Y,Z,np,rx,ry,rz,sat,ease,mix,pi,sin,cos,norm,data,col

head=dict(np.load(data/"renzo.npz"))
def gauss(x):
    return np.exp(-x*x)

def surface(m,p,uv,c,tex,tag=0,smooth=.48):
    p=A(p)
    rows,cols=p.shape[:2]
    i=np.arange(p.shape[0]*cols).reshape(rows,cols)[:-1,:-1].flatten()
    faces=np.stack([i,i+1,i+1+cols,i+cols],1)
    m.mesh(p.reshape(-1,3),faces,A(uv).reshape(-1,2),c,tex,smooth,tag)

def hair(m,t):
    # The first row follows the temple and wraps up and over the ear.
    line=A([(0,60,98),(18,64,94),(37,61,83),(46,56,73),(53,41,60),(59,38,50),(68,8,32),
        (71,-20,22),(74,-24,13),(74,4,10),(74,13,-5),(76,6,-26),(68,-31,-44),
        (56,-52,-65),(29,-58,-86),(0,-65,-96)])
    root=np.r_[line[:0:-1]*[-1,1,1],line]*1.
    a=np.unwrap(np.arctan2(root[:,0],root[:,2]))
    root[:,1]+=3*np.sin(a*4+.3)-4*np.cos(7*a)+4*np.cos(a)
    rng=np.random.default_rng(719)
    p=[root*[.93,1,.918],root]
    for i,(w,h,d,off) in enumerate([(81,59,104,0),(82,79,99,-3),(65,106,84,-9),(42,118,55,-11),(9,122,15,-7),(0,123,0,-9)]):
        ring=np.stack([w*np.sin(a)+off,h+9*np.cos(a)-6*np.sin(3*a),d*np.cos(a)-7],1)
        if i==0:
            ring=mix(root,ring,.42)*[1.06,1,1.044]
        if i<4:
            ring+=rng.uniform(-2.3,2.3,ring.shape)
        else:
            ring[:,1]=h
        ring[-1]=ring[0]
        p.append(ring)
    p=A(p)
    v=[.02,.04,.22,.38,.53,.69,.78,.84]
    u=np.stack(np.meshgrid(a/pi,v),2)
    u[:,:,0]+=np.sin(u[:,:,1]*4+u[:,:,0]*5)*.065
    c=A([.43,.74,.94,1.22,1.24,1.04,1.,1.]).repeat(len(a))
    surface(m,p*.001,u,c[:,None]*[1.09,1.09,1.16],"locks",3,.16)
    # Waved locks in broad wedges. A slight lift in the breeze at the tips.
    for j,(pts,rs) in enumerate([
        ([(42,59,72),(32,91,85),(-9,106,86),(-45,93,79),(-58,71,61),(-63,49,54)],[7,21,26,20,14,2]),
        ([(32,70,78),(17,87,95),(-3,88,99),(-26,76,99),(-45,67,84),(-54,64,68)],[7,12,14,13,10,3]),
        ([(0,86,97),(-25,82,98),(-40,65,92),(-44,46,86),(-56,35,70)],[8,9,11,7,.3]),
        ([(-35,82,85),(-58,81,73),(-68,61,54),(-75,46,30),(-79,41,8),(-78,54,-18)],[6,13,17,13,9,.5]),
        ([(33,65,83),(53,78,68),(69,63,48),(78,49,11),(78,44,-18),(70,47,-41)],[5,15,17,14,11,2]),
        ([(48,53,69),(66,49,49),(76,29,21),(77,23,-4),(78,33,-21)],[3,9,10,8,1]),
        ([(-49,55,70),(-63,52,55),(-74,36,33),(-77,20,11),(-81,22,-16)],[3,11,10,8,1]),
        ([(-62,18,-45),(-70,-8,-47),(-68,-36,-52),(-56,-62,-53)],[7,12,9,1]),
        ([(62,18,-45),(70,-8,-47),(68,-36,-52),(56,-62,-53)],[7,12,9,1]),
    ]):
        p=A(pts)*.001
        p[-1]+=.003*sin(t*4.8+j)*A([.7,1,.4])
        c=np.linspace(1.33,.76,len(pts))[:,None]*[1,1.04,1.12]
        m.tube(p,A(rs)*.001,c,"locks",7,.16,3,tile=(.48,.83))

def face(m,t,blink,smile,brow,gaze,look):
    d=head
    base=d["base"]
    x,y,z=base.T
    asym=.8+.25*ease((-x+.015)/.035)
    p=base+d["close"]*blink+smile*asym[:,None]*d["smile"]+brow*d["brow"]+.25*brow*d["inner"]+(-.215+.52*smile)*(1-blink)*d["squint"]
    p[:,0]*=1+.107*gauss((y+.086)/.034)*ease((z+.011)/.069)
    p[:,2]-=.006*ease((z-.094)/.018)*gauss((y+.04)/.021)
    p[:,1]+=.004*ease((-y-.078)/.035)
    p[:,0]*=1+.052*gauss((y+.003)/.016)*ease((z-.045)/.021)
    taper=ease((-y-.057)/.061)*ease((.049-z)/.055)
    taper=np.maximum(taper,ease((-y-.084)/.045)*ease((.061-z)/.038))
    p[:,[0,2]]*=1-.88*taper[:,None]
    p[:,1]+=.082*ease((-y-.117)/.047)
    p[:,2]-=.019*ease((-y-.118)/.033)
    p[:,1]+=.009*ease((-y-.109)/.012)*ease((.064-z)/.019)
    p[:,1]+=.003*brow*gauss((y-.017)/.014)*gauss((x+.031)/.022)*ease((z-.05)/.018)
    p[:,0]*=1+.04*ease((abs(x)-.066)/.015)
    m.mesh(p,d['faces'],d['uv']*[1,-1]+[0,1],base*1000,"head",.85,1)
    hair(m,t)
    for s in [-1,1]:
        center=d['eye']*[1.052*s,1,1]+[0,-.0014,.0001-.002*blink]
        with m.at(center):
            m.ball(O,[.0169,.0146,.0154],"967560","flat",18,spec=5)
            with m.at(O,ry(gaze+10*s)@rx(-look)):
                m.ball([0,0,.01375],[.0074,.0067,.00206],"40251a","flat",14,spec=5)
                m.ball([0,0,.01525],[.0045,.004,.00094],"170f10","flat",10,spec=5)
                m.ball([-.0023,.0023,.01594],.00083,"d3aa79","flat",6,spec=-1)

def draw(m,t):
    turn=ease((t-1.52)/1.02)
    react=ease((t-2.64)/.91)
    nod=.074*gauss((t-4.13)/.26)
    blink=max(ease((t-b)*16)-ease((t-b-.099)*9) for b in (1.6,4.02))
    smile=.027+.433*react+.116*gauss((t-3.57)/.47)-.153*ease((t-4.3)/1.1)
    brow=.19+.92*gauss((t-2.79)/.39)+.18*react
    breathe=.005*sin(t*2.1)+.005*gauss((t-2.21)/.53)-.003*gauss((t-4.27)/.33)
    H=A([.009-.029*turn,.506+breathe-.007*turn-.1*nod,-.049+.022*turn])
    yaw=41-34*turn+1.8*sin(t*2)
    pitch=-2+4*turn+nod*97+2*sin(t*2.5)
    roll=-6+13*turn-4*ease((t-3.47)/.6)
    gaze=-1.-20*ease((t-1.39)/.13)+(15+1.44*(t-3))*turn
    with m.at(H,(ry(yaw)@rz(roll)@rx(pitch))*1.055):
        face(m,t,blink,smile,brow,gaze,pitch-2)

    suit(m,t,H,breathe,turn)

def suit(m,t,H,breath,turn):
    S=A([-.037+.011*turn,.278+breath,-.167+.021*turn])
    R=ry(19-12*turn)@rz(-5+3*turn)
    low=S+R@[.005,.080,.058]
    theta=np.arange(13)*pi*2/13.
    neck=[]
    tones=[]
    for h,dx,dz,r,shade in [
        (low[1]-.021,low[0],low[2]-.004,.053,.70),(low[1],low[0],low[2],.063,.955),
        (low[1]+.019,low[0],low[2]+.006,.061,1.04),
        (H[1]-.078,H[0]-.004,H[2]-.038,.054,.78),(H[1]-.046,H[0]-.003,H[2]-.018,.052,.78),(H[1],H[0],H[2],.04,.75)]:
        neck.append(np.stack([dx+r*np.sin(theta),h+0*theta,dz+r*np.cos(theta)],1))
        tones.append(shade*(1-.14*gauss((1-np.cos(theta-.34))/.43)-.072*np.cos(5*theta+20*h)))
    m.rings(A(neck),A(tones).reshape(-1,1)*col("b5693f"),"flesh",.49,6,tile=(1.42,1.))
    with m.at(S,R):
        # Front cloth wraps a squarish torso. The collar, near shoulder
        # and chest panels slope separately from the waist.
        chest=[]
        a=np.linspace(-pi,pi,21)
        s=np.sin(a)
        c=np.cos(a)
        uv=[]
        tones=[]
        for h,w,d,depth,v,drop,val in [
            (-.65,.17,.129,-.215,.003,0,.36),(-.39,.18,.154,-.15,.074,0,.46),
            (-.292,.21,.138,-.085,.223,0,.58),(-.194,.197,.134,-.039,.375,0,.58),
            (-.156,.20,.133,-.022,.452,0,.70),(-.089,.205,.148,-.013,.59,0,.94),
            (-.036,.219,.15,-.012,.705,0,1.0),(.009,.222,.135,-.003,.811,0,1.08),
            (.046,.20,.102,0,.924,.012,1.08),(.076,.125,.092,.018,.998,.024,.96),
            (.081,.078,.079,.039,.998,.041,.87),(.08,.006,.006,.044,.998,.039,.65)]:
            x=w*np.sign(s)*abs(s)**.86
            y=h-drop*np.maximum(0,c)**1.3+.004*np.sin(4*a+h*17)+.003*np.cos(5*a-18*h)
            z=depth+d*np.sign(c)*abs(c)**.77+.006*np.cos(7*a+18*h)
            chest.append(np.stack([x,y,z],1))
            uv.append(np.stack([.5+.493*np.sin(np.clip(a*1.27,-pi/2,pi/2)),1.-(1.-v)*1.38+0*a],1))
            tones.append(val*(1-.22*s*s-.19*gauss((h-.068)/.049)*gauss(a/.58)))
        surface(m,chest,np.clip(uv,.014,.993),A(tones).reshape(-1,1)*[1.12,1.18,1.22],"shell",2,.26)
        # Raised navy ribbed neck above the corduroy lapels.
        with m.at([.005,.027,.05],rz(2)):
            m.lathe(O,[(-.012,.073,.082),(.01,.087,.096),(.034,.082,.086),(.054,.081,.082,0,.008),(.061,.076,.077,0,.008),(.054,.045,.044,0,.008)],col("302b36")*A([.84,.77,.97,1.12,1.15,.57])[:,None],"rib",13,.35,4,tile=(3,.66))

    for s in [-1,1]:
        sh=S+R@[.186*s,-.022,-.01]
        if s<0:
            e=A([-.245,.063,.055])
            w=A([.069,.056,.056])
        else:
            e=A([.195,.054,.044])
            w=A([-.05-.007*turn,.171+.005*gauss((t-2.38)/.28),.098])
        sleeve(m,s,sh,e,w)
        if s==1:
            drape(m,w,t)
        else:
            m.tube([w,w+[.036,.003,-.01],w+[.076,.008,-.03],w+[.093,.035,-.067]],[.032,.039,.032,.009],"82452b","flesh",9,.39,5)

def sleeve(m,s,sh,e,w):
    upper=norm(e-sh)
    lower=norm(w-e)
    n=10
    a=np.arange(n)*2*pi/n
    cloth=[]
    tones=[]
    vs=[]
    def section(p,dir,r,depth,v,val):
        x=norm(np.cross(dir,Z))
        z=np.cross(x,dir)
        f=1+.044*np.sin(5*a+14*v)+.026*np.cos(3*a-22*v)
        ring=p+np.outer(r*np.sin(a)*f,x)+np.outer(depth*np.cos(a)*f,z)+np.outer(.006*np.sin(a*2+v*10),dir)
        ring[:,1]=np.maximum(.001,ring[:,1])
        cloth.append(ring)
        tones.append(val*(1+.043*np.sin(a*4-v*13)-.098*(1-np.cos(a))-.31*ease((.046-ring[:,1])/.045)))
        vs.append(v)
    for u,r,d,val in [(-.244,.017,.029,.96),(-.157,.052,.054,.97),(.032,.078,.077,1.),(.326,.078,.079,1.01),(.596,.073,.074,.96),(.79,.073,.078,.87)]:
        section(mix(sh,e,u),upper,r,d,.907-.436*u,val)
    section(mix(sh,e,.96),norm(.84*upper+.45*lower),.079,.073,.503,.88)
    section(mix(e,w,.045),norm(.43*upper+.85*lower),.079,.074,.463,.9)
    for u,r,d,val in [(.174,.078,.073,.97),(.407,.073,.068,1.02),(.70,.062,.061,.99),(.804,.063,.055,.97),(.832,.054,.055,.78),(.851,.058,.053,.93),(.993,.051,.047,.88),(1.,.033,.033,.58)]:
        section(mix(e,w,u),lower,r,d,.464-u*.456,val)
    # Put the UV seam on the inside.
    cloth=np.roll(A(cloth),n//2,axis=1)
    cc=np.roll(A(tones),n//2,axis=1).reshape(-1,1)*[1.02,1.09,1.13]
    m.rings(cloth,cc,"sleeve",.38,2,v=A(vs))

def drape(m,w,t):
    # Roll the palm over the edge of the opposite sleeve. The finger bases
    # share the last cross section of the palm.
    spread=norm(A([-.749,.56,-.36]))
    back=norm(A([-.13,.577,.81]))
    K=w+[-.067,-.03,.031]
    a=np.arange(12)*pi/6
    rings=[]
    tones=[]
    for u,r,d,h,val in [(-.2,.027,.019,0,.53),(.04,.033,.023,0,.76),(.4,.042,.026,.003,1),(.85,.044,.021,.002,.98),(1,.042,.017,0,1),(1.12,.036,.008,-.003,.89)]:
        side=norm(mix([.09,.68,-.74],spread,ease(u)))
        rings.append(mix(w,K,u)+np.outer(r*np.sin(a),side)+np.outer(d*np.cos(a)+h,back))
        tones.append(val*(.855+.145*np.cos(a)))
    flesh=col("ba7547")
    m.rings(A(rings),A(tones).reshape(-1,1)*flesh,"flesh",.72,5,tile=(.8,.42))
    for i in range(4):
        p=K+spread*(i-1.5)*.020
        length=[.052,.065,.070,.062][i]
        flex=.008*gauss((t-2.44-i*.105)/.28)+.002*sin(t*3+i*.8)+.012*(i/3)**4*gauss((t-4.08)/.15)
        delta=.008*i
        pts=[p+[.014,.008,-.004],p,p+[-.014,-.24*length,.008+.55*delta],p+[-.024-.002*i,-.59*length,.009+delta+flex],p+[-.026-.003*i,-.84*length,.003+delta+flex],p+[-.025-.004*i,-.94*length,-.002+delta+flex],p+[-.024-.004*i,-.98*length,-.007+delta+flex]]
        with m.at(mix(pts[3],pts[4],.74)+[0,-.003,.0081],rz(-11)@rx(22)):
            m.ball(O,[.0057,.0064,.0016],flesh*[1.048,1.097,1.19],"flesh",7,.8,5)
        r=A([.011,.0121,.011,.0106,.0092,.0072,.0032])*(.84 if i==0 else 1.)
        shades=A([.98,1,.936,.99,.94,.8,.67])[:,None]*flesh*(.903+.037*i)
        m.tube(pts,r,shades,"flesh",7,.61,5,tile=(.4,.44),ref=Z)
        if i==1:
            m.tube([mix(p,pts[2],.56),mix(p,pts[2],.97)],.0126,"d5ac65","metal",9,.21,5,tile=(.16,.08))

    m.tube([w+[-.017,.007,-.012],w+[-.034,.008,-.019],w+[-.06,.009,-.027],w+[-.088,.004,-.023],w+[-.099,-.002,-.019]],[.018,.018,.015,.012,.006],flesh*.91,"flesh",8,.55,5,tile=(.33,.33))


