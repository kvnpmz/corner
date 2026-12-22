"""The same bell tower from the market, service courts and orbital road."""
from math import pi,sin,cos
import numpy as np
from model import Mesh,rx,ry,rz,A
from motion import ease
import blocking as b
from life import place,box,pole,head,torso,walker,routes,vehicle,wheel,STONE,CREAM,IRON,cut

MAPS={'setts':'pavement','tarmac':'asphalt','wall':'stucco_warm','ribs':'corrugated','bricks':'brick','shop':'window_shop','boards':'door','gravel':'dirt','leaf':'shrub'}
def paint(scope):
    import art
    p=art.Painter(2044)
    for name,source in MAPS.items():
        data=art.read('library/tex/'+source+'.png')
        im=p.mineral(data,128,.125 if name not in ['wall','tarmac'] else .068)
        if name=='gravel':im*=p.wash(128,l=.18)
        scope.map(name,im)
    n=96;y,x=np.indices((n,n))
    for name in ['skinwash','thread']:
        w=p.wash(n,l=.084)*p.wash(n,l=.054)
        if name=='thread':w*=np.where((x%13<2)|(y%14<2),.82,1.06)[:,:,None]
        scope.map(name,np.repeat(w,3,axis=2))
    from PIL import Image,ImageDraw,ImageFont
    for i,label in enumerate(['PANE','LIDO','CAFFÈ','FIORI','SERA','POSTA','↑   NORD','CENTRO   ↗']):
        im=Image.new('RGB',(256,64),('#803629','#14494c','#892b25','#397164','#323342','#b95d2b','#196354','#27507d')[i])
        d=ImageDraw.Draw(im);d.rectangle((3,3,252,60),outline='#ffdfa1',width=2)
        d.text((128,29),label,anchor='mm',fill='#ffebbd',font=ImageFont.truetype('DejaVuSans-Bold.ttf',36 if i<6 else 31))
        scope.map('sign'+str(i),np.array(im,dtype='f')/255*p.wash(256,64))
