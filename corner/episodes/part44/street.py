"""Sunlit cul-de-sac. Same entrance, brass number and step at both scales."""
import numpy as np
from model import A, Mesh, ry, rz, rx, col


def paving(scope):
    from PIL import Image, ImageDraw
    rng=np.random.default_rng(4408)
    p=Image.new("RGB",(384,384),"#6b6260")
    d=ImageDraw.Draw(p)
    for j in range(18):
        for i in range(-1,9):
            x,y=i*48-24*(j%2),j*384//18
            base=(A([156,139,125])+rng.normal(0,9)).astype(int)
            d.rounded_rectangle((x,y,x+47,y+20),4,tuple(base),outline=tuple(base-30))
            d.line((x+5,y+2,x+39,y+2),fill=tuple(base+21))
    scope.map("stones",np.array(p)*rng.normal(1,.078,(384,384,1))/255)


def entrance(m):
    # The only turquoise in the street is the door at number eleven.
    def box(x,y,z,w,h,d,c,tex="plaster"):
        m.box([x,y,z],[w,h,d],c,tex,1.9,31)
    box(0,1.33,.07,1.98,2.76,.14,"714c37")
    box(0,1.31,.148,1.62,2.64,.045,"193739")
    box(0,1.31,.17,1.51,2.59,.032,"008677","grain")
    for s in [-1,1]:
        box(s*.91,1.3,.18,.19,2.6,.24,"edc488")
        box(s*.91,.24,.206,.25,.48,.33,"b59074")
        for y,h in [(.55,.73),(1.79,1.25)]:
            box(.35*s,y,.192,.602,h,.034,"004c4f")
            box(.35*s,y+.017,.209,.54,h-.064,.027,"10aa91")
            box(.35*s,y+.015,.225,.48,h-.143,.021,"078777")
        box(.04*s,2.02,.27,.03,.147,.023,"ffcd65","metal")
        box(.04*s-.012,2.078,.271,.04,.022,.024,"ffcd65","metal")
        box(.04*s,1.946,.274,.057,.02,.021,"efb855","metal")
    box(0,1.034,.22,.47,.109,.044,"422b25","metal")
    box(0,1.05,.25,.44,.066,.031,"e4a644","metal")
    box(.605,1.066,.246,.096,.218,.048,"714326","metal")
    m.ball([.605,1.07,.30],.059,"ffc967","metal",12,spec=63)
    box(0,2.709,.19,2.19,.2,.42,"f6d4a1")
    box(0,2.843,.225,2.43,.106,.57,"b16746")
    box(0,.028,.294,2.25,.056,.59,"c3a287")
    for y in [.12,.42,.73,1.14,1.93,2.07]:
        for i in range(2):
            x=(-1 if i else 1)*(1.15+.31*np.cos(y*11)**2)
            box(x,y,.012,.238,.099,.033,"b96e48")
    for x in (-1.19,1.19):
        box(x,2.08,.145,.046,.04,.32,"392830","metal")
        box(x,1.99,.29,.185,.27,.15,"ffdc94")
        for y in [1.84,2.13]:
            box(x,y,.29,.22,.046,.2,"3b2b32","metal")
        for j in [-1,1]:
            box(x+j*.09,1.99,.366,.02,.28,.02,"382b30","metal")


