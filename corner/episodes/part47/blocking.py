"""The trajectory of the tray, the returned item and Gus's register."""
import numpy as np
from ensemble.bones import slerp
from model import A, ry, rx, rz, mix
from motion import ease, keys

def prop(name, f):
    back=ease(f,56,72)
    tray=A([-.106-.061*back,1.152-.043*back,.184-.041*back])
    if name=='tray':
        return tray,ry(45)
    if name=='pistol':
        flat=ry(-133)@rx(-90)
        down=ry(-12)@rx(90)@ry(-90)
        # Anchor the turn to the grip throughout the lift.
        wrist=A([-.163,.055,.03])
        start=prop('tray',0)[0]+[0,.041,0]-flat@[0,.067,0]
        rot=slerp(flat,down,ease(f,55,65))
        finish=A([.133,.936,.067])
        hand=mix(start+flat@wrist,finish+down@wrist,ease(f,54,70))
        hand+=A([-.01,.185,0])*np.sin(np.pi*ease(f,53,70))
        hand[2]+=.219*np.sin(np.pi*ease(f,53,66))
        return hand-rot@wrist,rot
    if name=='doorframe':
        r=ry(-doorangle(f))
        return A([.382,1.16,2.614])+r@[-1.197,0,.145],r
    if name=='sheet':
        x,y,z,yaw,tilt,roll=keys(f,[
            (0,-.442,1.237,1.953,58,29,-5),
            (83,-.442,1.237,1.953,58,29,-5),
            (112,-.499,1.155,1.991,55,33,-4),
            (242,-.499,1.155,1.991,55,33,-4),
            (273,-.516,1.388,2.209,29,57,8),
            (304,-.516,1.388,2.209,29,57,8),
            (357,-.475,1.211,1.939,54,34,5),
            (479,-.475,1.211,1.939,54,34,5),
            (515,-.258,1.295,1.815,87,63,7),
            (545,-.431,1.315,1.944,53,29,2),
            (616,-.431,1.315,1.944,53,29,2),
            (667,-.477,1.221,1.963,54,34,6),
            (907,-.477,1.221,1.963,54,34,6),
            (934,-.452,1.276,1.933,55,29,2),
            (998,-.452,1.276,1.933,55,29,2),
            (1024,-.583,1.06,2.035,37,12,-33)])
        return A([x,y,z]),ry(yaw)@rx(tilt)@rz(roll)

def doorangle(f):
    return (24*ease(f,1463,1501)+22*ease(f,1513,1576))*(1-ease(f,1580,1593))
