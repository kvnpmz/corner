"""Bob. Broad cheeks, a side part and amber centres to olive irises."""
import numpy as np

import paint as eyes
from ensemble import gus, men
from ensemble.men import pose, build, dress

KEY = "B"
men.SEED[KEY] = 2703
HAIR = dict(gus.HAIR, rings=[
    (87, 59, 103, 0), (86, 76, 99, -2), (78, 94, 89, -6),
    (57, 115, 68, -9), (24, 126, 35, -9), (0, 128, 0, -9)],
    locks=[
        ([(49, 73, 81), (22, 89, 93), (-19, 88, 95), (-55, 75, 75), (-75, 49, 44)], [4, 15, 17, 14, 3]),
        ([(49, 78, 74), (16, 107, 78), (-21, 109, 75), (-67, 89, 48), (-83, 60, 19)], [3, 14, 15, 9, 3]),
        ([(48, 96, 55), (7, 125, 47), (-35, 120, 48), (-76, 87, 19)], [3, 10, 12, 3]),
        ([(51, 74, 79), (68, 74, 60), (80, 65, 28), (85, 47, -4)], [4, 12, 11, 3]),
    ] + [([(s*79, 20, 30), (s*83, 44, 9), (s*83, 53, -16), (s*65, 43, -61)],
           [5, 9, 8, 2]) for s in [-1, 1]], breeze=.03, sweep=None)
DESIGN = dict(gus.DESIGN, hair=HAIR, hand="bb774b",
              maps=dict(gus.DESIGN["maps"], head="Bhead", hair="Blocks", coat="Bfront", legs="Bweave"))


def paint(key):
    eyes.IRIS[key] = [157, 156, 68]
    result = gus.paint(key)
    men.LIBRARY["Blocks"] *= [1.23, 1.27, 1.34]
    image = men.PLAIN["eyeB"]
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    gold = (r >= .193) & (r < .26) & (image[:, :, 0] < 240)
    image[gold] = np.minimum(255, image[gold] * [1.31, .83, .68])
    return result


def cast(key, materials):
    man = men.cut(key, materials, DESIGN, gus.CROWN, -1.)
    face = man.d["base"].copy()
    x, y, z = face.copy().T
    face[:, 0] += .009*np.sign(x)*np.exp(-((y+.068)/.036)**2-((abs(x)-.051)/.029)**2)
    face[:, 2] -= .007*np.exp(-((y+.033)/.028)**2-(x/.016)**2)*np.clip(z*15, 0, 1)
    man.d["base"] = face
    return man
