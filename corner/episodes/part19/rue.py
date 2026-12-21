"""Rue des Orfèvres. Modular masonry and shop fittings in street coordinates."""
from functools import lru_cache
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
from model import A,Mesh,ry,rz,rx,col,mix,norm
from motion import ease
from blocking import road
NAMES=['MARCHÉ AUX FLEURS','LA PRESSE','CAFÉ LUCIE','PÂTISSERIE','MERCERIE','VIN & CIE','HÔTEL','LE FOUR','OPTICIEN']
paint=['743532','244039','163e54','924928','414a3b','643142','203749','71342d','326658']
walls=['d99867','ebca91','dfb3a0','bb7051','d6c298','db9867','e3d1ae','c58766','dfa674']
def textures(scope):
    rng=np.random.default_rng(316)
    for i,title in enumerate(NAMES):
        im=Image.new('RGB',(384,56),'#'+paint[i])
        d=ImageDraw.Draw(im)
        d.rectangle((2,2,381,53),outline='#dec089',width=2)
        d.text((192,25),title,font=ImageFont.load_default(size=31),fill='#ffe6af',anchor='mm')
        scope.map('shop'+str(i),np.asarray(im)/255)
    im=Image.new('RGB',(512,512),'#584843')
    d=ImageDraw.Draw(im)
    for j in range(24):
        for i in range(-1,16):
            x=i*32+16*(j%2);y=j*512//24
            c=np.clip(A([151,129,111])+rng.normal(0,12),0,254).astype(int)
            d.rounded_rectangle((x,y,x+31,y+20),4,tuple(c),outline=tuple(c-32))
            d.line([x+3,y+1,x+28,y+1],tuple(c+16))
    v=np.asarray(im)/255
    scope.map('setts',v*rng.normal(1,.083,(512,512,1)))
    for j,s in enumerate(['244841','773b29','263b43','425367']):
        im=Image.new('RGB',(64,192),'#'+s)
        d=ImageDraw.Draw(im); c=(col(s)*255).astype(int)
        d.rectangle((4,5,59,186),outline=tuple(c+18),width=3)
        for i in range(10,184,7):
            d.rectangle((8,i,55,i+2),fill=tuple(c-18))
            d.line([8,i+3,55,i+3],fill=tuple(c+16))
        scope.map('slats'+str(j),np.asarray(im)/255)
    # Glass, mullions, drawn blinds and the reflection of sunlit cornices.
    for i in range(4):
        im=Image.new('RGB',(128,208),'#354149');d=ImageDraw.Draw(im)
        d.polygon([(0,20),(95,59),(96,71),(128,80),(128,169),(0,134)],'#625951')
        for j in [8,44,80,116]:
            d.rectangle((j,83+j//3,j+19,123+j//3),fill='#403a39')
        if i%2:d.rectangle((0,0,127,i*30),fill='#cfaa71')
        for j in [-7,59,120]:d.rectangle((j,0,j+10,207),fill='#261e1b',outline='#a8815a')
        for j in [1,47,144,206]:d.rectangle((0,j,127,j+5),fill='#392b24',outline='#b2956f')
        scope.map('window'+str(i),np.asarray(im)/255)

def wall(m,x,y,z,w,h,c,tex='grain',tag=-11,tile=(1,1)):
    m.quad([[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],c,tex,tile=tile,spec=tag)
def box(m,x,y,z,w,h,d,c,tex='plaster',n=-11):
    m.box([x,y,z],[w,h,d],c,tex,1.18,n)
def building(m,i,rng,far=False):
    w=8.02
    h=rng.integers(3,6)*2.98+3.2
    shade=paint[i];stone='ddbd95'
    box(m,0,h*.5,-1.51,w,h,3,walls[i])
    for y in (.36,3.17,h-.4,h):
        box(m,0,y,.02,w,.21,.34,stone)
    box(m,0,h+.505,-1.2,w+.1,.24,3.25,'994329','rib')
    box(m,2.3,h+.63,-1.15,.62,1.77,.66,'9c6343')
    box(m,2.3,h+1.51,-1.15,.76,.19,.81,'e8b389')
    for x in [-3.79,3.79]:
        box(m,x,h/2,.034,.39,h,.15,stone)
    for row in range(round((h-3.2)/2.98)):
        y=4.72+2.98*row
        for j,x in enumerate([-2.53,0,2.53]):
            box(m,x,y,.048,1.39,2.24,.11,stone)
            wall(m,x,y,.114,1.12,2,'ffffff','window'+str((j+i+row)%4))
            box(m,x,y-1.11,.12,1.6,.115,.32,'b49676')
            sh='slats'+str(i%4)
            for sign in [-1,1]:
                with m.at([x+.57*sign,y,.15],ry(-sign*rng.choice([4,8,14,27,115]))):
                    wall(m,sign*.265,0,0,.524,2,'ffffff',sh)
            if (row==0 or (i+row+j)%3==1) and not far:
                box(m,x,y-1.125,.29,1.84,.13,.83,'ae835c')
                box(m,x,y-.342,.682,1.81,.065,.067,'3a2a24','metal')
                box(m,x,y-.879,.682,1.78,.034,.052,'3c2c26','metal')
                for a in range(-5,6):
                    box(m,x+a*.17,y-.72,.68,.032,.72,.034,'342825','metal')
                if (j+row+i)%2:
                    box(m,x,y-.53,.726,.72,.196,.29,'883627')
                    for a in [-.24,0,.22]:
                        m.ball([x+a,y-.355,.72],[.26,.21,.216],'49562a','grain',5,.34,-11)
                        m.ball([x+a,y-.27,.837],[.138,.125,.109],'ce3b31','grain',5,.34,-11)
    # long verandas with differently lit bays
    for j,x in enumerate([-2.56,-1.28,0,1.28,2.56]):
        wall(m,x,1.45,.041,1.26,2.37,'ebe9ee','window'+str(j%4))
        box(m,x-.625,1.4,.089,.115,2.64,.14,shade)
        if j!=2:box(m,x,.316,.091,1.23,.62,.157,shade)
    box(m,0,2.881,.141,7.5,.69,.273,shade)
    wall(m,0,2.87,.288,4.71,.665,'ffffff','shop'+str(i))
    if i%2==0:
        for j in range(22):
            x=(j-10.5)*.33;c=shade if j%2==0 else 'ffda95'
            with m.at([x,2.432,.817],rx(13)):
                box(m,0,0,0,.331,.038,1.52,c,'cloth')
            box(m,x,2.189,1.55,.331,.217,.041,c,'cloth')
    if not far:
        for x in (-3.36,3.36):
            box(m,x,1.8,.43,.06,.08,.71,'362421')
            box(m,x,2.08,.7,.265,.46,.257,'fbd083')
            for y in [1.86,2.33]:box(m,x,y,.7,.34,.096,.318,'302529')
            for s in [-1,1]:box(m,x+.12*s,2.08,.83,.034,.43,.04,'42291d')

def bouquet(m,pos,rng,hue='e32a36',size=.38,detail=8):
    with m.at(pos,np.eye(3)*size):
        m.tube([[0,0,0],[0,.81,0],[0,.9,0]],[.29,.4,.416],'985237','plaster',8,.34,-11)
        m.tube([[0,.77,0],[0,.9,0]],.435,'dc7751','plaster',8,.37,-11)
        for j in range(detail):
            a=2.4*j; h=rng.uniform(1.08,1.78);d=.31+.28*cos(1.3*j)
            top=A([d*sin(a),h,d*cos(a)])
            m.tube([[0,.75,0],top*.85,top],[.065,.095,.038],'567133','grain',4,.15,-11,cap=False)
            m.ball(top*.83,[.244,.21,.214],['294c27','648536','496129'][j%3],'grain',5,.37,-11)
            m.ball(top,[.185,.173,.18],col(hue)*rng.uniform(.78,1.31),'cloth',6,.4,-11)
            m.ball(top+[0,.105,-.091],.078,'ffb735','grain',5,.4,-11)
def car(m,pos,paint,van=False):
    with m.at(pos):
        l=4.54 if van else 3.52
        box(m,0,.613,0,1.72,.67,l,paint,'metal')
        box(m,0,.422,l*.5,1.75,.16,.162,'363539','metal')
        box(m,0,.709,l*.5,.77,.191,.042,'2d2829')
        for s in [-1,1]:
            box(m,s*.638,.741,l*.5,.351,.179,.041,'ffe3b1')
            for a in [-1,1]:
                m.tube([[s*.68,.323,a*l*.308],[s*.892,.323,a*l*.308]],.317,'231f21','rib',10,.32,-11)
                m.tube([[s*.891,.323,a*l*.308],[s*.912,.323,a*l*.308]],.174,'aaa6a1','metal',8,.45,-11)
            box(m,s*.89,1.067,.843,.209,.17,.161,paint)
        if van:
            box(m,0,1.489,-.51,1.744,1.281,3.64,paint)
            box(m,0,1.361,1.354,1.607,.782,.82,'38424b','metal')
            box(m,0,1.842,1.19,1.685,.174,1.261,paint)
        else:
            box(m,0,1.153,-.23,1.52,.534,2.27,'3e464e','metal')
            box(m,0,1.431,-.23,1.53,.102,2.24,paint)
            for s in [-1,1]:
                for z in (-1.315,-.38,.856):box(m,s*.75,1.208,z,.095,.453,.09,paint)
        box(m,0,.021,0,1.84,.015,l,'443432')

def set_mesh():
    m=Mesh(); rng=np.random.default_rng(88)
    m.quad([[-19,0,-62],[9,0,-62],[9,0,52],[-19,0,52]],'ffffff','setts',(7,28.5),spec=-12)
    for side,x in [(-1,-9.5),(1,4.35)]:
        for i in range(-6,6):
            if i in (-3,3):continue
            z=i*8+1.5
            with m.at([x+side*rng.uniform(-.12,.23),0,z],ry(-90*side)):
                building(m,0 if i==0 and side==1 else 1+((i+side*2)%8),rng,abs(i)>3)
        curb=1.257 if side==1 else -6.51
        for z in range(-50,44):
            if z in range(-26,-19) or z in range(22,29):continue
            box(m,curb+side*1.823,-.084,z,3.66,.171,1.02,'bc9e83')
            box(m,curb+side*.073,.039,z,.148,.093,.984,'e3c6a5')
            if z%4==2 and z!=2:
                at=A([curb+side*.199,0,z])
                m.tube([at,at+[0,.584,0],at+[0,.62,0]],[.096,.069,.058],'36444b','metal',8,.4,-11)
                m.tube([at+[0,.414,0],at+[0,.517,0]],.075,'d2a766','metal',8,.3,-11)
            if z%12==6:
                with m.at([curb+side*.573,0,z]):
                    box(m,0,2,0,.089,4,.089,'2f3739')
                    box(m,-side*.33,3.97,0,.725,.09,.155,'372d26')
                    box(m,-side*.68,3.89,0,.302,.19,.473,'edcb99')
    for angle,z in [(10,-43),(170,38)]:
        for j in range(-2,3):
            with m.at([j*7.84-2,0,z+j*1.12],ry(angle)):
                building(m,(j+3)%8,rng,True)
    # Old clock tower with copper lantern at the bend
    with m.at([-2.96,0,-36.4]):
        box(m,0,10.2,0,4.32,20.4,4.24,'bf8a61')
        for y in (16.3,19.92,20.45,23.9):
            box(m,0,y,0,4.756,.38,4.82,'e6c28a')
        for x in (-1.8,0,1.8):
            for z in (-1.8,1.8):box(m,x,22,z,.59,3.91,.62,'d6a878')
        m.tube([[0,23.2,0],[0,21.41,0]], [.46,1.1],'675535','metal',9,.29,-11)
        m.tube([[0,24,0],[0,28.8,0]], [3.32,.075],'477066','metal',8,.19,-11)
        m.ball([0,28.72,0],.315,'f4b645','metal',8,.53,-11)
        m.tube([[0,18.26,2.13],[0,18.26,2.25]],1.338,'f5d79e','plaster',16,.3,-11)
        for ang in range(0,360,30):
            with m.at([0,18.26,2.28],rz(ang)):box(m,0,1.07,0,.075,.24,.06,'453a36')
        for ang in [76,-12]:
            with m.at([0,18.26,2.28],rz(ang)):box(m,0,.44,0,.108,.88,.05,'453a36')
    # Balcony ahead, tubs straddling the moving lens.
    box(m,3.07,1.834,15.62,2.67,.167,3.39,'d3ac82')
    box(m,3.13,2.786,14.12,2.76,.066,.077,'362a24')
    for x in np.arange(1.83,4.36,.163):box(m,x,2.32,14.12,.036,.94,.036,'322728')
    box(m,2.87,2.718,14.77,2.37,.135,.39,'4d3829')
    for x in [1.804,2.583,2.92,3.29,3.64]:
        bouquet(m,[x,2.785,14.84],rng,'d12235',.305,12)
    # Flowers hanging over the rail in front of the long barrel.
    for x,y,z in [(1.58,3.114,14.885),(1.637,3.068,14.971),(1.697,3.318,15.151),(1.793,3.377,15.121)]:
        m.tube([[x+.06,2.82,z],[x-.01,3.008,z-.022],[x,y,z]],.009,'33501b','grain',5,.42,-11)
        for j in range(5):
            a=1.257*j
            m.ball([x+.012*cos(a),y+.034*sin(a),z+.034*cos(a)],[.028,.035,.032],['d91638','f53345','bc1b26'][j%3],'grain',6,.38,-11)
        m.ball([x-.026,y,z],.014,'fdaa3a','grain',6,.33,-11)
        m.ball([x,y-.084,z+.05],[.034,.055,.067],'466923','grain',6,.35,-11)
    bouquet(m,[1.666,2.59,15.036],rng,'d72c37',.294,9)
    bouquet(m,[1.806,2.59,15.109],rng,'b82232',.267,11)
    bouquet(m,[2.455,2.63,15.349],rng,'de1d3c',.269,8)
    for i in range(14):
        x=2.32+.46*(i%3);z=(-1.66+i*.46)
        if -1<z<1.18:continue
        bouquet(m,[x,0,z],rng,['de3943','f8b636','fff1bb','af4682'][i%4],.34+.119*(i%3))
    for i in range(8):
        z=-1.25+i*.67
        box(m,3.87,.361,z,.699,.72,.704,'5a3524','elm')
        bouquet(m,[3.823,.72,z],rng,['f39d22','cf2a51','bc412e','f5deca'][i%4],.45,9)
    for i,z in enumerate([-35,-29,-17,-11,-4,2,8,13,19,32]):
        car(m,[-5.39,0,z],['668489','be6032','d4b876','9a4237','396155'][i%5],i==3)
    for i,z in enumerate([-36,-29,-16,31]):
        car(m,[.06,0,z],['698881','ecdcaf','465365'][i%3],i==1)
    return m.pack()

# Build articulated extras once, then move the sections in world space.
@lru_cache(None)
def section(i,part):
    m=Mesh();tone=['9f5d43','cc8864','8e5641','ce9873','a0735b'][i%5]
    coat=['9e4434','8d7a32','517b81','ded0a6','4e6545','473649','af705d','5f555d'][i%8]
    leg=['423943','a58962','36475a'][i%3]; hair=['382624','5c412f','241f27','ab7041'][i%4]
    if part=='body':
        m.tube([[0,-.08,0],[0,.28,0],[0,.438,0],[0,.523,0]],[.152,.163,.202,.082],coat,'cloth',7,.32,-11)
        m.tube([[0,.46,0],[0,.618,0]],.077,tone,'flesh',6,.62,-11)
        m.ball([0,.677,.021],[.104,.139,.119],tone,'flesh',8,.37,-11)
        m.ball([0,.748,-.006],[.115,.095,.135],hair,'grain',8,.43,-11)
        for j in [-1,1]:
            m.ball([.071*j,.726,.047],[.042,.064,.071],hair,'grain',5,.37,-11)
            m.ball([j*.038,.689,.125],[.025,.007,.008],'281912','grain',5,.36,-11)
        m.ball([0,.654,.13],[.019,.026,.022],tone,'grain',5,.46,-11)
        box(m,0,.612,.12,.055,.009,.017,'753c2a')
        if i%4==0:m.ball([0,.626,-.07],[.126,.159,.09],hair,'grain',7,.53,-11)
    if part=='arm':
        m.tube([[0,0,0],[0,-.245,-.03],[0,-.492,.044]],[.077,.062,.045],coat,'cloth',6,.43,-11)
        m.ball([0,-.525,.062],[.04,.083,.049],tone,'grain',5,.34,-11)
        if i%3!=1:
            box(m,0,-.73,.062,.136,.298,.286,['945331','997151','ca9544'][i%3],'cloth')
    if part=='leg':
        m.tube([[0,0,0],[0,-.394,.032],[0,-.829,0]],[.103,.077,.058],leg,'cloth',6,.4,-11)
        m.ball([0,-.851,.066],[.069,.054,.135],'312223','grain',6,.33,-11)
    if part=='car':car(m,[0,0,0],coat,i%5==1)
    if part=='vespa':
        for z in (-.505,.614):
            m.tube([[-.076,.254,z],[.076,.254,z]],.257,'211e24','grain',12,.42,-11)
            m.tube([[-.079,.254,z],[.079,.254,z]],.163,'c5a788','metal',10,.34,-11)
        m.ball([0,.483,-.299],[.316,.281,.55],'e6a329','metal',9,.49,-11)
        m.ball([0,.746,-.216],[.281,.116,.419],'453436','grain',9,.49,-11)
        m.tube([[0,.403,-.05],[0,.344,.41],[0,.947,.652],[0,1.045,.67]],[.172,.183,.214,.164],'db9727','metal',9,.54,-11)
        m.ball([0,1.503,.141],[.164,.102,.171],'263443','metal',10,.47,-11)
        m.tube([[-.125,1.527,.251],[.116,1.527,.251]],.009,'91aaa4','metal',6,.36,-11)
        m.ball([0,1.386,.084],[.129,.088,.124],'db9727','metal',9,.5,-11)
        m.ball([0,1.03,.797],.115,'fff9bf','metal',9,.54,-11)
        m.tube([[-.395,1,.611],[.395,1,.611]],.032,'2d2521','metal',7,.31,-11)
        m.ball([0,1.585,.076],[.171,.158,.184],'ffdb8b','metal',9,.34,-11)
        for s in [-1,1]:
            m.tube([[s*.11,.81,0],[s*.22,.72,.299],[s*.23,.447,.242]],[.117,.095,.06],'373849','cloth',7,.54,-11)
            m.tube([[s*.168,1.262,.058],[s*.295,1.055,.312],[s*.332,1.015,.62]],[.087,.069,.045],'d06731','cloth',7,.45,-11)
            m.ball([s*.332,1.015,.62],.059,'b87d52','grain',6,.3,-11)
    return m.pack()

def streetlife(m,f):
    def add(i,part,o,R):
        for k,v in section(i,part).items():
            q=v.copy();q[:,:3]=v[:,:3]@R.T+o;q[:,3:6]=v[:,3:6]@R.T
            m.batches[k].append(q)
    t=f/30;move=road(f)
    # No wraps. Each walk starts or ends beyond the view.
    for i in range(32):
        direction=(-1)**(i//2)
        z=(i//4)*10.6-39+direction*(.78+.074*(i%5))*t+2*sin(i*7)
        if z<-44 or z>37:continue
        x=(2.068+.73*(direction>0) if i%2 else -8.39+.77*(direction>0))+.147*sin(z*.54+i)
        if i%2:x-=.279*np.exp(-((z-2.6)/3)**2)
        R=ry(0 if direction>0 else 180)
        stride=.56;phase=z*direction/stride
        h=.92+.015*sin(phase*pi)**2
        pos=A([x,h,z-move])
        add(i%8,'body',pos,R@ry(7*sin(phase*pi)))
        for s in [-1,1]:
            u=(phase+int(s==1))%2
            swing=ease(u,1,2)
            front=(.5-u+swing*2)*stride
            a=rx(-np.rad2deg(np.arcsin(front/.849)))
            foot=pos+R@[s*.089,.905-h+.081*sin(pi*swing),front]
            add(i%8,'leg',foot+(R@a)[:,1]*.905,R@a)
            add((i%8),'arm',pos+R@[s*.196,.437,0],R@rx(36*front))
        m.ball(pos+[0,-h+.019,0],[.23,.008,.34],'665146','grain',6,.2,-11)
    for i in range(13):
        x=(-14+5.72*(t-4.79*i))*((-1)**i)
        if -13<x<9:add(i%7,'car',A([x,0,-22.5-i%2*2.6-move]),ry(90*(-1)**i))
    for i,start in enumerate([6.4,11.8,20.2,32.1,42.65,50.4,57]):
        z=(t-start)*(6+i*.47)
        if -38<z<31:add((i+2)%7,'car',[-2.31,0,z-move],ry(0))
    z=(t-2.58)*7.6-move
    if z<37:
        q=A([-1.916,0,z]); add(0,'vespa',q,ry(0));add(0,'body',q+[0,.814,-.09],rx(13))
