"""The Rooster. A scalloped brass rail, channel-tufted booths and a late Sunday sun."""
from company import *
import stage
brass=[.91,.565,.214];plum=[.246,.039,.101];ox=[.507,.056,.099];ivory=[.985,.891,.735]
cherry=[.757,.018,.067];bulb=[1,.787,.411];pink=[1,.22,.45];dark=[.071,.041,.074]
def lights():
    shader=stage.fs.replace('vec3 col=base', '''if(mode!=6 && mode!=10 && mode!=2){
      float zone=length(P.xz);
      float foot=1.-smoothstep(1.08,1.5,zone);
      float bar=P.z*.43+P.x*.75+P.y*.49;
      if (P.y>1.1 && zone<1.23 && phase>-.15) bar=.43*P.x+.36*P.z+.43;
      float sunband=1.-smoothstep(.047,.086,abs(fract((bar-phase)*.85)-.5));
      float rake=.15+.85*sunband;
      float follow=1.-smoothstep(.56,.873,length(P.xz+vec2(.30,.05)*P.y));
      float edge=pow(1.-abs(dot(norm,V)),2.);
      lit*=vec3(.854,.797,.917)+foot*.065;
      lit+=vec3(.413,.338,.196)*rake*(.56+sun)*(.5+.5*sky);
      lit+=vec3(.269,.198,.112)*follow+edge*vec3(.23,.018,.071)*max(0.,-norm.z);
      if(mode==1) lit+=vec3(.087,.066,.052)*max(0.,-norm.z);
      if(mode==7) lit+=vec3(.37,.32,.25)*pow(abs(dot(norm,V)),26.);
    }
    vec3 col=base''').replace('vec3(.956,.824,.681)','vec3(.38,.111,.22)')
    stage.pr=stage.ctx.program(vertex_shader=stage.vs,fragment_shader=shader)
    stage.pr['shadowmap'].value=1;stage.pr['gardenMap'].value=2
    stage.pr['gardenVP'].write(mat([4.,0,0],np.zeros((3,3))).astype('f').tobytes())
    stage.terrace.depth.use(2)
    stage.direction=(-.69,.859,.36)
    stage.ambient=(.51,.45,.55)
    stage.keycolor=(.515,.435,.329)
    stage.warmth=.49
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
def mimosa(b,P):
    disk(b,P,.042,.004,brass,7)
    tube(b,P+A([[0,0,0],[0,.103,0],[0,.136,0],[0,.249,0],[0,.25,0]]),[.005,.005,.034,.038,.0001],[1,.58,.071],m=7,res=14)
    ball(b,P+[.031,.246,.011],[.041,.043,.006],[1,.385,.028],m=6)
    ball(b,P+[.031,.246,.016],[.034,.035,.005],[1,.78,.156],m=6)
    for a in np.arange(0,pi*2,.785):
        tube(b,[P+[.031,.246,.021],P+[.031+.031*sin(a),.246+.031*cos(a),.021]],.0013,ivory,res=4)
def plate(b,P):
    disk(b,P,.149,.008,ivory);disk(b,P+[0,.008,0],.144,.002,brass)
    disk(b,P+[0,.011,0],.14,.002,ivory)
    for s in [-1,1]:
        x=P+[s*.054,.021,.014]
        ball(b,x,[.065,.011,.054],[1,.983,.87])
        ball(b,x+[0,.009,0],[.026,.015,.026],[1,.572,.027],m=3)
        tube(b,P+A([[-.088,.021,0],[-.04,.03,.007],[.02,.021,0],[.08,.024,.01]])+[0,0,-.067+s*.013],.012,[.606,.193,.099],res=5)
    x=P+[.181,0,.027]
    tube(b,[x,x+[0,.097,0],x+[0,.102,0]],[.039,.05,.048],ivory,res=11)
    disk(b,x+[0,.091,0],.047,.004,[.167,.065,.03])
    ball(b,x+[.05,.058,0],[.022,.03,.007],ivory,res=6)
