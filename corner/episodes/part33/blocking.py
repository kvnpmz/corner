"""An ordinary kitchen with a very fast response time."""
import math
import marv_pistol
from directions import when

def inputs():
    return marv_pistol.inputs()+['library/vehicles/pink_coupe/v1/actors.glsl']

def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)

def crew(k,f):
    a=f-when('moment.off')-(9 if k=='A' else 14)
    b=f-when('moment.back')-(7 if k=='A' else 10)
    sit=smooth(a/21)-smooth(b/13)
    move=smooth((a+1)/13)-smooth(b/8)
    bend=smooth((a+5)/16)-smooth((a-12)/18)+smooth((b+4)/8)-smooth((b-6)/10)
    return sit,move,bend

def base(actor, frame, events, speech):
    if actor in ('A','B'):
        sit,move,bend=crew(actor,frame)
        return dict(y=-.406*sit,z=-.29*sit,seat=sit,bx=17*bend+2*sit,
                    pitch=7*bend-6*sit,roll=bend*(1.5 if actor=='B' else -2))
