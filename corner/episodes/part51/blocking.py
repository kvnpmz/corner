"""The sight line runs up to the siren on the right return wall.
Positions for the pistol and the keys are also used by the contact tests."""
import numpy as np
from model import A,rx,ry,rz
from motion import ease, mix
from directions import when, COLUMNS
import marv_pistol

SIREN=A([.54,2.24,.49])
GRIP=A([-.163,.055,.030])
WRIST=A([-.044,1.224,.428])
LAND=A([-.405,.768,.495])
TOP=.75
BANG=25
DOWN=63

def inputs():
    return marv_pistol.inputs()

def raise_arm(f):
    # Solve the sight line from the wrist, including the height and lateral
    # offset of the bore above the palm. The left hand follows the stock.
    up=ease(f,3,20)
    recoil=ease(f,BANG,BANG+2)-ease(f,BANG+2,BANG+9)
    lower=ease(f,36,DOWN)
    lay=ease(f,40,57)
    p=SIREN-WRIST
    bore=A(marv_pistol.MUZZLE)-GRIP
    # +Z in gun coordinates is to Marv's right
    a=np.degrees(np.arctan2(-p[2],p[0])+np.arcsin(bore[2]/np.linalg.norm(p[[0,2]])))
    elev=np.degrees(np.arctan2(p[1],(ry(a).T@p)[0])-np.arcsin(bore[1]/np.sqrt(p@p-bore[2]**2)))
    R=ry((a-39*(1-up))*(1-lay)-108*lay)@rz((elev-32*(1-up)+10*recoil)*(1-lay))@rx(-90*lay)
    wrist=mix([-.109,.969,.319],WRIST,up)-.043*recoil*R[:,0]
    wrist=mix(wrist,LAND+R@GRIP,lower)+A([-.097,.051,.056])*np.sin(lower*np.pi)
    return wrist-R@GRIP,R

def prop(name, f):
    if name=='pistol': return raise_arm(f)
    raise KeyError(name)
