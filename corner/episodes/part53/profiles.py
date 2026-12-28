"""The screens share a single portrait sitting and the same ad clock."""
import numpy as np
from PIL import Image,ImageDraw
from model import Mesh,A
from ensemble import studio,perform
from characters import dates
import play,lettering

def portrait(key):
    red=key=="C"
    row=perform.row(y=.96,seat=0,by=-11 if red else 14,yaw=-5 if red else 8,roll=10 if red else -5,
                    smile=.49,brow=.2,gazeX=.16 if red else -.21,rx=-.26,ry=.92,lx=.26,ly=.92)
    p=dates.pose(row,0)
    mesh=Mesh()
    man=play.cast[key]
    dates.build(mesh,man,p)
    dates.dress(mesh,man,p)
    layer=dict(mesh=mesh.pack(),bind=man.bind,uniforms=dict(cabin=2,artist=2 if red else 3,anchor=p["S"],speech=0.))
    common,_=studio.lit("day")
    common.update(studio.shades([]),time=0.,carAt=(0,0,0,0),carTurn=(0,1))
    aim=p["H"]+[0,-.029,0]
    frame=play.scope.render([layer],(aim+[0,.019,1.13],aim,37),common,clear=(1.,.76,.52) if red else (.68,.91,1.))
    y,x=frame.shape[:2]
    return Image.fromarray(frame[(y-x)//2:(y-x)//2+x]).resize((446,446),Image.Resampling.LANCZOS)

def heart(d,x,y,r,color):
    t=np.arange(70)*np.pi/35
    u,v=np.sin(t)**3,(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/16
    d.polygon(list(zip(x+r*u,y-r*v)),fill=color)

def popup(k,photo):
    blue=k=="F"
    page=lettering.Page(1200,900,"b61155")
    d=page.draw
    cream="#fff2ca"
    plum="#490f37"
    d.rectangle([8,8,1191,891],fill="#ec417c",outline="#ffabb0",width=8)
    for i in range(22):
        a=i*2*np.pi/22
        d.polygon([(300,325)]+[(300+1800*np.cos(t),325+1800*np.sin(t)) for t in [a,a+.129]],"#da2767")
    d.rectangle((0,0,1200,96),plum)
    heart(d,65,44,34,"#ff6292")
    page.fit("HOT SINGLES IN YOUR AREA",(128,13,1062,82),cream)
    d.rectangle((1105,5,1194,91),"#ff688b")
    for s in (-1,1):d.line((1123,48-25*s,1175,48+25*s),plum,13)
    for x,y,r in [(60,165,24),(485,192,41),(505,485,21),(1135,217,20),(71,487,15),(1099,523,41)]:
        heart(d,x,y,r,"#ffb0bb")
    d.ellipse((52,115,528,591),fill=plum)
    d.ellipse((52,104,528,580),fill=cream)
    mask=Image.new("L",photo.size)
    ImageDraw.Draw(mask).ellipse((0,0,445,445),fill=255)
    page.image.paste(photo,(67,119),mask)
    page.fit("OLGA" if blue else "SVETLANA",(548,156,1144,263),plum,serif=True)
    page.fit("OLGA" if blue else "SVETLANA",(548,149,1144,256),cream,serif=True)
    if k!="H":
        num="2" if blue else k
        page.fit(num,(557,295,795,545),plum)
        page.fit(num,(557,284,795,534),"#fff467")
        page.fit("MILE" if num=="1" else "MILES",(811,295,1138,400),cream)
        page.fit("AWAY",(811,427,1138,532),cream)
    else:
        page.fit("IS HERE!",(541,292,1150,534),"#fff467")
    d.rounded_rectangle((56,607,1144,861),48,plum)
    d.rounded_rectangle((56,593,1144,846),48,cream)
    if blue:
        page.fit("ENTER YOUR PASSWORD",(145,615,1055,685),plum)
        d.rounded_rectangle((118,708,1082,826),29,"#ffffff",plum,7)
    else:
        heart(d,210,704,75,"#ed235c")
        heart(d,990,704,75,"#ed235c")
        page.fit("MEET NOW",(316,650,884,794),plum)
    return page.grain(53,.023)

def maps():
    a=portrait("C")
    return {"ad"+k:popup(k,portrait("F") if k=="F" else a) for k in "4321HF"}
