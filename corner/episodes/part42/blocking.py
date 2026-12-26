"""Movement for Above and Beyond. World up is Y. The orchestra is to camera right."""
from math import cos, sin, tau
import numpy as np
from ensemble import hands, perform
from model import A, ry, norm
from motion import ease
from directions import when


def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]


BEAT = 30 * 60 / 118
FLOOR = {"G": A([.35, 0., -.52]), "M": A([-.43, 0., .44])}
FACING = 56


def brace(p, side):
    """Cupped palm over the patella. The fingers trail down the outside of the shin."""
    s = 1 if side == "L" else -1
    seat = ry(FACING)
    knee = p["P"]["lowerleg01." + side]
    return hands.touching(side, knee + seat @ [s*.034, .071, .043],
                          seat @ [s*.95, -.32, -.27], seat @ [s*.07, -.72, .75],
                          seat @ [-s*.34, -.73, -.68], "cup", "palm")


def dance(k, row, f):
    """Plant the shoes first. A sharp drop and a long recovery, with a half-time weight shift."""
    phase = tau * (f - when("moment.party")) / BEAT
    turn = ry(FACING)
    up = .5 - .50*cos(phase) + .062*sin(2*phase)
    sway = sin(phase/2 - .36)
    root = FLOOR[k] + turn @ [.033*sway, .63 + .174*up, -.257 - .031*cos(phase-.6)]
    c = dict(zip(perform.COLUMNS, row))
    glance = ease(f, "line.rhyme.end-14", "line.rhyme.end") if k == "M" else 0.
    c.update(x=root[0], y=root[1], z=root[2], hips=FACING, seat=0,
             by=FACING+2*sway, bx=46+18*up, bz=2*sway, pitch=9+3*sin(phase-.8),
             yaw=FACING - (12 if k == "M" else 3) - 26*glance, roll=0,
             gazeX=-12*glance, gazeY=4+4*glance, smile=-.22, brow=-.26)
    p = hands.body(c, f)
    feet = {side: (FLOOR[k] + turn @ [s*.224, perform.ANKLE, .021*s],
                   turn @ ry(s*21), turn @ ry(s*18)) for s, side in ((1,"L"), (-1,"R"))}
    hands.repose(p, ankles=feet)
    return hands.repose(p, {side: brace(p, side) for side in "LR"})


def host(p, f, last):
    """The left hand gives both signals. The right bears down on Gus's shoulder."""
    seat, root = p["seat"], p["origin"]
    left = hands.hang(p, 1)
    right = hands.hang(p, -1)
    if last:
        t = f - when("shot.proud.start")
        rise = ease(t, 2, 15)
        thumb = hands.spec(p["S"] + seat @ [.253, .073+.02*sin(t*.18)*rise, .34],
                           seat @ [.90,-.83,-.2], seat @ [-.80,.63,.12], seat @ [0,.04,-1], "fist")
        thumb["thumb"] = A([-42.,-9.,-4.])
        thumb["oppose"] = A(0.)
        left = hands.blend(left, (rise,thumb,[.065,0,.08]))
    else:
        t = f - when("moment.party")
        right = hands.touching("R", [-2.954, 1.522, .555], [-.84,-.47,-.88],
                               [.04,-.43,.95], [0,-1,-.45], "cup", "palm")
        point = hands.spec(root + [.73,.497,-.102], [.43,-.9,.15],
                           [1,-.06,-.15], [0,-.78,.33], "point")
        left = hands.blend(left, (ease(t, 5, 22),point,[.045,0,.137]))
        # Lift the moustache at the corners with the nod.
    p["proud"] = last
    return hands.repose(p, dict(L=left,R=right))


def car(f):
    from pink_coupe import Controls
    z = 2.36 * (1-min(f/46,1))**2
    doors = 64*ease(f, 44, 62)*(1-ease(f, 76, 85))
    return A([0., 0., z]), ry(180), Controls(travel=2.36-z, door_left=doors, door_right=doors)


def emerge(k, f):
    from pink_coupe import fittings
    pos, basis, controls = car(f)
    if f < 50:
        return fittings.ride(f, driver=k=="M", pos=pos, rot=basis, controls=controls)
    s = -1 if k == "M" else 1
    w = f - (3 if k == "G" else 0)
    slide, up = ease(w, 47, 64), ease(w, 57, 75)
    x = s*(.40 + .82*slide + .058*up)
    y = .384 + .576*up
    rot = 180-s*(75*slide - 49*ease(w, 64, 81))
    row = perform.row(x=x, y=y, z=.25+.21*slide, seat=1-up, hips=rot, by=rot,
                      yaw=rot+s*9, bx=24*(1-up), pitch=13*(1-up))
    p = hands.body(dict(zip(perform.COLUMNS,row)),f)
    arms = {}
    for side, sign in (("L",1),("R",-1)):
        arms[side] = hands.spec(p["origin"] + ry(rot) @ [sign*.26,-.132+.3*(1-up),.07+.19*(1-up)],
                           ry(rot) @ [sign,-1,-.41], ry(rot) @ [0,-1,.14], ry(rot) @ [-sign,0,0],"loose")
    return hands.repose(p,arms)


def wave(p, f):
    t = f - when("shot.heels.start")
    lift = ease(t,-7,12)
    wave = .32*sin(t*.49)
    right = hands.spec(p["S"] + [-.32+wave*.118,-.13+.31*lift,.21], [-1,-1,-.28],
                       [wave,1,.08],[0,0,1],"flat")
    left = hands.spec(p["S"] + [.274,-.31+.026*sin(t*.17),.235],[.84,-1,-.58],
                      [-.36,-.85,.2],[-1,0,0],"hold")
    return hands.repose(p,dict(R=right,L=left))
