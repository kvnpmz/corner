"""Where everything stands in Hard Boiled. Metres and degrees.

Three places share one street. `street.py` is in road coordinates: the asphalt at y = 0, +Z the
way the traffic runs, the near kerb on the -X side at x = KERB_X.

    bus    the bus's own frame, cabin floor at y = 0 (see bus.py)
    curb   the pavement at y = 0, the road KERB below it, the bus standing at the kerb
    car    the coupe's own frame, the road at y = 0
"""

import numpy as np
from model import A, ry

import bus

KERB = 0.15  # pavement above the road
KERB_X = -4.0  # the kerb face
PAVEMENT = -9.0  # back edge of the pavement
BUS_X = KERB_X + 0.08 + bus.SKIN  # the bus's centre line when it stands at the kerb
LANE_X = 0.0  # the coupe's lane when it drives

# The bus. Marv has the window, Gus the aisle, the stranger the aisle seat across from Gus.
SEAT_Y = 0.554  # pelvis height on a 0.45 m cushion
SEAT_Z = -0.012  # pelvis behind the row's own origin
SEATS = {"M": bus.WINDOW_SEAT, "G": bus.AISLE_SEAT, "E": -bus.AISLE_SEAT}
BUS_SUN = A([0.86, 0.36, 0.36]) / np.linalg.norm([0.86, 0.36, 0.36])
BUS_ROAD = A([-BUS_X, -bus.FLOOR, 0.0])  # the road's origin in the bus's frame

# The curb. Everything here is in pavement coordinates.
CURB_SUN = A([-0.25, 0.42, 0.87]) / np.linalg.norm([-0.25, 0.42, 0.87])
CURB_ROAD = A([0.0, -KERB, 0.0])  # the road's origin
CURB_SHIFT = 78.0  # which stretch of the street the bus stopped on (no lamp post by the doors)
BUS_AT = A([BUS_X, bus.FLOOR - KERB, 0.0])  # the bus's origin
DOOR_Z = sum(bus.DOOR) / 2
STAND = {  # pelvis x, z and heading (degrees about Y, 0 faces +Z, +90 faces +X)
    "M": (-6.6, 1.05, 90.0),
    "G": (-6.75, 1.79, 90.0),
    "E": (-4.92, DOOR_Z, -90.0),
}
STEP_FROM = (BUS_X - 0.88, bus.FLOOR - KERB, DOOR_Z)  # the stranger in the doorway, on the bus floor
STAND_Y = 0.976  # standing pelvis height
COUPE_AT = A([KERB_X + 0.27 + 1.08, -KERB, bus.NOSE + 2.5 + 2.33])  # parked ahead of the bus, nose away
POLE = A([-4.42, 0.0, COUPE_AT[2] - 1.4])  # the bus stop pole, on the pavement beside the parked coupe
WAIT = (-7.55, 2.7, 160.0)  # where the stranger has wandered to by the time the coupe leaves, his back to the sun

# The coupe. Marv drives on the left.
CAR_SEATS = {"M": 0.37, "G": -0.37}
CAR_SPEED = 11.5  # metres a second, a city street


def facing(heading):
    return ry(heading)


def at_curb(point):
    """A point in the bus's frame, as the curb sees it."""
    return A(point, dtype=float) + BUS_AT
