"""Paving and shuttered tenements from Part 44, around a Romanesque portal."""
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


def block(m,wall,shutter,extra=False):
    def box(x,y,z,w,h,d,c,tex="plaster"):
        m.box([x,y,z],[w,h,d],c,tex,1.5,31)
    box(0,4.9,-.2,7.2,9.9,.4,wall)
    for y in [.32,3.21,6.39,9.61]:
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


from scenery import oak, brass, cross, glass

GATE=A([3.62,0.,.08])

def church(m):
    def stone(p,d,t="dbc298",r=None):
        m.box(p,d,t,"plaster",1.4,31,rot=r)
    for side in (-1,1):
        stone([2.76*side,3.2,-.22],[3.53,7.2,.39])
        for i in range(8):
            stone([1.165*side,.162+.331*i,.049],[.33,.327,.291],"f2d59e" if i%3 else "ecd9b7")
        for y in [.128,2.64]:
            stone([1.163*side,y,.142],[.476,.197,.367],"cc9e78")
            stone([1.163*side,y+.106,.142],[.487,.066,.378],"f7d9a5")
        for j in (-1,1):
            x=side*(2.162+.156*j)
            m.tube([[x,.1,.02],[x,6.8,.02]],.135,"c69a74","plaster",10,.57,31)
        glass(m,side*3.02,2.49,.062,1.19)
        stone([side*3.14,.29,0],[3.42,.58,.235],"a0856d")
        stone([side*3.14,.61,0],[3.42,.098,.345],"efd1a2")
        x=side*1.61
        oak(m,[x,2.266,.095],[.067,.124,.519],"281f27")
        m.box([x,2.095,.279],[.203,.31,.21],"ffd482","grain",2,60)
        for y in [1.925,2.25]:
            oak(m,[x,y,.279],[.264,.047,.257],"3c302d")
        for i in [-1,1]:
            brass(m,[x+.098*i,2.091,.38],[.018,.32,.018])
    stone([0,4.74,-.22],[2.1,4.22,.391])
    oak(m,[0,3.12,.041],[2.16,1.012,.115],"5d2520")
    cross(m,0,3.07,.146,.96)
    for i in range(17):
        a=np.pi*(i+.5)/17
        stone([1.177*np.cos(a),2.618+1.177*np.sin(a),.065],[.219,.332,.304],
              "ebcf9d" if i%2 else "e2bc8b",rz(180*a/np.pi-90))
    for s in [-1,1]:
        with m.at([s*.883,2.91,.133],rz(-s*36)):
            brass(m,[0,0,0],[.028,.576,.024])
    for x in [-3.74,-2.49,2.49,3.74]:
        m.tube([[x,0,.21],[x,.41,.21]],[.19,.274],"975233","elm",9,.4,31)
        m.ball([x,.475,.207],[.29,.29,.28],"536234","grain",8,.5,31)
        for i in range(7):
            m.ball([x+.217*np.cos(i),.526+.17*np.sin(i),.42],.063,"ff795a","cloth",6,.62,31)
    oak(m,[0,1.38,-1.66],[3.83,3.59,.117],"1d1521")
    oak(m,[0,2.66,-.81],[2.35,.2,1.78],"382522")

def door(m,angle):
    with m.at(GATE,ry(-90)):
        for side in (-1,1):
            with m.at([side*1.,0,.09],ry(angle if side==-1 else 0)):
                with m.at([-side*.5,0,0]):
                    oak(m,[0,1.318,0],[1,2.636,.106],"562420")
                    for y,h in [(.527,.749),(1.83,1.277)]:
                        oak(m,[0,y,.068],[.83,h,.058],"3a1d22")
                        oak(m,[0,y,.099],[.722,h-.119,.027],"693020")
                        oak(m,[0,y,.115],[.63,h-.194,.014],"52221b")
                    cross(m,0,1.887,.132,.714)
                    for y in [.24,2.36]:
                        oak(m,[side*.275,y,.14],[.43,.074,.035],"29202a")
                        for x in [.14,.29,.415]:
                            m.ball([side*x,y,.164],.021,"e8ac51","metal",6,.56,32)
                    brass(m,[-side*.143,1.029,.06],[.139,.204,.043])
                    m.ball([-side*.143,1.03,.133],.067,"f6c067","metal",10,.69,32)

def street():
    m=Mesh()
    m.quad([[-18,0,17],[18,0,17],[18,0,-13],[-18,0,-13]],"ffffff","stones",(12,10),spec=30)
    for i,(x,z,angle) in enumerate([(.18,-8.94,0),(-6.1,-4.83,90),(-6.1,2.37,90),(3.62,-7.93,-90),(3.62,8.13,-90)]):
        with m.at([x,0,z],ry(angle)):
            block(m,["df9e70","f4bd8e","c2745b"][i%3],["476456","3b5060","703737"][i%3],i==1)
    with m.at(GATE,ry(-90)):
        church(m)
    with m.at([-4.96,0,7.05],ry(-169)):
        block(m,"c97858","355054")
    with m.at([-.71,0,8.91],ry(180)):
        block(m,"cfa063","465555")
    for x in (-4.95,2.995):
        for z in range(-4,6):
            m.box([x,.016,z*1.84],[1.41,.04,1.835],"dbc6a2","plaster",2,31)
        for z in [-4,-2.1,2.1,4]:
            m.tube([[x-.52,0,z],[x-.52,.5,z]],.061,"3a2d31","metal",8,.6,31)
            m.ball([x-.52,.51,z],.085,"ddb068","metal",8,spec=32)
    return m