def dining(b,P,yaw):
    R=rot(0,yaw)
    x=A(P)+R@[0,.748,.438]
    disk(b,x,.323,.023,[.09,.207,.209]);disk(b,x+[0,-.021,0],.327,.006,brass,7)
    tube(b,[x,x-[0,.72,0]],.042,brass,m=7)
    plate(b,x+[0,.027,0]);mimosa(b,x+R@[-.186,.028,.056])
    box(b,P+R@[0,.616,-.225],[.289,.35,.072],ox,'silk',23,R)
    box(b,P+R@[0,.454,-.038],[.292,.055,.244],plum,'silk',3,R)
seats={'Y':(-.579,2.49,169),'Q':(.019,2.483,186),
'I':(2.55,1.19,-114),'C':(2.784,.455,-99),'R':(2.764,-.3,-84),'F':(2.56,-1.05,-66),
'K':(-2.27,-1.748,42),'V':(-1.57,-2.42,33),'S':(-.848,-2.712,21)}
poles=[[-1.657,0,-1.12],[1.676,0,-1.159],[1.53,0,1.26],[-1.52,0,1.27],[-1.862,0,.626]]
def build():
    printstock('50','#d2dbb0','#134739',[(109,'FIFTY',72),(231,'$50',193)],(441,384))
    printstock('marquee','#440f2d','#ffba6c',[(78,'~   THE   ~',46),(176,'ROOSTER',99),(290,'Bottomless Brunch',53)])
    b=Batch()
    box(b,[0,-.04,0],[6,.04,6],[.134,.058,.072],'twill',0,scale=9)
    box(b,[0,4.18,0],[6,.04,6],dark)
    for j in range(12):
        R=rot(0,30*j);tr=lambda p:R@p
        box(b,tr([0,2,-4.46]),[1.22,2.2,.074],plum,'twill',0,R,4)
        for i in range(14):
            X=i*.17-1.105
            tube(b,tr([X,0,-4.39])+A([[0,.15,0],[0,1.266,0],[0,3.76,0]]),[.115,.086,.139],ox if j%3 else plum,'silk',23,7)
        for h in [.94,1.019,3.43,3.59]:
            box(b,tr([0,h,-4.239]),[1.16,.012,.023],brass,m=7,R=R)
        for i in range(9):
            ball(b,tr([(i-4)*.25,3.51,-4.19]),.034,bulb,m=6,res=6)
        if j in (0,3):
            panel(b,tr([0,2.416,-4.11]),1.073,.633,R,'marquee')
        elif j%3==1:
            box(b,tr([0,2.26,-4.11]),[.8,.974,.04],[1,.84,.567],m=10,R=R)
            for h in np.arange(1.32,3.21,.131):
                box(b,tr([0,h,-4.034]),[.82,.029,.054],brass,m=7,R=R)
        else:
            for r in [.56,.61]:
                tube(b,A([tr([r*cos(a),2.22+r*sin(a),-4.126])for a in np.linspace(0,2*pi,32)]),.018,pink,m=6,res=5)
    for x,y,z in poles:
        tube(b,[[x,.008,z],[x,4.154,z]],.032,brass,m=7,res=16)
        disk(b,A([x,.132,z]),.112,.128,brass,7)
    for k,(x,z,yaw) in seats.items():
        level=.364 if k in 'ICRF' else 0
        if level:box(b,[x,.159,z],[.61,.159,.384],ox,'silk')
        dining(b,A([x,level,z]),yaw)
    disk(b,A([0,.137,0]),1.917,.137,ox)
    disk(b,A([0,.277,0]),1.915,.01,brass,7)
    disk(b,A([0,.303,0]),1.894,.016,[.163,.049,.108],25)
    for a in np.arange(72)*pi/36:
        ball(b,[1.91*sin(a),.185,1.91*cos(a)],.042,bulb,m=6,res=7)
    tube(b,[[1.137,0,2.791],[1.137,.833,2.791]],.042,brass,m=7)
    disk(b,A([1.137,.833,2.791]),.315,.032,[.069,.218,.239])
    mimosa(b,A([1.192,.87,2.797]))
    plate(b,A([1.282,.873,2.936]))
    tube(b,[[-2.39,0,.317],[-2.39,1.031,.317]],.042,brass,m=7)
    disk(b,A([-2.39,1.031,.317]),.286,.029,[.09,.207,.209])
    mimosa(b,A([-2.357,1.068,.314]))
    plate(b,A([-2.451,1.068,.091]))
    return b
