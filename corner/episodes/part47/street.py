"""Fifth Street. Adapted from the Corner Part 31 street. Modular masonry and shop fittings in street coordinates."""
from functools import lru_cache
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
from model import A,Mesh,ry,rz,rx,col,mix,norm
from motion import ease
NAMES=['LA POSTE','LA PRESSE','CAFÉ LUC','PÂTISSERIE','MERCERIE','VIN & CIE','HÔTEL','LE FOUR','OPTICIEN']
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


def legend(scope, name, caption, dims, colour, ink, serif=False):
    w,h=dims
    im=Image.new('RGB',(w,h),'#'+colour)
    d=ImageDraw.Draw(im)
    d.rectangle((6,6,w-7,h-7),outline='#e6bf80',width=3)
    d.rectangle((12,12,w-13,h-13),outline='#b69467',width=1)
    font='library/cast/DejaVuSerif-Bold.ttf' if serif else 'engine/fonts/Inter-Bold.ttf'
    for size in range(h-12,10,-1):
        face=ImageFont.truetype(font,size)
        if face.getlength(caption)<w-48:break
    a,b,c,e=d.textbbox((0,0),caption,font=face)
    x,y=(w-c-a)//2,(h-e-b)//2
    d.text((x+2,y+4),caption,font=face,fill='#161f24')
    d.text((x,y),caption,font=face,fill='#'+ink)
    grain=np.random.default_rng(w).normal(1,.046,(h,w,1))
    scope.map(name,np.clip(np.asarray(im)/255*grain,0,1))

def paint_signs(scope):
    textures(scope)
    legend(scope,'home','SPERM BANK',(864,192),'145054','fff1c3')
    legend(scope,'away','FIRST NATIONAL',(1056,188),'372331','ffda8a',True)
    legend(scope,'number','47',(128,118),'163645','fff5cf')
    legend(scope,'fifth','FIFTH ST',(344,100),'163645','fff5cf')
    legend(scope,'police','POLICE',(372,102),'253145','fff5cf')

def entrance(m, bank=False):
    broad=1.38 if bank else .84
    color='45313a' if bank else '154545'
    brass='e7b265'
    box(m,0,1.55,.33,7.47,3.12,.125,'dbba93' if bank else 'ffc793')
    for j in range(13):box(m,0,.115+j*.245,.398,7.46,.009,.012,'c49673')
    for s in (-1,1):
        with m.at([s*(broad+1.4),1.34,.401]):
            box(m,0,0,0,1.29,1.948,.11,color)
            wall(m,0,0,.068,1.173,1.815,'d3e6de','window2')
            box(m,0,-.979,.1,1.48,.11,.33,'edbd8f')
            for i in [-1,1]:
                with m.at([i*.61,0,.075],ry(-i*14)):
                    wall(m,i*.22,0,0,.428,1.932,'ffffff','slats0' if not bank else 'slats1')
        box(m,s*(broad+.061),1.13,.455,.172,2.26,.227,color)
        box(m,s*(broad+.108),1.13,.576,.018,2.25,.021,brass,'metal')
        box(m,s*broad/2,1.1,.42,broad,2.2,.07,color)
        wall(m,s*broad/2,1.379,.461,broad-.084,1.534,'88aba9' if not bank else 'baa39a','window0')
        box(m,s*broad/2,.309,.48,broad-.132,.426,.072,'276361' if not bank else '67423a')
        box(m,s*broad/2,.062,.511,broad-.064,.08,.022,brass,'metal')
        box(m,s*.086,1.075,.524,.04,.53,.06,brass,'metal')
        for y in [.852,1.30]:box(m,s*.086,y,.49,.05,.04,.064,brass)
    box(m,0,2.219,.515,2*broad+.28,.105,.174,color)
    w=4.08 if bank else 2.43
    box(m,0,2.591,.524,w+.122,.692,.245,color)
    for y in [2.247,2.926]:box(m,0,y,.56,w+.162,.047,.28,'ab7546','elm')
    wall(m,0,2.588,.657,w,.622,'ffffff','away' if bank else 'home',-14)
    if bank:
        for x in (-2.35,2.35):
            m.tube([[x,0,.73],[x,.38,.73],[x,2.82,.73],[x,3.18,.73]],[.36,.29,.24,.36],'f1dbb6','plaster',12,.24,-11)
            for y in [.17,.37,2.77,3.04]:box(m,x,y,.73,.69,.164,.719,'dac2a4')
    else:
        wall(m,.003,2.028,.502,.213,.196,'ffffff','number',-14)
        wall(m,-1.36,1.853,.419,.61,.182,'ffffff','fifth',-14)
        for i in (-1,1):
            bouquet(m,[i*1.39,0,.81],np.random.default_rng(i+7),'dd4233' if i<0 else 'e29825',.43,10)
            with m.at([i*1.147,1.51,.516]):
                m.ball([0,0,0],[.104,.194,.108],'ffe2a1','grain',8,.7,-14)
                for y in [-.174,.174]:box(m,0,y,0,.198,.043,.191,color)

