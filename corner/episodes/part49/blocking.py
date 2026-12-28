"""One street axis, one screen axis. Keep the two decisions in the same frame."""
from directions import COLUMNS, when
from model import A
from motion import ease, pulse
import numpy as np

def inputs():
    return ["library/vehicles/pink_coupe/v1/"+name+".glsl" for name in ("actors","coupe")]

def distance(f):
    if f<36:
        return -3.86*max(0,1-f/36)**2
    return 1.15*(max(0,f-when("moment.launch"))/30)**2

def door(f):
    return 68*(ease(f,27,40)-ease(f,76,91)+ease(f,"shot.return.start-19","shot.return.start")-
               ease(f,"moment.launch-13","moment.launch-2"))

def camera(f,shot):
    if shot["id"]=="curb":
        u=ease(f,-10,46)
        return [-5.2,1.63,3.32],[.94,1.639,-1.07+1.19*u],57-6*u
    if shot["id"]=="away":
        d=distance(f)
        return [.51,1.425,5.62+.27*d],[.13+.041*d,.963,d],34
    # Track the driver's head as he rises out of the open car.
    u=emerge(f)
    return [2.84,1.48,-1.82],[.957+.54*u+.298*np.sin(np.pi*u),.918+.455*u,-.246],41

def emerge(f):
    if f<100:
        return ease(f,39,66)
    return 1-ease(f,"shot.return.start+2","moment.launch-13")

def base(k,f,events,speech):
    if k!="S":return
    bulk=when("moment.bulk")
    # Suspend the first rise just short of standing. Feet stay planted.
    t=f-bulk
    hesitate=ease(t,-14,1)-ease(t,4,10)
    return dict(y=-.094*hesitate,bx=9*hesitate,by=22*hesitate,
                bz=3.5*hesitate-4*pulse(t,19,5),pitch=-3*hesitate)

def portal(f):
    # Open to the street. The spring accelerates the door behind his heels.
    t=min(1,max(0,(f-72)/(when("moment.latch")-72)))
    return -72*(1-t*t*(2-t))
