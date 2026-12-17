from company import *
import stage
brass=[.91,.565,.214];plum=[.246,.039,.101];ox=[.507,.056,.099];ivory=[.985,.891,.735]
cherry=[.757,.018,.067];bulb=[1,.787,.411];pink=[1,.22,.45];dark=[.071,.041,.074]
def instance(b,model,P,R=np.eye(3)):
    for key,(vs,fs,n) in model.parts.items():
        dest=b.parts.setdefault(key,[[],[],0])
        v=np.concatenate(vs).copy()
        v[:,:3]=v[:,:3]@R.T+P
        v[:,3:6]=v[:,3:6]@R.T
        dest[0].append(v);dest[1].append(np.concatenate(fs)+dest[2]);dest[2]+=n
def disk(b,P,r,d,c,m=0):
    tube(b,[P-[0,d,0],P+[0,d,0],P+[0,d+.001,0]],[r,r,.0001],c,m=m,res=28,axis=[1,0,0])
def printstock(k,c,ink,lines,size=(640,384)):
    im=Image.new('RGB',size,c);d=ImageDraw.Draw(im)
    for y,word,n in lines:
        font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf',n)
        d.text((size[0]/2,y),word,ink,font=font,anchor='mm')
    d.rounded_rectangle((9,9,size[0]-10,size[1]-10),16,outline=ink,width=6)
    d.rounded_rectangle((20,20,size[0]-21,size[1]-21),14,outline=ink,width=2)
    register(k,im)
def panel(b,P,w,h,R,t):
    q=A([[[-w,h,0],[w,h,0]],[[-w,-h,0],[w,-h,0]]])@R.T+P
    b.grid(q,[1]*3,t,6,flip=True)
jade=[.045,.332,.276];wood=[.49,.202,.105];teal=[.047,.22,.216];cream=[1,.842,.577]
soy=[.356,.09,.031];skinny=[.88,.326,.059];goldpaper=[1.21,.705,.068];iron=[.713,.762,.775]
def lights():
    shader=stage.fs.replace('vec3 col=base','''if(mode!=6 && mode!=10 && mode!=2){
        float sash=P.y+.51*P.x-.34*P.z;
        float pool=smoothstep(.033,.115,abs(fract(sash*.94)-.5));
        float rim=pow(1.-abs(dot(norm,V)),2.);
        float window=1.-smoothstep(-.6,1.67,P.x);
        lit*=vec3(.915,.933,.989);
        lit+=pool*window*vec3(.24,.185,.076)*(.65+sun);
        if(mode==1)lit+=vec3(.084,.095,.113)*max(0.,norm.z);
        if(mode==3)lit+=.15*sky*vec3(1.,.8,.57);
        if(mode==7)lit+=vec3(.355,.291,.171)*pow(max(0.,dot(norm,normalize(V+vec3(.3,.8,.2)))),17.);
        lit+=vec3(.13,.225,.228)*rim*smoothstep(.0,.71,norm.x);
        if(mode==7)lit+=vec3(1.,.97,.77)*pow(max(0.,dot(norm,normalize(V+L))),39.);
        if(interior==4)lit+=smoothstep(.04,.36,P.z)*vec3(.26,.21,.145);
    }
    vec3 col=base''').replace('color=vec4(col,1);','''col+=phase*vec3(.24,.26,.285)*(1.-col*.56);
    color=vec4(col,1);''').replace('vec3(.956,.824,.681)','vec3(.78,.587,.4)')
    stage.pr=stage.ctx.program(vertex_shader=stage.vs,fragment_shader=shader)
    stage.pr['shadowmap'].value=1;stage.pr['gardenMap'].value=2
    stage.pr['gardenVP'].write(mat([4.,0,0],np.zeros((3,3))).astype('f').tobytes())
    stage.terrace.depth.use(2)
    stage.direction=(-.83,.72,.47);stage.ambient=(.437,.442,.446);stage.keycolor=(.49,.412,.306);stage.warmth=.41
def porcelain(b,P,r):
    a=np.linspace(0,pi*2,29)
    q=np.stack([P+np.stack((np.sin(a)*r*x,a*0+h,np.cos(a)*r*x),1) for h,x in [(0,.5),(.021,1),(.026,.994),(.027,.94),(.024,.91),(.01,.77),(.01,.001)]])
    b.grid(q[:3],ivory,m=3);b.grid(q[2:4],jade);b.grid(q[3:],ivory,m=3)
