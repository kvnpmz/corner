"""A foil seal on laid paper in a navy two-leaf citation folder."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from model import A, ry
from pink_coupe.cabin import pad
from riders import folder


def stationery():
    image = Image.new("RGB", (720, 980), "#ffeac0")
    d = ImageDraw.Draw(image)
    blue, gold, ink = "#182e50", "#c2893c", "#382944"
    def text(y, size, string, color=blue):
        font = ImageFont.truetype("library/cast/DejaVuSerif-Bold.ttf", size)
        d.text((360,y),string,anchor="mm",font=font,fill=color)

    for w, c, width in [(25, gold, 6), (38, ink, 2), (43,gold,2)]:
        d.rectangle([w,w,720-w,980-w], outline=c, width=width)
    for y in (61,919):
        d.line([63,y,657,y],gold,3)
        for x in (64,656):
            d.regular_polygon((x,y,12),4,45,gold)
    for s in (-1,1):
        x = 360 + s*48
        d.polygon([(360,207),(x,191),(x+43*s,319),(x+11*s,301),(x-9*s,328)], "#9d2432")
    d.regular_polygon((360,188,105),32,0,"#b97836")
    for r,c in [(97,"#ffda70"), (90,ink), (84,gold), (79,blue), (68,"#f4b842"), (62,"#fff0ab"), (58,blue)]:
        d.ellipse((360-r,188-r,360+r,188+r),c)
    for a in np.arange(24)*np.pi/12:
        d.ellipse((357+74*np.cos(a),185+74*np.sin(a),363+74*np.cos(a),191+74*np.sin(a)), "#ffed98")
    for off,c in [(4,"#90592c"),(0,"#ffd666")]:
        pts=[(360+np.sin(a)*r,188+off-np.cos(a)*r)
             for a,r in zip(np.arange(10)*np.pi/5,[54,24]*5)]
        d.polygon(pts,c)
        for i in range(0,10,2):
            d.polygon([(360,188),pts[i],pts[i+1]],"#fff3b4")
    text(367,39,"DISTINGUISHED")
    text(420,51,"SERVICE MEDAL")
    text(491,20,"A W A R D E D   T O",ink)
    text(548,55,"MARV")
    d.line([135,596,585,596],gold,4)
    rng = np.random.default_rng(40)
    for j in range(7):
        x, y = 94, 635+j*27
        while x < (550 if j<6 else 353):
            w = rng.integers(18,72)
            d.rectangle([x,y,x+w,y+7],fill="#76605b")
            x += w + 9
    d.line([400,897,625,897],ink,2)
    d.line([(388+i*4,875+12*np.sin(i*1.5)-i*.2-22*(i%14==3)) for i in range(56)],blue,4)
    return np.clip(np.asarray(image) * rng.normal(1,.041,(980,720,1)), 0,255).astype("uint8")


def citation(m, f):
    with m.at(*folder(f)):
        navy = "1c2b45"
        m.box([0,0,.003],[.224,.295,.006],navy,"cloth",8,56)
        m.box([0,0,-.001],[.205,.274,.002],"fce6be",spec=56)
        m.quad([[.102,-.136,-.0022],[-.102,-.136,-.0022],[-.102,.136,-.0022],[.102,.136,-.0022]],"ffffff","seal",spec=-31)
        with m.at([.112,0,0], ry(20)):
            m.box([.107,0,0],[.214,.295,.005],navy,"cloth",8,56)
            for x in (.011, .202):
                m.box([x,0,-.003],[.0016,.274,.001],"e8b051","metal",spec=57)
            for y in (-.137,.137):
                m.box([.107,y,-.003],[.19,.0016,.001],"e8b051","metal",spec=57)
            m.box([.107,-.085,-.006],[.198,.086,.006],"63243c","cloth",6,56)
            m.box([.107,-.043,-.01],[.20,.003,.002],"ddab62",spec=57)
        m.tube([[.11,-.146,0],[.11,.146,0]],.005,"b88542","metal",spec=57)


def console(m):
    m.box([0,.397,-.106],[.186,.316,.42],"392433","elm",spec=59)
    pad(m,[0,.544,-.114],[.207,.062,.434],"603739",piping=True)
    pad(m,[0,.56,-.114],[.205,.059,.444],"e7ba85",piping=True)
    m.box([0,.517,.11],[.064,.026,.012],"e0b579","metal",spec=48)
