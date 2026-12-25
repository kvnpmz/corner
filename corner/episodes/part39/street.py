"""The agency on Rue des Orfèvres, dressed from Part 31. Modular masonry and shop fittings in street coordinates."""
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
from model import A,Mesh,ry,rz,rx,col,mix,norm
NAMES=['LA POSTE','LA PRESSE','SPECIAL AGENTS','PÂTISSERIE','MERCERIE','VIN & CIE','HÔTEL','LE FOUR','OPTICIEN']
paint=['1e464b','244039','163e54','924928','414a3b','643142','203749','71342d','326658']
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
    if i%2==0 and i!=2:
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

def block():
    m=Mesh()
    rng=np.random.default_rng(88)
    m.quad([[-12,0,-34],[9,0,-34],[9,0,12],[-12,0,12]],'ffffff','setts',(5,11),spec=-12)
    for i in range(-4,2):
        with m.at([4.35+rng.uniform(-.1,.12),0,i*8+1.5],ry(-90)):
            building(m,2 if i==-1 else (i+9)%9,rng)
    for z in range(-32,10):
        box(m,3.08,-.084,z,3.66,.171,1.02,'bc9e83')
        box(m,1.33,.039,z,.148,.093,.984,'e3c6a5')
        if z%4==2 and z!=2:
            m.tube([[1.456,0,z],[1.456,.58,z],[1.456,.62,z]],[.096,.069,.058],'36444b','metal',8,.4,-11)
            m.tube([[1.456,.41,z],[1.456,.52,z]],.075,'d2a766','metal',8,.3,-11)
    for z in (0.,3.,-3.51):
        bouquet(m,[3.54,.02,z],rng,'ff6350',.52)
    return m.pack()