def block(m,wall,shutter,door=False,extra=False):
    def box(x,y,z,w,h,d,c,tex="plaster"):
        m.box([x,y,z],[w,h,d],c,tex,1.5,31)
    box(0,4.9,-.2,7.2,9.9,.4,wall)
    for y in [.32,3.21,6.39,9.61]:
        if door and y<1:continue
        box(0,y,.073,7.24,.164,.221,"f1cc99")
        box(0,y-.14,.042,7.19,.122,.094,"a56547")
    for x in [-3.43,3.43]:
        box(x,4.82,.073,.228,9.68,.15,"d49d70")
    for j,x in enumerate([-2.27,0,2.27]):
        for floor in range(3):
            if not j and extra and floor==0:
                box(x,1.44,.07,1.35,2.85,.15,"56403a","rib")
                box(x,2.17,.16,1.14,.81,.07,"352e32")
                continue
            if j==1 and door and floor==0:
                entrance(m)
                continue
            y=floor*3.2+1.65
            box(x,y,.055,1.41,2.06,.12,"ecbb85")
            box(x,y,.13,1.21,1.91,.044,"3d454e","grain")
            box(x,y-.46,.155,1.18,.89,.018,"514340")
            for h in [0,.59]:
                box(x,y+h,.19,1.23,.048,.07,"c38764")
            box(x,y,.188,.05,1.92,.07,"ddb88d")
            for s in (-1,1):
                box(x+s*.826,y,.174,.359,1.99,.128,shutter,"rib")
                for h in [-.87,0,.87]:
                    box(x+s*.825,y+h,.242,.36,.081,.034,shutter)
            box(x,y-1.06,.203,1.68,.123,.49,"e9c497")
            if (j+floor)%2:
                box(x,y-.94,.38,.93,.198,.22,"963c29")
                for i in range(-3,4):
                    m.ball([x+i*.119,y-.826+.044*np.sin(i*9),.421],[.138,.123,.156],"506037","grain",6,spec=31)
                    m.ball([x+i*.117,y-.75+.04*np.sin(i*7),.51],.063,"ee5633" if j else "ffba43","grain",5,spec=31)
            if floor:
                box(x,y-.42,.481,1.61,.047,.06,"392930","metal")
                for i in range(-4,5):
                    box(x+i*.184,y-.731,.486,.027,.62,.026,"362935","metal")


def street():
    m=Mesh()
    m.quad([[-18,0,17],[18,0,17],[18,0,-13],[-18,0,-13]],"ffffff","stones",(12,10),spec=30)
    for x,z,angle in [(2.46,-7.25,0),(-5.1,-3.65,90),(5.8,-3.65,-90)]:
        for i in (0,1,2):
            if not angle and i==2: continue
            with m.at([x,0,z],ry(angle)):
                with m.at([(-7.2*i if angle>=0 else 7.2*i),0,0]):
                    j=(i+(angle//90))%3
                    block(m,["d88b59","ebb683","c2745b"][j],["595f4a","3b5060","6d3d38"][j],angle==0 and i==0,i==1)
    for x in (-3.65,4.5):
        m.box([x,.046,2.1],[1.35,.092,17.9],"bca68c","plaster",1,31)
        for z in np.arange(-5.7,10,2.2):
            m.ball([x,.302,z],[.096,.248,.096],"453840","metal",7,spec=31)
            m.ball([x,.481,z],.093,"b68b62","metal",7,spec=31)
    # Parked delivery van tucked into the shade at the other side of the street.
    for z,c in [(-3.4,"c09a52"),(3.8,"496576")]:
        with m.at([-2.04,0,z],ry(180)):
            m.box([0,.67,0],[1.62,.82,3.65],c,"plaster",2,31)
            m.box([0,1.28,-.38],[1.56,.799,2.78],c,"plaster",2,31)
            m.box([0,1.32,.69],[1.57,.503,.579],"353541","grain",2,31)
            for s in (-1,1):
                for d in (-1,1):
                    m.tube([[s*.73,.296,d*1.16],[s*.88,.296,d*1.16]],.296,"231c26","grain",12,spec=31,ref=A([0,1,0]))
                    m.tube([[s*.88,.296,d*1.16],[s*.89,.296,d*1.16]],.14,"776c66","metal",9,spec=31,ref=A([0,1,0]))
    return m


def yard():
    m=Mesh()
    with m.at([0,0,-.76]):
        block(m,"d88b59","595f4a",True)
    m.box([0,-.09,0],[14,.18,9],"a58565","plaster",2,31)
    rng=np.random.default_rng(4433)
    # The exposed cut in the earth climbs away from the door toward +X.
    m.box([3.35,-.066,1.2],[3.71,1.71,4],"9c623c","plaster",2,31,rot=rz(27))
    for i in range(388):
        x,z=rng.uniform(.95,4.2),rng.uniform(-.33,3.2)
        y=max(0,.81+(x-3.35)*.51)
        r=rng.uniform(.018,.094)
        m.ball([x,y,z],[r*1.36,r*.83,r],rng.choice(["956044","633c2d","b78055","d4a87a","995336"]),"plaster",5,spec=31)
    return m
