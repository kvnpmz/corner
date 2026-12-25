"""Fun run course. Shopfronts, setts and window paintings from Part 19, Rue des Orfèvres."""
from functools import lru_cache
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
from model import A,Mesh,ry,rz,rx,col,mix,norm
from motion import ease
from blocking import road
from directions import when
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

@lru_cache(None)
def block(i):
    rng=np.random.default_rng(383+i)
    m=Mesh()
    building(m,i,rng)
    for x in [-2.3,2.3]:
        bouquet(m,[x,.015,.91],rng,("f55334","ffe482")[i%2])
    # A line of bunting all the way down the course.
    m.tube([[-4,2.87,1.9],[0,2.57,1.9],[4,2.87,1.9]],.012,'4a3732','grain',4,.3,-11)
    for j in range(-5,6):
        x=j*.72
        y=2.57+.075*abs(x)
        m.quad([[x-.23,y,1.9],[x+.23,y,1.9],[x+.015,y-.46,1.91],[x-.015,y-.46,1.91]],
                ['ed4532','fdd760','219787'][j%3],'cloth',spec=-11)
    return m.pack()


@lru_cache(maxsize=22)
def facade(index,side):
    at = A([side*6,.12,0])
    R = ry(-side*90)
    data = {}
    for tex, vertices in block(index).items():
        v = vertices.copy()
        v[:,:3]=v[:,:3]@R.T+at
        v[:,3:6]=v[:,3:6]@R.T
        data[tex]=v
    return data


@lru_cache(None)
def distant():
    m = Mesh()
    with m.at([0,.12,-37],np.eye(3)*1.55):
        for i in (-1,0,1):
            with m.at([8*i,0,0]):
                building(m,i+5,np.random.default_rng(384+i),True)
    return m.pack()


def street(f,shot):
    distance = road(f)
    here = int((distance+4)//8)
    m = Mesh()
    exterior = shot in ("starter","launch","winner","tail","slam","tape","payroll","stow")
    if exterior:
        m.quad([[-8,0,-54],[8,0,-54],[8,0,42],[-8,0,42]],'ffffff','setts',(4,24),
               ofs=(0,distance/4),spec=-12)
    for side in (-1,1):
        if exterior:
            box(m,side*5.1,.06,0,2.2,.12,96,'ccb08d')
        reach = 5 if exterior else 3
        for j in range(here-reach,here+3):
            if shot=="starter" and side==1 and -4<=j<=-1:
                continue
            for tex, vertices in facade((j+side*2)%9,side).items():
                v=vertices.copy()
                v[:,2]+=j*8-distance
                m.batches[tex].append(v)
    if shot=="stow":
        for tex, vertices in distant().items():
            v=vertices.copy()
            v[:,2]*=-1
            m.batches[tex].append(v)
    if shot != "starter":
        for tex, vertices in distant().items():
            m.batches[tex].append(vertices)
    return m.pack()


def gate(m,z,sign):
    for s in [-1,1]:
        m.tube([[s*3.32,0,z],[s*3.32,4.11,z]],.058,"ece6d2","metal",8)
        m.box([s*3.32,.12,z],[.57,.24,.45],"243846","metal")
        for y in [.51,1.16,1.81,2.46,3.11]:
            m.tube([[s*3.32,y,z],[s*3.32,y+.26,z]],.06,"d43c25","cloth",8)
    wall(m,0,3.57,z,6.7,1.03,'ffffff',sign,31)


def race(m,f):
    z=road(when("moment.snap"))+2.19-road(f)
    if f<205:
        gate(m,-11.86-road(f),"start")
        m.box([0,.002,-11.54-road(f)],[6.4,.004,.14],"ffefcc")
    if z>26 or f>when("moment.stop")+5:
        return
    gate(m,z,"finish")
    m.box([0,.002,z],[6.4,.004,.18],"fff4d7")
    # Two free ends spring back, flutter and fall after the tear.
    t=f-when("moment.snap")
    for s in [-1,1]:
        edge=None
        for j in range(26):
            u=j/25
            loose=ease(t,0,18)*u
            bend=ease(t,-5,0)*u**3
            x=s*(3.32*(1-u)+2.64*loose)
            y=.659-.12*u+.05*bend+loose*(.43*sin(u*9-t*.5)+.48-.036*t)
            q=z+.19*bend+loose*(1.74+.58*sin(t*.39+u*6))
            dy=.063+.017*loose
            a=[x,y+dy,q]; b=[x,y-dy,q+.01]
            if edge:
                m.quad([edge[0],a,b,edge[1]],'ffffff','ribbon',spec=31,uv=[
                      [-s*(j-1)*.2,1],[-s*j*.2,1],[-s*j*.2,0],[-s*(j-1)*.2,0]])
            edge=a,b
