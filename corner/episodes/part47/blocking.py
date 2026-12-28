"""The trajectory of the tray, the returned item and Gus's register."""
import numpy as np
from ensemble.bones import slerp
from model import A, ry, rx, rz, mix
from directions import when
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
            (when('line.welcome.end-50'),-.475,1.211,1.939,54,34,5),
            (when('line.welcome.end-14'),-.258,1.295,1.815,87,63,7),
            (when('line.count.start+4'),-.431,1.315,1.944,53,29,2),
            (when('line.today.start-3'),-.431,1.315,1.944,53,29,2),
            (when('line.today.end-9'),-.477,1.221,1.963,54,34,6),
            (when('line.hands.start+22'),-.477,1.221,1.963,54,34,6),
            (when('line.hands.start+49'),-.452,1.276,1.933,55,29,2),
            (when('line.gooning.start+1'),-.452,1.276,1.933,55,29,2),
            (when('line.gooning.start+27'),-.583,1.06,2.035,37,12,-33)])
        return A([x,y,z]),ry(yaw)@rx(tilt)@rz(roll)

def doorangle(f):
    line=when('line.you.start')
    close=when('shot.exit.start')
    return (24*ease(f,line+21,line+59)+22*ease(f,line+71,close-4))*(1-ease(f,close,close+13))
