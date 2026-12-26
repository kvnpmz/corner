"""Inserts painted at the physical dimensions of the props."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import blocking as b
from model import A, rx, ry, rz
from directions import when


def font(size):
    return ImageFont.truetype("engine/fonts/Inter-Bold.ttf",size)


def dial(minute):
    im = Image.new("RGB",(640,200),"#100e1c")
    if minute:
        d = ImageDraw.Draw(im)
        amber = "#ffb557"
        d.text((320,90),f"12:0{minute}",fill=amber,font=font(164),anchor="mm")
        for i in range(26):
            x = 48 + 21*i
            d.rectangle((x,172,x+11,182),fill=amber if i%13 < 4 else "#563032")
        glow = im.filter(ImageFilter.GaussianBlur(14))
        im = Image.blend(im,glow,.21)
    return im


def message(minute):
    im = Image.new("RGB",(680,1400),"#142139")
    d = ImageDraw.Draw(im)
    cream, gold = "#fff4dc", "#ffbd61"
    # Small pools of party light behind the notification.
    for x,y,r,color in [(71,1020,203,"#762b52"),(678,924,190,"#1c485e"),
                         (374,1340,313,"#96385a"),(638,1222,124,"#dc875a")]:
        d.ellipse((x-r,y-r,x+r,y+r),color)
    im = im.filter(ImageFilter.GaussianBlur(46))
    d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((510+12*i,59-6*i,516+12*i,65), fill=cream)
    d.rounded_rectangle((579,38,635,64),5,outline=cream,width=4)
    d.rectangle((585,44,620,58),fill=cream)
    d.rectangle((638,45,641,57),fill=cream)
    d.text((340,187),"JANUARY 1",font=font(48),fill=cream,anchor="mm")
    d.text((340,338),f"12:0{minute}",font=font(185),fill=gold,anchor="mm")
    d.rounded_rectangle((29,538,651,1007),52,fill=cream)
    d.ellipse((70,579,168,677),fill="#952955")
    d.text((119,627),"L",font=font(58),fill=cream,anchor="mm")
    d.text((194,626),"Linda",font=font(70),fill="#291a36",anchor="lm")
    d.text((601,628),"now",font=font(40),fill="#705369",anchor="rm")
    d.text((340,792),"$7,000.",font=font(143),fill="#88254a",anchor="mm")
    d.text((340,933),"Final offer.",font=font(74),fill="#291a36",anchor="mm")
    d.rounded_rectangle((228,1343,452,1353),5,fill=cream)
    return im


def textures(scope):
    for i in (0,4,5,6,7):
        scope.plain(f"clock{i}",dial(i))
    for i in (5,6):
        scope.plain(f"offer{i}",message(i))
    im = Image.new("RGB",(420,138),"#fff5d9")
    ImageDraw.Draw(im).text((210,68),"LOTION",font=font(99),fill="#114854",anchor="mm")
    scope.plain("label",im)


def radio(m,f):
    with m.at([0,.746,.4172]):
        w,h = .062,.0195
        m.quad([[w,-h,0],[-w,-h,0],[-w,h,0],[w,h,0]],"ffffff",f"clock{b.minute(f)}",spec=34)


def phone(m, blue):
    m.box([0,0,0], [.074,.154,.009], "102129","metal",6,33)
    m.box([0,0,.003], [.071,.151,.006], "296368" if blue else "893649","grain",6,33)
    m.box([0,0,.006], [.067,.145,.001], "327479" if blue else "a94947","grain",7,33)
    sign = 1 if blue else -1
    m.box([sign*.016,.054,.007], [.033,.034,.004],"163037","metal",3,33)
    for x,y in [(.024,.062),(.009,.046)]:
        for z,r,c in [(.009,.0074,"c1986a"),(.010,.0064,"131a24"),(.011,.0034,"324554")]:
            m.tube([(sign*x,y,z),(sign*x,y,z+.0011)],r,c,"metal",12,.6,33)
        m.ball((sign*x-.0015,y+.0015,.0122),.0012,"c4e8e4","grain",6,spec=33)
    m.ball((sign*.007,.063,.009),.003,"fff1bc","grain",8,spec=33)
    m.box([-sign*.037,.024,0],[.002,.022,.005],"cf9969","metal",5,33)



def handset(m, f):
    phone(m, True)
    # The face is on local -Z. From this side +X is frame left.
    def face(w, h, z, color, tex, material):
        m.quad([[w,-h,z],[-w,-h,z],[-w,h,z],[w,h,z]], color,tex,spec=material)
    face(.0367,.0767,-.0046,"488988","metal",33)
    face(.0361,.0761,-.0047,"0a1820","grain",33)
    face(.034,.070,-.0048,"ffffff",f"offer{min(6,b.minute(f))}",34)
    m.box([0,.0729,-.0048],[.016,.0012,.0002],"59616b","metal",8,33)
    m.tube([(.013,.0729,-.0048),(.013,.0729,-.005)],.0017,"354956","metal",10,.6,33)




def key(m,f):
    with m.at(*b.key(f)):
        m.box([-.036,0,0],[.061,.013,.004],"e4c987","metal",spec=33)
        m.box([.003,0,0],[.045,.038,.012],"19263c",spec=33)
        m.box([.001,0,.0065],[.026,.021,.002],"b4425c",spec=33)
        m.tube([[.03,.019*np.cos(t),.019*np.sin(t)] for t in np.linspace(0,2*np.pi,14)],
               .002,"f7de97","metal",spec=33)


def hat(m,p):
    with m.at(p["H"]+p["R"]["head"]@[-.009,.091,-.018],p["R"]["head"]@rz(8)):
        m.lathe([0,0,0],[(0,.087),(.195,.002)],"f9b535","grain",10,.1,36)
        for i,(y,r) in enumerate([(.002,.089),(.058,.063),(.126,.034)]):
            m.lathe([0,0,0],[(y,r),(y+.016,r-.007)],"af274b" if i else "fff29e","grain",10,.3,36)
        m.ball([0,.194,0],.019,"ffefd1",sides=6,spec=36)


def lotion(m,p):
    with m.at(*b.trophy(p)):
        # Flatten the broad face of the bottle for a single painted label.
        m.lathe([0,0,0],[(-.088,0),(-.088,.037,.027),(-.077,.043,.032),
                 (.046,.043,.032),(.059,.038,.03),(.072,.022),(.075,0)],
                 "fff8e4","grain",16,.65,33,power=.48)
        m.lathe([0,.071,0],[(0,.022),(.018,.022),(.022,.019),(.022,0)],"258481","grain",14,.44,33)
        m.lathe([0,.089,0],[(0,.0225),(.007,.022),(.008,0)],"ffc775","grain",14,.44,33)
        for lo in (-.002,.04):
            m.lathe([0,0,0],[(lo,.044,.033),(lo+.005,.044,.033)],"287275","grain",16,.5,33,power=.48)
        m.quad([[-.039,.004,.033],[.039,.004,.033],[.039,.039,.033],[-.039,.039,.033]],
               "ffffff","label",spec=34)