def noodles(b,P,r,seed):
    rng=np.random.default_rng(seed)
    ball(b,P+[0,.02,0],[r,.035,r],[.762,.42,.119],res=14)
    for i in range(51):
        a=np.linspace(0,pi*1.5,16)+i
        k=.14+.86*rng.random()
        dx,dz=rng.uniform(-.35,.35,2)*(1-k)
        y=.029+.032*(1-k*k)+.012*rng.random()
        q=P+np.stack([r*(dx+(k+.085*np.sin(3*a+i))*np.sin(a)),y+.005*np.sin(a*4+i),r*(dz+(k+.079*np.cos(4*a+i))*np.cos(a))],1)
        tube(b,q,.004,[.96,.63+.12*rng.random(),.251],m=3,res=4)
        if i%2==0:tube(b,[q[1]+[0,.008,0],q[1]+[.015,.013,.013]],.004,[.251,.73,.146] if i%3 else [1,.32,.035],res=5)
def leg(b,P,R=np.eye(3),k=1):
    tr=lambda x:P+R@(A(x)*k)
    ball(b,tr([.01,0,0]),A([.069,.042,.047])*k,[.775,.225,.049],"lacquer",7,12,R)
    tube(b,[tr(x) for x in [[-.016,0,0],[-.073,.011,0],[-.105,.026,0]]],A([.037,.018,.009])*k,soy,m=7)
    ball(b,tr([-.107,.026,0]),.014*k,ivory,res=6)
    for j in range(4):
        p=tr([-.019+.017*j,.029,.026])
        tube(b,[p,p+R@[.009*k,.013*k,-.031*k]],.0018*k,soy,res=4)
def bird(b,P):
    tube(b,[P+[0,.152,0],P+[0,.61,0]],.007,iron,m=7)
    ball(b,P,[.161,.251,.133],[.803,.227,.041],"lacquer",7,18)
    for j in range(7):
        y=(j-3)*.036
        x=np.linspace(-.067,.064,7)
        z=.134*np.sqrt(1-(x/.161)**2-(y/.251)**2)
        tube(b,P+np.stack((x,y+.26*x,z),1),.0019,soy,res=3)
    for s in (-1,1):
        leg(b,P+[s*.102,-.177,0],rot(0,0,90+21*s),1.34)
        tube(b,P+A([[s*.129,.133,0],[s*.198,.061,.028],[s*.147,-.058,.074],[s*.102,-.017,.116]]),[.051,.046,.037,.011],[.633,.139,.028],m=7,res=8)
    tube(b,P+A([[0,.162,0],[0,.267,.018],[.051,.321,.02],[.1,.314,.04]]),[.078,.045,.042,.029],soy,m=7)
    ball(b,P+[.095,.32,.04],[.069,.049,.044],[.725,.171,.038],m=7)
    ball(b,P+[.115,.336,.08],.008,dark)
    ball(b,P+[.176,.298,.04],[.058,.017,.027],skinny)
def lantern(b,P,r=.187):
    tube(b,[P,P+[0,1.8,0]],.006,dark)
    ball(b,P,[r,r*1.19,r],[1.19,.152,.045],'silk',3,14)
    for s in [-1,1]:disk(b,P+[0,s*r*1.12,0],r*.41,.021,brass,7)
    for i in range(-2,3):disk(b,P+[0,i*r*.389,0],r*(1.01-(i*.337)**2)**.5,.004,brass)
    tube(b,[P-[0,r*1.23,0],P-[0,r*1.94,0]],[.019,.031],cherry)