def patrol(m):
    with m.at([3.75,0,8.93],ry(-83)):
        car(m,[0,0,0],'263648')
        for s in [-1,1]:
            box(m,.871*s,.647,-.11,.016,.551,1.72,'e8dfca')
        with m.at([.884,.66,-.1],ry(90)):
            wall(m,0,0,0,1.334,.364,'ffffff','police',-14)
        box(m,0,1.507,-.21,1.39,.052,.268,'2b3033')
        for s in [-1,1]:
            box(m,.45*s,1.61,-.21,.456,.163,.258,'ffffff','grain',61 if s==1 else 62)

def avenue():
    m=Mesh();rng=np.random.default_rng(47)
    m.quad([[-58,0,16],[58,0,16],[58,0,-6],[-58,0,-6]],'ffffff','setts',(32,6),spec=-12)
    for sign,z,cx in [(1,-1.03,.36),(-1,12.97,4.1)]:
        for i in range(-5,6):
            x=cx+8*i
            with m.at([x,0,z],ry(0 if sign==1 else 180)):
                building(m,1 if not i else (i+sign*2)%9,rng,abs(i)>2)
                if i==0:entrance(m,sign==-1)
        curb=2.32 if sign==1 else 10.14
        for j in range(-43,45):
            box(m,j,-.084,curb-sign*1.847,.994,.17,3.68,'bd9d80','plaster',-13)
            box(m,j,-.045,curb,.989,.102,.18,'f4cd9e')
            if j%4==2 and abs(j)>3:
                with m.at([j,0,curb-sign*.16]):
                    m.tube([[0,0,0],[0,.57,0],[0,.65,0]],[.088,.061,.048],'243342','metal',8,.46,-11)
                    m.tube([[0,.419,0],[0,.495,0]],.071,'dbaa53','metal',8,.33,-11)
            if (j+sign*5)%12==0:
                with m.at([j,0,curb-sign*.47]):
                    box(m,0,1.96,0,.09,3.97,.09,'303336')
                    box(m,0,3.943,sign*.32,.106,.102,.67,'222c37')
                    box(m,0,3.83,sign*.65,.51,.186,.318,'cca576')
    for sign in [-1,1]:
        for j in range(-2,3):
            with m.at([sign*42,0,j*8+4],ry(-90*sign)):
                building(m,(j+sign)%9,rng,True)
    for i,x in enumerate([-28,-21,-13,-7,10,18,25,32]):
        with m.at([x,0,8.93],ry(-90)):
            car(m,[0,0,0],['b36844','d1ad78','345764'][i%3],i==2)
    for i,x in enumerate([-32,-25,-14,-8,24,30]):
        with m.at([x,0,3.54],ry(90)):
            car(m,[0,0,0],['918258','46616a','c17f43'][i%3],i==1)
    patrol(m)
    for x in (-50,50):
        with m.at([x,0,0],ry(90)):
            wall(m,0,28,0,93,60,'90b7e7','grain',-14)
    return m.pack()
