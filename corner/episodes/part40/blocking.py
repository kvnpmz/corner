"""Both performances are in the coupe's coordinate system, including gaze targets."""
from pink_coupe.cabin import HIP
from directions import when
from motion import ease


def base(actor, frame, events, speech):
    sign = 1 if actor == "M" else -1
    x, y, z = HIP
    return dict(x=sign*x, y=y, z=z, seat=1., bx=-13., lx=sign*x+.2, rx=sign*x-.2,
                ly=.74, ry=.74, lz=.13, rz=.13)