def outside():
    b=Batch()
    y,x=np.mgrid[:384,:384];r=np.random.default_rng(8)
    texture=.942+.054*np.cos(.146*x+2*np.sin(.127*y))+.066*r.normal(size=x.shape)
    register('lacquer',Image.fromarray(np.uint8(255*np.clip(texture,0,1))))
    printstock('club','#650e27','#ffd592',[(111,'THE ROOSTER',75)],(755,213))
    printstock('bay','#05564e','#fff0b9',[(88,'GOLDEN BAY',144),(219,'ASIAN BUFFET • SUNDAY BRUNCH',57)],(1190,300))
    for x,w,t in [(0,.744,'club'),(1.926,1.161,'bay')]:
        box(b,[x,2.296,0],[w,.212,.059],brass,m=7)
        panel(b,[x,2.296,.063],w-.014,.207,np.eye(3),t)
        box(b,[x,2.86,0],[w,.34,.2],teal if x else ox)
        for j in range(-10,11):ball(b,[x+j*w*.094,2.544,.22],.021,bulb,m=6,res=5)
    box(b,[0,1.18,-1.04],[1.7,1.65,.071],ox,'silk')
    for x in np.arange(-1.52,1.54,.153):tube(b,[[x,0,-.92],[x,2.52,-.92]],.079,plum,'silk')
    for x in [-.725,.727,1.8,3.21]:
        box(b,[x,1.066,0],[.049,1.066,.052],brass,m=7)
    box(b,[-1.21,1.066,0],[.44,1.066,.058],ox)
    box(b,[1.268,1.27,-.43],[.544,1.27,.051],[.218,.086,.035])
    box(b,[1.268,.427,0],[.515,.427,.067],jade,'silk')
    box(b,[1.268,.866,.017],[.53,.016,.147],brass,m=7)
    for x in [.838,1.265,1.695]:bird(b,A([x,1.424 if x==1.265 else 1.562,-.054]))
    for j in range(15):
        P=A([.81+.066*j,.908,.051])
        ball(b,P,[.066,.04,.081],[.439,.676,.147] if j%3 else skinny,res=7)
    for y in [.08,.773,2.056]:box(b,[1.245,y,.12],[.501,.017,.017],brass,m=7)
    for x in [1.919,3.135]:
        box(b,[x,1,0],[.038,1,.038],teal)
        box(b,[x,1,.32],[.026,1,.344],brass,m=7)
    box(b,[2.55,1.147,-5.14],[.88,1.4,.34],jade)
    panel(b,[2.55,1.714,-4.795],.762,.198,np.eye(3),'bay')
    for y in [.253,.761,1.25]:box(b,[2.55,y,-4.788],[.88,.019,.021],brass,m=7)
    for x in [-2.35,4.27]:
        box(b,[x,1.71,-.165],[1.124,1.76,.148],wood)
        for y in [.41,2.057,2.588,3.43]:box(b,[x,y,.027],[1.147,.051,.092],brass)
        for dx in [-.69,0,.69]:
            box(b,[x+dx,1.223,0],[.306,.731,.023],teal)
            for j in range(9):box(b,[x+dx,.619+j*.162,.052],[.312,.012,.038],brass)
    for z in [-1.33,-3.57]:
        for x in [1.784,3.331]:
            box(b,[x,1.35,z],[.055,1.36,1.33],teal)
            for y in [.6,1.3,2.03]:box(b,[x, y,z],[.071,.012,1.327],brass)
        box(b,[2.55,2.539,z],[.817,.08,1.28],wood)
        lantern(b,A([2.55,2.25,z]),.161)
    for x in [.911,1.592]:
        tube(b,[[x,.864,.015],[x,2.082,.015]],.012,brass,m=7)
    for i in range(19):
        x=i*.559-4.1
        box(b,[x,3.66,-.11],[.28,.55,.162],ivory if i%3 else jade)
        box(b,[x,3.62,.08],[.196,.363,.04],teal)
        box(b,[x,3.67,.136],[.211,.024,.03],brass)
    box(b,[.523,3.133,.207],[5.411,.071,.214],brass,m=7)
    for s in [-1,1]:
        lantern(b,A([1.264+s*.46,2.76,.181]),.132)
    for j in range(6):
        x=j*1.71-2.12
        box(b,[x,3.381,7.38],[.858,1.331+.15*(j%3),.38],wood if j%2 else jade)
        for k in range(3):box(b,[x+(k-1)*.53,3.52,6.956],[.19,.44,.044],iron,m=7)
    for x in [1.984,3.074]:
        box(b,[x,1.189,-.137],[.037,1.204,.031],brass,m=7)
    for i in range(11):ball(b,[2.546+.083*(i-5),2.219,-.096],.022,bulb,m=6,res=6)
    box(b,[1,-.046,0],[12,.046,8],[.81,.713,.579],m=26)
    for i in range(-8,10):
        box(b,[i*.61,.001,2],[.003,.001,2],dark)
        box(b,[i*2,1.16,7],[.99,1.2,.4],ivory if i%3 else jade)
        ball(b,[i*2.1,1.87,5.9],[.841,.932,.75],[.24,.472,.17],res=7)
    return b
def booth(b,x,z):
    box(b,[x,.23,z],[.795,.217,.224],wood)
    box(b,[x,.41,z],[.795,.034,.237],ox,'silk',3)
    box(b,[x,.651,z-.276],[.819,.421,.057],wood)
    for i in range(-6,7):
        tube(b,[[x+.121*i,.425,z-.196],[x+.121*i,.965,z-.196],[x+.121*i,1.054,z-.23]],.067,ox,'silk',3,8)
    box(b,[x,1.071,z-.226],[.815,.014,.063],brass,m=7)
    box(b,[x,.723,z+.571],[.774,.026,.331],wood,'grain',21)
    box(b,[x,.72,z+.571],[.778,.006,.334],brass,m=7)
    box(b,[x,.34,z+.761],[.24,.343,.081],dark)
