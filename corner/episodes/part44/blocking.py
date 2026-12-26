"""Frame landmarks shared by the edit, Foley and animated props."""
import marv_pistol
from directions import when
from model import A, ry, rz
from motion import ease


def inputs():
    return marv_pistol.inputs()+["library/vehicles/pink_coupe/v1/"+n+".glsl" for n in ("actors","coupe")]


def distance(f):
    t=max(0,f-when("moment.leave"))/30
    return 1.42*t*t


def camera(frame,shot):
    travel=distance(frame)
    return A([.43,1.46,5.77+.32*travel]),A([0,.963,travel]),34


def pistol(f):
    t=f-when("moment.report")
    kick=ease(t,0,2)-ease(t,2,11)
    lift=ease(t,-30,-6)-ease(t,14,33)
    # In his own coordinate frame the muzzle points forward. When he
    # pivots back towards the door he lowers it, keeping both wrists close.
    import business
    p=business.pose("B",f)
    forward=p["R"]["root"]
    grip=p["P"]["root"]+forward@[.064,.191+.105*lift+.024*kick,.273+.148*lift-.046*kick]
    turn=forward@ry(-90)@rz(-67+30*lift+13*kick)
    return grip-turn@[-.163,.055,-.03],turn


def impact():
    # Solve the intersection with the inclined dirt surface.
    base,rot=pistol(when("moment.report"))
    start=base+rot@marv_pistol.MUZZLE
    ray=rot[:,0]
    normal=rz(27)[:,1]
    return start+ray*((A([3.35,-.066,1.2])-start)@normal+.855)/(ray@normal)