def panel(m,x,y,z,w,h,tex,c='ffffff'):
    m.quad([[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],c,tex,spec=-18)
def slab(m,x,y,z,w,d,c,t='setts',scale=.52):
    box(m,x,y-.1,z,w,.2,d,c,t,-13,scale=scale)
COLORS=['c8784a','fdcf8f','cd9653','e8b887','a75038','e1c39e','c67952','84908a']
@cut
def house(m,i,back):
    rng=np.random.default_rng(218+i)
    h=12.91+2.9*(i%2)+.135*i
    w=7.4;frame=['406057','6f3524','454c40','3b5461'][i%4]
    box(m,0,h*.5,-2.08,w,h,4.16,COLORS[i%8],'wall',scale=.25)
    box(m,0,.61,.011,w,1.22,.085,'916c51','bricks',scale=.26)
    for y in [3.37,h-.39,h-.11]:box(m,0,y,.066,w,.17,.251,STONE)
    for x in [-3.58,3.58]:
        box(m,x,h/2,.043,.214,h,.178,'cca579','bricks')
    for j in range(2):
        box(m,0,h+.54,-j*2.4-.89,w+.16,.22,2.73,'a54d32','ribs',rot=rx(24-48*j))
    box(m,1.9,h+1,-1.17,.62,2.2,.62,'b2895a','bricks')
    for _ in range(24):
        x=rng.uniform(-3.4,3.4);y=rng.uniform(.24,h-.2)
        box(m,x,y,.007,rng.uniform(.13,.64),rng.uniform(.046,.22),.018,'ba8157','bricks')
    for j in range(3+i%2):
        y=4.92+3*j
        for a in range(3):
            x=2.31*(a-1)
            box(m,x,y,.043,1.28,2,.138,'f6d8a4')
            box(m,x,y,.119,1.067,1.78,.036,'282630','shop')
            box(m,x,y,.143,.043,1.78,.062,frame)
            for dy in [-.49,.36]:box(m,x,y+dy,.16,1.08,.049,.037,'9e8462')
            box(m,x,y-.983,.168,1.5,.146,.35,STONE)
            for s in (-1,1):
                angle=s*rng.uniform(0,36)
                box(m,x+.86*s,y,.226,.478,1.83,.075,frame,'ribs',rot=ry(angle),scale=.74)
            if not back and (i+a+j)%3:
                box(m,x,y-.987,.483,1.69,.178,.92,'c4a280')
                box(m,x,y-.21,.905,1.64,.076,.083,IRON)
                for dx in np.linspace(-.78,.78,8):box(m,x+dx,y-.58,.905,.029,.764,.032,IRON)
                for s in [-1,1]:box(m,x+s*.78,y-.21,.526,.045,.065,.811,IRON)
                if (a+j)%2:
                    box(m,x,y-.423,.974,.91,.221,.205,'8a452d')
                    box(m,x,y-.283,.964,1.06,.162,.255,'60722c','leaf')
                    for k in range(5):box(m,x-.42+.183*k,y-.19+.054*sin(k*i),.998,.123,.114,.191,'cd3925')
    for x in (-2.34,0,2.34):
        box(m,x,1.37,.089,2.18,2.8,.23,frame)
        box(m,x,1.33,.221,1.86,2.51,.051,'332b31','boards' if x==0 else 'shop')
        for s in [-1,1]:box(m,x+.59*s,1.29,.256,.039,2.38,.043,'af8a61')
        box(m,x,2.07,.247,1.92,.086,.07,STONE)
        if x:box(m,x,.69,.344,1.99,.118,.33,STONE)
    if back:
        pole(m,[-3.13,.12,.196],[-3.13,h,.196],.106,'636359')
        for y in [1,2.46,6,8.54]:box(m,-3.13,y,.15,.3,.078,.41,IRON)
        return
    panel(m,0,2.976,.227,2.34,.647,'sign'+str(i%6))
    for k in range(16):
        x=(k-7.5)*.45
        c=CREAM if k%2 else ['8f2b24','216460','9f4623'][i%3]
        box(m,x,2.641,.85,.451,.099,1.56,c,'thread',rot=rx(16))
        box(m,x,2.324,1.568,.451,.228,.071,c,'thread')
    pole(m,[3.25,3.38,.21],[3.25,3.38,1.459],.041)
    with m.at([3.25,3,1.16],ry(90)):
        box(m,0,0,0,1.43,.51,.124,IRON)
        panel(m,0,0,.067,1.4,.48,'sign'+str(i%6))
        with m.at([0,0,0],ry(180)):panel(m,0,0,.067,1.4,.48,'sign'+str(i%6))
def tower(m,x,z):
    with m.at([x,0,z]):
        box(m,0,9,0,5.6,18,5.6,'c78351','bricks',scale=.24)
        for y in (12,16,18,21,22):box(m,0,y,0,6.12,.327,6.12,CREAM)
        for ang in (0,90,180,-90):
            with m.at([0,0,0],ry(ang)):
                for s in [-1,1]:
                    box(m,s*2.54,11,2.54,.53,22,.53,STONE)
                    box(m,s*1.09,19.76,2.62,1.45,3.58,.38,'b06f3f','bricks')
                    box(m,s*1.09,19.32,2.86,.93,2.37,.14,'30212a')
                pole(m,[0,14,2.8],[0,14,2.99],1.43,CREAM,'wall',12)
                pole(m,[0,14,3],[.57,14.63,3],.086)
                pole(m,[0,14,3],[-.65,14.22,3],.097)
        m.lathe([0,22,0],[(0,4.33),(1,3.38),(3.4,2.04),(6.84,.08)],'467372','ribs',sides=8,spec=-18)
        pole(m,[0,28,0],[0,30,0],.131)
@cut
def tree(m,i):
    rng=np.random.default_rng(202+i)
    pole(m,[0,0,0],[.07,3.74,.1],[.2,.107],'694735','wall')
    for j in range(9):
        a=j*2.411;at=A([1.38*cos(a),4.11+rng.uniform(-.61,1.91),1.34*sin(a)])
        pole(m,[.07,2.52,.08],at,.062,'583738','wall')
        m.ball(at,[1.34,1.43,1.61],['485330','697334','7a822c'][j%3],'leaf',7,.1,-18)
        for k in range(6):m.ball(at+rng.uniform(-1.32,1.32,3),rng.uniform(.23,.71),['556017','90912b','566734'][k%3],'leaf',5,.03,-18)
def cafe(m,x,z):
    pole(m,[x,0,z],[x,2.62,z],.034)
    pole(m,[x,.74,z],[x,.804,z],.497,STONE,'wall',9)
    for s in [-1,1]:
        box(m,x,.443,z+.68*s,.418,.1,.4,'77371e')
        box(m,x,.715,z+.891*s,.429,.456,.08,'873e29')
        for j in [-1,1]:box(m,x+.16*j,.221,z+s*.71,.047,.45,.06,IRON)
    for k in range(10):
        a=k*pi/5
        m.quad([[x,2.77,z],[x+1.53*cos(a),2.24,z+1.53*sin(a)],[x+1.53*cos(a+.628),2.24,z+1.53*sin(a+.628)],[x,2.77,z]],CREAM if k%2 else 'c15b2f','thread',spec=-18)
def market(m):
    slab(m,4,-.15,0,24,87,'756d71','tarmac')
    for x in [-1.4,14.89]:
        if x<0:
            slab(m,x,0,0,5.08,84,'b8a697')
        else:
            # Leave the cross street open all the way through the opposite kerb.
            for a,z in ((-42,11.1),(18.5,42)):
                slab(m,x,0,(a+z)/2,5.08,z-a,'b8a697')
            slab(m,19,-.15,14.8,14,7.4,'756d71','tarmac')
        for i in range(-5,5):
            if x>0 and i==2:continue
            place(m,house((i+(3 if x>0 else 9))%8,False),[x+(2.44 if x>0 else -2.44),0,i*7.4],ry(-90 if x>0 else 90))
    for i in range(-2,4):
        for s in [-1,1]:place(m,house((i+3)%8,False),[i*7.4,0,36*s],ry(180 if s>0 else 0))
    tower(m,9,-40);place(m,house(3,False),[25,0,14.8],ry(-90));tower(m,5,40)
    for i in range(-8,9):
        z=i*4.34
        for x in (1.03,12.45):
            if x>2 and i in (3,4):continue
            box(m,x,-.059,z,.245,.18,4.321,'e1cdb2','wall')
            pole(m,[x,0,z+.72],[x,.696,z+.72],.082,IRON)
            pole(m,[x,.514,z+.72],[x,.612,z+.72],.086,'f5d294')
        box(m,5.62,-.137,z,.081,.018,2.46,CREAM)
        if i%2:
            for x in (6.09,7.31):box(m,x,-.133,z,.053,.024,8.68,'a99a8b','metal')
            pole(m,[-3.82,6.565,z],[15.2,6.642,z],.031)
            if i not in (1,-1,3,5):place(m,tree(i),[12.67,0,z-2.26],np.eye(3)*.74)
        if i in (2,4,-6):place(m,tree(i),[-2.76,0,z+.91],np.eye(3)*.74)
        if i%3==0:
            cafe(m,-2.82,z-1.66)
            box(m,-2.64,.449,z-3.14,.515,.92,.59,'29524e','ribs')
            box(m,-2.64,.937,z-3.14,.543,.104,.61,IRON)
    for x in (6.09,7.31):pole(m,[x,6.59,-35],[x,6.59,35],.032)
    for i in range(-6,6):
        if i not in [-2,-1,0,1,2,3]:place(m,vehicle('car',i%6),[2.26,-.15,4.62*i])
        if i not in [3,4]:place(m,vehicle('car',(3+i)%6),[11.266,-.15,4.62*i],ry(180))
    pole(m,[2.97,-.15,14.82],[2.97,3.36,14.82],.066)
    box(m,2.97,3.019,14.82,.54,1.41,.41,IRON)
def alley(m):
    slab(m,0,0,0,12,55,'665959','bricks',.24)
    for s in [-1,1]:
        for i in range(-3,3):place(m,house((i+4)%7,True),[3.68*s,0,7.4*i],ry(-90*s))
    for s in [-1,1]:place(m,house(2,True),[0,0,20*s],ry(180 if s>0 else 0))
    for z in [-1.6,-4.72,-8]:
        pole(m,[-3.59,4.38,z],[3.6,4.091,z],.033)
        for j in range(7):box(m,j*.696-2.96,3.927,z,.566,.678,.022,COLORS[j],'thread',rot=rz(4*sin(j)))
    # Steel tank, stamped ribs, patched dent and split lid.
    with m.at([-1.54,0,-1.41],ry(-13)):
        for x in [-.76,.76]:
            for z in [-.49,.49]:place(m,wheel(.12),[x,.126,z])
        box(m,0,.704,0,1.89,1.053,1.175,'42645a','metal')
        for x in [-.84,-.48,0,.48,.84]:
            box(m,x,.712,.612,.063,.922,.095,'5a7867','metal',rot=rz(9 if x==0 else 0))
        for y in [.244,1.209]:box(m,0,y,0,2,.093,1.268,'274642','metal')
        for s in [-1,1]:
            box(m,.484*s,1.281,0,.95,.074,1.313,'1b292d','ribs',rot=rx(4*s))
        box(m,.27,.839,.607,.317,.282,.033,'d09f46','bricks',rot=rz(-13))
        for j in range(12):box(m,sin(j*15)*.832,.31+.073*j,.598,.26,.021,.02,'905437','metal',rot=rz(6*j))
    with m.at([-.52,0,-4.41],ry(18)):
        box(m,0,1.31,0,2.37,2.66,.244,'947454','bricks')
        box(m,0,1.19,.124,1.37,2.45,.08,'30232a','boards')
        box(m,.63,1.22,.56,.102,2.43,1.16,'416461','boards')
        box(m,0,2.46,.241,.53,.183,.264,'ffcc7a','grain',-32)
    for j in range(8):
        x=-2.74+.14*sin(j*8);z=-1.67-.41*(j//3)
        box(m,x,.222+.442*(j%3),z,.69,.419,.43,'b16c33','ribs',rot=ry(j*11))
        for dy in [.051,.38]:box(m,x,.442*(j%3)+dy,z+.221,.673,.058,.041,'62381b')
    for i in range(19):box(m,-2.7+5.28*abs(sin(i*17)),.003,-.44*i,.672,.004,.191,'738697','metal')
def road(m):
    slab(m,6,0,0,38,150,'625e68','tarmac',.32)
    slab(m,-4,.005,0,4,142,'ae9371','gravel',1.7)
    box(m,-6.24,.94,0,6.6,.93,136,'8b872f','leaf',rot=rz(-26))
    for x in [3.46,6.93,10.44,11.58,15.02,18.62]:
        for j in range(-9,10):box(m,x,.006,j*7.5,.126,.012,7.5 if x in [3.46,18.62] else 3.51,'ecdbb4','wall')
    box(m,11,.34,0,.56,.68,148,'c4ab87')
    for j in range(-8,9):
        z=8*j+3.88
        if abs(z)>15:box(m,2.884,.463,z,.144,.96,.177,CREAM)
        if abs(z)>15:box(m,2.884,.716,z,.16,.215,.19,IRON)
        if not j%2:
            pole(m,[11,0,z],[11,9.46,z],[.194,.119],'635961')
            for s in (-1,1):
                pole(m,[11,9.37,z],[11+2.41*s,9.82,z],.073)
                box(m,11+2.41*s,9.74,z,1.36,.183,.359,'382e3b')
    for z in (-13,21):
        for x in (2.46 if z<0 else 3.3,18.97):pole(m,[x,0,z],[x,6.8,z],.155,'95867b')
        box(m,10.71,6.35,z,16.86,.36,.45,'928987')
        for i in range(2):
            box(m,6.08+5.48*i,6.92,z+.40,5.21,2.1,.34,'272c35')
            panel(m,6.08+5.48*i,6.92,z+.58,5.14,2.05,'sign'+str(6+i))
    for i in range(-6,7):
        x=31+.4*sin(i)
        box(m,x,2.63,i*9,1.7,5.22,1.21,'aa9583','bricks')
        box(m,x,5.23,i*9,5.16,1.11,9.06,'ae9687')
        place(m,house((i+7)%8,True),[42,0,i*7.4],ry(-90))
        if abs(i)>1:place(m,tree(i),[22,0,i*7.5])
    for i in range(-4,6):
        place(m,house((i+5)%8,True),[i*7.4,0,-51+i],ry(-19))
    tower(m,16,-48);tower(m,34,14)
    # Guard rail ends in the lay-by. Leave the bare bank on the other side clear.
    x,y,z=b.RAIL
    for j in range(12):box(m,x,.347,z+2*j+.046,.156,.679,.127,'807879','metal')
    for h in [.398,.55,.657]:box(m,x,h,z+11.07,.25,.116,22.6,'b8ada1','metal')
    box(m,x,.532,z-.262,.27,.376,.148,'b9af9f','metal')
def setpiece(m,name):
    {'road':road,'street':market,'alley':alley}[name](m)
@cut
def spokes(m):
    pts=[[0,.36+.342*cos(t),.342*sin(t)] for t in np.linspace(0,2*pi,25)]
    m.tube(pts,.025,'272332','elm',5,.18,-18)
    for j in range(0,24,3):pole(m,[0,.36,0],pts[j],.008)
@cut
def bicycle(m):
    for a,t in [([0,.36,-.53],[0,.34,0]),([0,.36,-.53],[0,.91,-.147]),([0,.34,0],[0,.91,-.147]),([0,.84,-.147],[0,.814,.363]),([0,.34,0],[0,.814,.363]),([0,.36,.53],[0,1.095,.29])]:
        pole(m,a,t,.032,'a52e19')
    pole(m,[-.29,1.116,.304],[.29,1.116,.304],.021)
    place(m,torso(2),[0,.94,-.148],rx(27))
    place(m,head(2),[0,1.544,.146])
    for s in (-1,1):
        pole(m,[.19*s,1.333,.023],[.255*s,1.109,.314],.051,'c98c24','thread')
def cycle(f):
    door=1.08*(ease(f,60,88)-ease(f,113,137))
    van=1.55*(ease(f,149,185)-ease(f,247,268))
    return 3.68+door-van,-21.18+.141*f
def bike_yaw(f):
    return np.degrees(np.arctan2(cycle(f+1)[0]-cycle(f-1)[0],.282))
def rider(m,f):
    x,z=cycle(f)
    with m.at([x,-.15,z],ry(bike_yaw(f))):
        place(m,bicycle(),[0,0,0])
        for axle in (-.53,.53):
            roll=rx(np.degrees(z/.36))
            place(m,spokes(),A([0,.36,axle])-roll@[0,.36,0],roll)
        for s in (-1,1):
            pedal=[s*.151,.354+s*.168*sin(.214*f),s*.168*cos(.214*f)]
            knee=[s*.13,.64+s*.12*sin(.214*f),.201]
            pole(m,[s*.112,.94,-.15],knee,.088,'313a51','thread')
            pole(m,knee,pedal,.067,'323451','thread')
            box(m,*pedal,.102,.091,.203,'412122')
def junction(f):
    t=max(0,f-268)
    # Quarter turn around the block, then straight through the opening in the kerb.
    u=min(1,max(0,(t-12)/16))
    a=u*pi/2
    yield 'van',4,4.24+2.8*(1-cos(a))+.29*max(0,t-28),10+min(2.,t/6)+2.8*sin(a),90*u
    # Brake into the stop by the far end of the street.
    d=min(53,max(0,f-244))
    yield 'tram',1,6.70,-35+.235*(min(244,f)+d-d*d/106),0
    for j in range(3):
        z=22-.213*f+j*24
        if abs(z)<34:yield 'car',j+2,9.18,z,180
def traffic(f):
    for i,t in enumerate(b.PASS):
        z=(f-t)*.63
        if abs(z)<53:yield 'truck',i,5.21,z,0
    for lane,period,speed in [(8.63,52,.84),(13.21,49,-.74),(16.67,70,-.61)]:
        for j in range(-2,22):
            z=(f-808-17*lane%period-period*j)*speed
            if abs(z)<48:yield 'truck' if j%3==1 and lane>10 else 'car',j%6,lane,z,int(speed<0)*180
    if 1060<=f<1230:
        t=f-1157
        yield 'van',4,5.21,t*.204+.00014*t**3,0
def action(m,f,name):
    import play,look
    vp=look.view(*play.lenses[f],9/16)[0]
    def seen(x,y,z,r):
        u,v,_,w=vp@[x,y,z,1]
        return w>-r and abs(u)<w+r*abs(vp[0,:3]).sum() and abs(v)<w+r*abs(vp[1,:3]).sum()
    if name=='street':
        for i,x,z,angle in routes(f):
            if seen(x,.92,z,1.13):walker(m,i,f,x,0,z,angle)
        x,z=cycle(f)
        if seen(x,1,z,1.5):
            rider(m,f)
        for i,y in enumerate([3.46,2.62]):
            on=(f>=267)==bool(i)
            pole(m,[2.97,y,14.62],[2.97,y,14.50],.181,('ff3c12' if i==0 else '35ff49') if on else '352934')
            if on:box(m,2.97,y,14.49,.226,.224,.03,'ff2b03' if i==0 else '67ff32','grain',-32)
        for k,i,x,z,angle in junction(f):
            if seen(x,1.5,z,6.8 if k=='tram' else 3):
                place(m,vehicle(k,i),[x,-.15,z],ry(angle))
    elif name=='alley':
        walker(m,7,f,-.47,0,-3.92,22,True)
        for j in range(5):
            u=(f/33+j*.23)%1
            m.ball([-2.74,2.43-u*1.561,-1.53],[.014,.03,.016],'cedcf2','metal',5,.04,-18)
    else:
        for k,i,x,z,angle in traffic(f):
            if seen(x,1.25,z,5.3 if k=='truck' else 2.83):
                place(m,vehicle(k,i),[x,0,z],ry(angle))
