"""The five places at the table. Local axes face the other diners."""
from math import sin, cos, radians
from directions import COLUMNS
from model import ry
import numpy as np

PLACES = {"M":(.335,-.75,0), "F":(-.335,-.75,0),
          "C":(-.335,.75,180), "D":(.335,.75,180), "G":(1.145,0,-90)}
CUFF = (1.52,1.057,-1.637)

def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]

def ease(f,a,b):
    x=max(0.,min(1.,(f-a)/(b-a)))
    return x*x*(3-2*x)

def curve(f,*keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            return x+(y-x)*ease(f,a,b)
    return keys[-1][1]

def camera(f,shot):
    u=ease(f,1447,1475)
    v=ease(f,1449,1484)
    eye=np.array([.08,1.286,.78]) + v*np.array([.805,-.09,-.45])
    aim=(1-u)*np.array([.315,1.18,-.537])+u*np.array(CUFF)
    return eye,aim,29-9.25*v

def base(k,f,events,speech):
    x,z,d=PLACES[k]
    i="MGCDF".index(k)
    breath=sin(f/(17.5+1.25*i)+i*3.5)
    r=dict.fromkeys(COLUMNS,0.)
    yaw={"M":-19, "C":-23, "F":0, "D":0, "G":-34}[k]
    r.update(x=x,y=.554,z=z,hips=d,seat=1,by=d,bx=2+.82*breath,
             yaw=d+yaw+.5*sin(.035*f+i),pitch=2+.82*breath,roll=.65*sin(f/25+i),
             smile=.02,brow=.02,lcurl=.32,rcurl=.32)
    if k=="C":
        turn=ease(f,106,121)
        r.update(yaw=d+3-27*turn,by=d-7*turn,bx=r["bx"]+5*(1-ease(f,23,56))+5*turn,
                 smile=1.06-1.65*ease(f,104,115),brow=.66-1.55*ease(f,108,118),
                 gazeX=-17*ease(f,101,105)+11*turn,
                 pitch=curve(f,(0,19),(18,13),(32,1),(105,0),(121,7),(148,3),(177,8),(201,4)),
                 gazeY=4*turn)
    if k=="F":
        r.update(smile=1.1-.68*ease(f,132,209),brow=.4,
                 pitch=curve(f,(43,25),(58,4),(71,14),(81,-2)),yaw=d+2+22*ease(f,206,256))
    if k=="D":
        r.update(smile=-.45,brow=-.95,yaw=d+11*sin((f-211)*.26)*(1-ease(f,235,256)))
    if k=="G":
        r.update(bx=7+breath,by=d-12,pitch=7+breath,yaw=d-32,gazeX=-9,gazeY=5,smile=-.36,brow=-.33)
    if k=="M":
        r.update(yaw=curve(f,(0,-12),(118,-43),(147,-24),(572,-23),(611,1),(678,-18),(860,-9),(931,35),
                        (1039,34),(1075,0),(1133,1),(1164,32),(1199,18),(1280,-16),(1358,-10),(1439,21)),
                 pitch=r["pitch"]+30*(ease(f,1048,1077)-ease(f,1125,1147)),
                 smile=.72*(1-ease(f,137,183))+.88*ease(f,1240,1313),brow=.38)
    for side,sign in [("l",1),("r",-1)]:
        xx=.214*sign
        yy=.819
        zz=.313
        if side=="r" and k in "MDG":
            lift={"D":1-ease(f,206,214),"G":1-ease(f,876,909),
                  "M":ease(f,1085,1114)-ease(f,1147,1205)}[k]
            xx=-.186+(.046 if k=='D' else -.018 if k=='G' else .081)*lift
            yy=.813+(.119 if k=='G' else .189)*lift
            zz=.3+.038*lift
            r["rcurl"]=.97
        if side=="l" and k=="C":
            reach=1-ease(f,22,45)
            zz+=reach*(.112+.133*ease(f,0,23))
            yy+=.026*reach
            xx-=.045*reach
        r[side+"x"],r[side+"y"],r[side+"z"]=np.array([x,0,z])+ry(d)@[xx,yy,zz]
    return list(r.values())
