"""Only the camera move that ends the film."""
import numpy as np
from directions import COLUMNS
from motion import ease

CUFF = (1.52, 1.009, -1.637)


def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]


def camera(f, shot):
    u, v = ease(f, 1504, 1538), ease(f, 1510, 1541)
    eye = np.array([.08, 1.286, .78]) + v*np.array([1.002, -.17, -.45])
    aim = (1-u)*np.array([.315, 1.142, -.537]) + u*np.array(CUFF)
    return eye, aim, 32-10.4*v
