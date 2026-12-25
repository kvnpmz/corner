"""A closed manila file, a worn bifold and a single bank card."""
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from model import A,Mesh,ry,rz,rx
import blocking as b


def textures(scope):
    rng=np.random.default_rng(30)
    def font(size,face="Sans-Bold"):
        return ImageFont.truetype("/usr/share/fonts/TTF/DejaVu"+face+".ttf",size)
    def paint(name,im,sigma):
        pixels=np.asarray(im).astype("f")/255.
        noise=rng.normal(0,sigma,(*pixels.shape[:2],1))
        scope.map(name,np.clip(pixels+noise,.001,1.).astype("f"))
    im=Image.new("RGB",(1040,772),"#e9bc72")
    d=ImageDraw.Draw(im)
    brown="#6f422a"
    for x in [26,31]:
        d.line((x,2,x,770),"#c59055",4)
    d.text((77,63),"FIELD OFFICE",font=font(39,"Serif-Bold"),fill=brown)
    d.text((79,119),"SPECIAL AGENTS    /    RECORDS",font=font(21),fill=brown)
    d.line((77,164,982,164),brown,3)
    d.text((970,75),"30   •   042",anchor="ra",fill=brown,font=font(34,"SansMono"))
    stamp=Image.new("RGBA",(930,201))
    ink="#a8170f"
    r=ImageDraw.Draw(stamp)
    r.rounded_rectangle((6,6,922,192),9,outline=ink,width=12)
    r.rectangle((25,25,903,173),outline=ink,width=3)
    r.text((465,94),"CLASSIFIED",font=font(120),fill=ink,anchor="mm")
    for _ in range(2190):
        x,y=rng.integers([0,0],[930,200])
        r.line((int(x),int(y),int(x+3),int(y)),(0,0,0,0),1)
    stamp=stamp.rotate(6,Image.Resampling.BICUBIC,expand=True)
    im.paste(stamp,((1040-stamp.width)//2,261),stamp)
    for j in range(74):
        x=75+j*4
        d.line([x,642,x,690],brown,int(rng.choice([1,2,3])))
    d.text((967,660),"INTERNAL USE",font=font(23),fill=brown,anchor="ra")
    paint("manila",im,.027)
    im=Image.new("RGB",(656,416),"#123653")
    d=ImageDraw.Draw(im)
    for j in range(16):
        d.arc([186-19*j,-383-14*j,1023+14*j,329+24*j],50,191,fill="#028484",width=7)
    d.text((40,22),"CREDIT",font=font(61),fill="#ffe7ac")
    d.ellipse((470,33,562,125),"#f4522e")
    d.ellipse((523,33,615,125),"#fbb536")
    d.rounded_rectangle((46,127,157,211),13,fill="#f3c674",outline="#714c21",width=4)
    for y in [154,181]:
        d.line((46,y,157,y),"#946225",3)
    d.rounded_rectangle((79,126,122,211),10,fill="#ffdd8a",outline="#9c703f",width=4)
    d.text((39,211),"••••  ••••  ••••  3030",font=font(44,"SansMono-Bold"),fill="#fcf0d5")
    d.text((38,283),"GUS",font=font(96),fill="#fff5cc")
    paint("credit",im,.023)
    im=Image.new("RGB",(500,346),"#4e241e")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((25,21,474,334),26,fill="#99603f",outline="#bc8357",width=5)
    d.rounded_rectangle((35,31,464,330),21,outline="#7a442d",width=3)
    for x in range(32,462,18):d.line((x,14,x+10,14),"#e1b788",3)
    paint("worn",im,.048)


def label(m,pos,w,h,tex):
    x,y,z=pos
    m.quad([[x-w,y-h,z],[x+w,y-h,z],[x+w,y+h,z],[x-w,y+h,z]],"ffffff",tex,spec=-58)


def file(m,f):
    at,rot=b.file_at(f)
    with m.at(at,rot):
        m.box([0,.0015,0],[.39,.003,.287],"b57942","grain",spec=-59)
        m.box([.119,.0015,-.151],[.127,.003,.022],"de9d59","grain",spec=-59)
        for y,c in [(.004,"f1dac0"),(.006,"b48857"),(.008,"fae0ae")]:
            m.box([0,y,0],[.381,.002,.275],c,"grain",spec=-59)
        m.box([0,.0104,0],[.39,.0032,.287],"cd944d","grain",spec=-59)
        with m.at([0,.0121,0],rx(-90)):
            label(m,[0,0,0],.195,.1435,"manila")
        # A bent paper fastener over the top edge.
        m.tube([[-.164,.0129,-.104],[-.164,.0129,-.15],[-.151,.0129,-.15],[-.151,.0129,-.082],
                [-.161,.0129,-.082],[-.161,.0129,-.136]],.0018,"c7a87a","metal",6,spec=-56)


def card(m,p):
    with m.at(*p["card"]):
        m.box([0,0,0],[.093,.059,.0013],"bfad86","metal",spec=-56)
        label(m,[0,0,.00072],.0465,.0295,"credit")


def wallet(m,p):
    with m.at(*p["wallet"]):
        for s in [-1,1]:
            with m.at([s*.004,0,0],ry(-s*14)):
                x=s*.057
                m.box([x,0,0],[.114,.123,.012],"51291e","elm",spec=-59)
                m.box([x,0,.006],[.107,.115,.003],"a4633c","grain",spec=-59)
                if s==1:
                    label(m,[x,.011,.008],.052,.042,"worn")
                    for side in [-1,1]:
                        m.box([x+side*.051,.011,.0094],[.006,.09,.004],"58201a","grain",spec=-59)
                    for j in range(2):
                        y=-.025-j*.018
                        m.box([x,y,.01+.003*j],[.105,.069-j*.036,.004],"61291f","elm",spec=-59)
                        m.box([x,.009-j*.036,.013+.003*j],[.104,.003,.002],"c68153","grain",spec=-59)
                        for a in range(15):
                            m.box([x-.047+.0066*a,.004-j*.036,.013+.003*j],[.0038,.0008,.001],"e8b076","grain",spec=-56)
                    m.box([x,.011,.0105],[.093,.0025,.006],"1c1419","grain",spec=-59)
                else:
                    m.box([x,.002,.01],[.098,.102,.005],"723728","elm",spec=-59)
                    m.box([x,.002,.013],[.082,.072,.003],"3a2120","grain",spec=-59)
                    m.box([x,.007,.017],[.064,.051,.004],"995922","metal",spec=-59)
                    m.ball([x,.005,.021],[.023,.022,.005],"eaba66","metal",10,spec=-56)
                    m.ball([x,.005,.025],[.014,.014,.003],"825d3e","metal",10,spec=-56)
        m.tube([[0,-.061,0],[0,.061,0]],.008,"381923","elm",8,spec=-59)
