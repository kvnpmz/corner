"""Seated beats keyed to trimmed dialogue. Angles in degrees, distances in metres."""
import numpy as np
import room
from characters.perform import ROOT, row
from motion import keys, pulse, ease
from model import A, ry

def camera(f, shot):
    k = shot["id"]
    t = ease(f,shot["start"],shot["end"])
    if k in ("table","button"):
        return A([-.05+.05*t,1.68,3.20-.055*t]), A([0,1.09,.16]), 40.
    s = 1 if k in ("price","cake") else -1
    # The singles cross the table from the same side of the eyeline.
    wide = k in ("cake","light")
    angle = {"ask":42,"price":45,"light":17,"cake":16,"pattern":44}[k]
    target = A([(-.333 if wide else -.219)*s,1.15 if wide else 1.253,.16])
    eye = target + ry(angle*s) @ A([0,.11 if wide else .062,(1.52 if wide else 1.57)-.047*t])
    return eye, target, 37.5 if wide else 29.

def performance(k, f, events, mouth):
    a,b,c,d,e = [q["start"] for q in events]
    z = events[-1]["end"]
    x = room.SEATS[k]
    s = 1 if k=="M" else -1
    # Pitch, yaw toward the other man, roll, brow, smile, gaze in head space.
    if k == "G":
        beats = [
            (0,16,19,1,0,.08,2,-15), (a-9,13,23,0,.14,.06,18,-4),
            (a+9,1,52,-3,.52,.10,23,2), (a+26,5,58,3,.19,.04,24,5),
            (b-18,-3,58,4,.8,.02,24,-2), (b+9,-2,60,2,.32,.03,24,-2),
            (c-7,2,54,1,.25,.38,25,2), (c+9,-8,28,-5,.62,.5,-7,12),
            (c+21,-7,26,-5,.65,.43,18,0), (d-4,2,56,-2,.3,.32,24,3),
            (d+17,1,57,-3,.17,.16,24,1), (d+25,6,51,-2,.05,.04,22,-19),
            (e-6,19,52,4,-.28,.02,18,-11), (e+12,17,54,4,-.07,.09,18,-13),
            (e+24,5,57,0,.36,.07,24,5), (z-4,0,58,-4,.53,.12,24,1),
            (z+27,-2,56,-3,.32,.39,24,-1)]
        blink = [a-4,b+16,c+18,d+24,e+15,z+19]
        lift = ease(f,c-5,c+9)-ease(f,c+14,c+32)
        lean = 6 + 3*pulse(f,e,21)-3*lift
    else:
        beats = [
            (0,13,16,-1,.04,.09,5,-13),(a+12,12,18,-2,-.05,.04,8,-13),
            (a+20,9,26,-1,-.12,.01,21,1),(a+37,5,54,3,-.26,.03,22,-12),
            (b-10,-6,58,2,.13,0,24,10),(b+3,-2,56,1,.34,.02,25,-2),
            (b+18,4,60,-4,.48,.12,24,5),(c+1,0,58,-3,.03,.06,24,0),
            (c+23,1,56,-1,-.23,.01,24,1),(d+3,5,45,1,.36,0,25,-6),
            (d+14,26,5,5,.01,0,-19,-21),(d+20,25,3,5,.04,.02,-18,-19),
            (d+34,-3,54,-6,.7,.02,25,-2),(e+3,-1,57,-4,.22,.04,24,0),
            (z-4,1,57,-2,-.18,.06,24,2),(z+5,6,44,0,-.23,.04,-6,-13),
            (z+21,27,1,6,.24,.02,-18,-22),(z+34,24,0,5,.31,.14,-17,-20)]
        blink = [a+22,b-13,c+11,d+9,d+25,e+17,z+9]
        lift = ease(f,d+2,d+20)-ease(f,e+4,e+26)
        lean = 7 + 2*pulse(f,a+32,17) - 4*lift
    pitch,yaw,roll,brow,smile,gx,gy = keys(f,beats)
    blink = max(ease(f,t-2,t)-ease(f,t,t+3) for t in blink)
    # Complete the look across the bench with the neck, leaving enough
    # of the iris inside the lid when the camera comes round for a single.
    across = ease(yaw, 28, 54)
    yaw += 10.5*across
    gy += across*(pitch*.28 - s*roll)
    if k == "G":
        # Follow Marv down to the flecks on the outside lapel.
        yaw += 8*pulse(f, e, 17)
    else:
        # Register the answer, then look back at the stain.
        gy -= 6*ease(f, z+6, z+19)
    turn = 8 + .18*yaw
    lean += .55*np.sin(f*.071+s)
    args = {}
    for side,sign in (("l",1),("r",-1)):
        up = lift if sign==-s else 0.
        args.update({side+"x":x+sign*(.182-.091*up),
                     side+"y":room.TOP+.039+(.166 if k=="M" else .146)*up,
                     side+"z":.408-.091*up,side+"open":.89*up,
                     side+"curl":.26-.21*up+.05*np.sin(f*.12)})
    return row(x=x,y=ROOT,bx=lean,by=s*turn,bz=1.7*s*lift,hips=7*s,
               pitch=pitch+.7*np.sin(f*.154),yaw=yaw*s,roll=roll,
               smile=smile,blink=blink,brow=brow,gazeX=gx*s*.89,gazeY=gy*.75,
               jaw=mouth[0],fric=mouth[1],round=mouth[2],wide=mouth[3],**args)
