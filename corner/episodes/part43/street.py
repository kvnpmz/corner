"""The Part 37 agency after midnight. Lit linen blinds and cut paper figures."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from model import Mesh, ry
from blocking import LOCK


def curtain(seed):
    rng = np.random.default_rng(seed)
    im = Image.new("RGB",(400,500),"#ffb365")
    d = ImageDraw.Draw(im)
    for i in range(30):
        x,y = rng.integers(0,400),rng.integers(0,228)
        d.ellipse((x,y,x+9,y+9),fill="#fff594")
    for x,y,s in [(78,247,1),(299,211,-1)]:
        y += rng.integers(-39,34)
        ink = "#63293e"
        crown = x+rng.integers(-38,38)
        d.polygon([(x-45,y-30),(x+42,y-30),(crown,y-136)],ink)
        d.ellipse((crown-9,y-144,crown+9,y-126),fill=ink)
        d.ellipse((x-45,y-53,x+45,y+54),fill=ink)
        d.polygon([(x+s*39,y-11),(x+s*55,y+7),(x+s*37,y+8)],ink)
        d.rectangle((x-22,y+29,x+22,y+70),ink)
        d.rounded_rectangle((x-80,y+58,x+80,620),47,fill=ink)
        if x<100:
            d.line([(x+55,y+98),(x+92,y+146),(x+119,y+19)],ink,width=28,joint="curve")
            d.line([(x+119,y+32),(x+119,y-25)],ink,width=8)
            d.polygon([(x+114,y-19),(x+124,y-19),(x+142,y-77),(x+97,y-77)],ink)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(6)),float)/255
    return a*rng.normal(.97,.035,(500,400,1))*(.93+.07*np.sin(.14*np.arange(400)))[None,:,None]


def lot(scope):
    """Warm stucco, shaded blue-green arcades, gold lettering and cobbles."""
    for i in range(3):
        scope.map("party"+str(i),curtain(413+i))
    m = Mesh()
    rng = np.random.default_rng(3737)
    name = Image.new("RGB", (512,78), "#163e54")
    d = ImageDraw.Draw(name)
    d.rectangle((4,4,507,73),outline="#e4b87b",width=2)
    d.text((256,38),"SPECIAL AGENTS",font=ImageFont.load_default(size=44),
           fill="#ffe8b8",anchor="mm")
    scope.map("agency",np.asarray(name)/255)
    blocks = Image.new("RGB",(384,384),"#544542")
    d = ImageDraw.Draw(blocks)
    for row in range(24):
        for j in range(-1,12):
            x,y = 32*j+16*(row%2),16*row
            base = (np.array([131,118,112])+rng.normal(0,11)).astype(int)
            d.rounded_rectangle((x,y,x+31,y+15),3,tuple(base),outline=tuple(base-22))
            d.line((x+3,y+1,x+28,y+1),fill=tuple(base+19))
    scope.map("paving",np.asarray(blocks)/255*rng.normal(1,.08,(384,384,1)))
    m.quad([[-16,0,15],[16,0,15],[16,0,-15],[-16,0,-15]],"ffffff","paving",(8,8),spec=30)
    for x in (-4.47,-1.5,1.83,4.8):
        m.box([x,.002,0],[.082,.004,5.44],"e4cb9e","plaster",2,30)
        m.box([x-.37,.002,2.7],[.78,.005,.073],"e4cb9e","plaster",2,30)

    def block(x,y,z,w,h,depth,color,tex="plaster"):
        m.box([x,y,z],[w,h,depth],color,tex,1.3,31)

    def facade(agency,wall,trim):
        block(0,5,-.22,7.92,10,.43,wall)
        block(0,.09,.475,7.92,.18,1,"bea78c")
        for x in [-3.79,3.79]:
            block(x,5,.046,.28,10,.16,"e3be94")
        for y in [.34,3.23,6.43,9.61]:
            block(0,y,.12,7.93,.19,.28,"f4d3aa")
            block(0,y-.13,.058,7.93,.081,.136,"a7765a")
        for x in [-2.8,-1.4,0,1.4,2.8]:
            block(x,1.43,.043,1.39,2.35,.1,"38464b")
            if agency:
                m.quad([[x-.636,.716,.115],[x+.636,.716,.115],[x+.636,2.54,.115],[x-.636,2.54,.115]],
                       "ffffff","party"+str(round(x/1.4)%3),spec=35)
            else:
                block(x,1.81,.098,1.23,1.01,.025,"626063")
            block(x-.651,1.42,.123,.11,2.42,.19,trim)
            block(x,2.154,.104,1.4,.064,.09,trim)
            block(x,.464,.117,1.39,.48,.14,trim)
            if x==0:
                for sign in (-1,1):
                    block(.125*sign,1.24,.165,.039,.42,.08,"dea76a","metal")
            elif not agency:
                for slat in range(7):
                    block(x,2.39-.079*slat,.134,1.23,.047,.045,"ab8868")
        block(0,2.859,.135,7.53,.664,.295,trim)
        if agency:
            m.quad([[-2.08,2.54,.29],[2.08,2.54,.29],[2.08,3.176,.29],[-2.08,3.176,.29]],
                   "ffffff","agency",spec=32)
        for y in (4.81,8.04):
            for x in (-2.54,0,2.54):
                block(x,y,.04,1.5,2.29,.1,"e9c294")
                lit = (x==0 or agency) if y<6 else x>0
                m.box([x,y,.11],[1.18,2.03,.058],"ffb478" if lit else "3a4247","grain",2,35 if lit else 31)
                for level in (-.73,0,.7):
                    block(x,y+level,.155,1.19,.052,.059,"a27353")
                block(x,y,.158,.059,2.03,.059,"553931")
                block(x,y-1.12,.198,1.79,.119,.48,"dead83")
                for side in (-1,1):
                    block(x+side*.901,y,.135,.54,2.08,.071,trim,"rib")
                if x or y<6:
                    block(x,y-.41,.45,1.68,.061,.07,"352d2c","metal")
                    for i in range(-5,6):
                        block(x+i*.16,y-.755,.444,.026,.69,.032,"372b28","metal")
                if (x>0) == (y<6):
                    block(x,y-.907,.45,.83,.202,.18,"934635")
                    for j in range(-2,3):
                        m.ball([x+.14*j,y-.766,.494],[.155,.129,.13],"526137",sides=6,spec=31)
                        m.ball([x+.15*j,y-.675,.569],.076,"d23f29",sides=5,spec=31)
    for wall, heading in [([-4.55,0,-5.56],0),([6.4,0,0],-90),([-7.8,0,0],90)]:
        with m.at(wall,ry(heading)):
            for j in (-1,0,1):
                with m.at([7.92*j,0,0]):
                    facade(heading==0 and j==0, ("deb091","dba276","bf7962")[j],
                           ("163e54","385456","633340")[j])
    with m.at(LOCK):
        m.tube([[-.15,0,0],[0,0,0]],.019,"cfbb9d","metal",12,spec=33)
        m.tube([[.001,0,0],[.003,0,0]],.014,"524752","metal",12,spec=33)
        m.box([.004,0,0],[.002,.017,.005],"201422",spec=33)
    return m.pack()