def dining():
    b=Batch()
    r=np.random.default_rng(19)
    y,x=np.mgrid[:512,:512]
    t=.922+.046*np.sin(y*.29+2*np.sin(.021*x))+.032*r.normal(size=x.shape)
    register('grain',Image.fromarray(np.uint8(255*np.clip(t,0,1))))
    printstock('tent','#851b24','#ffedb5',[(77,'BIRTHDAYS',77),(140,'•',46),(211,'FREE FAMILY',72),(301,'PHOTO',94)],(658,385))
    printstock('mural','#144f49','#ebbd61',[(97,'GOLDEN BAY',98),(190,'A S I A N   B U F F E T',44)],(902,262))
    box(b,[0,-.067,0],[9,.067,12],[.828,.695,.539],m=26)
    box(b,[0,3.41,0],[8,.124,10],cream)
    for i in range(-8,9):
        box(b,[i*.65,.001,0],[.004,.001,9],wood)
        box(b,[0,.001,i*.65],[7,.001,.004],wood)
        box(b,[0,3.2,i*1.37],[6,.104,.056],wood)
    for s in [-1,1]:
        box(b,[0,1.55,s*8.33],[6,1.88,.07],teal)
        panel(b,[0,1.919,s*8.22],1.59,.466,rot(0,180 if s==1 else 0),'mural')
        box(b,[3.46*s,.5,0],[.078,.51,9],jade)
        for i in range(-5,6):
            z=i*1.61
            box(b,[s*3.465,1.66,z],[.06,1.7,.054],wood)
            box(b,[s*3.61,1.976,z],[.054,1.122,.82],[.97,1,1.17],m=6)
            for j in range(5):box(b,[s*3.33,2.37+j*.118,z],[.123,.024,.84],brass)
            box(b,[s*3.33,1.77,z],[.06,.029,.84],jade)
            for j in range(6):
                ball(b,[s*3.398,1.18+.18*sin(j*i),z-.75+j*.25],[.074,.24,.292],[.318,.624,.156],res=6)
        for i in range(-5,5):
            lantern(b,A([s*1.19,2.372,i*1.637]),.203)
        for i in range(4):
            z=-6.86+i*1.44+.23*(s>0)
            x=s*1.24
            box(b,[x,.215,z-.052],[.26,.21,.243],ox)
            box(b,[x,.623,z-.32],[.277,.397,.082],jade)
            box(b,[x,.72,z+.512],[.495,.029,.306],wood,'grain')
            box(b,[x,.35,z+.579],[.07,.35,.083],teal)
            porcelain(b,A([x,.75,z+.54]),.122)
            for j in range(2):
                disk(b,A([x+.261*(-1)**j,.815,z+.52]),.043,.065,ivory)
        for i in range(-3,4):booth(b,2.57*s,i*2.28)
    return b
def table():
    b=Batch();booth(b,0,0)
    for s in [-1,1]:
        P=A([s*.299,.75,.456])
        porcelain(b,P,.159)
        noodles(b,P,.112,11+s)
        leg(b,P+[s*.019,.069,-.034],rot(0,35*s))
        q=P+[s*.264,0,.138]
        disk(b,q+[0,.079,0],.048,.079,ivory)
        disk(b,q+[0,.161,0],.046,.003,soy)
        ball(b,q+[s*.049,.086,0],[.027,.038,.011],ivory,res=7)
    for i in range(3):
        P=A([-.44+.093*i,.75,.788]);disk(b,P+[0,.075,0],.037,.074,[cherry,soy,ivory][i]);disk(b,P+[0,.161,0],.026,.024,brass,7)
    return b
def buffet():
    b=Batch()
    box(b,[0,.496,.751],[2.3,.492,.379],jade,'grain')
    box(b,[0,.989,.751],[2.37,.029,.398],iron,m=22)
    for i in range(-4,5):
        P=A([.562*i,1.021,.596])
        box(b,P,[.195,.014,.212],iron,m=7)
        box(b,P+[0,.017,0],[.181,.006,.202],dark)
        if i%3==0:
            for k in range(13):
                ball(b,P+[.133*sin(k*1.8),.046,.149*cos(k*1.8)],[.041,.013,.04],[.16,.586,.059] if k%3 else cherry,res=6)
            for j in range(3):leg(b,P+[-.082+.075*j,.062,.073+.033*(j%2)],rot(0,-34))
        elif i%3==2:noodles(b,P,.18,i+20)
        else:
            for j in range(4):
                for l in range(4):
                    disk(b,P+[0,.056+j*.093+l*.015,0],.165,.001,wood)
                disk(b,P+[0,.08+j*.093,0],.164,.042,brass)
                disk(b,P+[0,.118+j*.093,0],.167,.008,wood)
            for k in range(6):ball(b,P+[.116*sin(k),.423,.116*cos(k)],.047,ivory)
    for i in range(-3,4):
        P=A([i*.52,1.032,.979]);porcelain(b,P,.133)
        for j in range(3):ball(b,P+[.065*(j-1),.058,0],.049,ivory)
    return b
def build():
    return outside(),dining(),buffet(),table()
