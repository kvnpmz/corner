"""The painted maps of Part 15.

`study()` is the map library of the Afterrain V4 study, made by the engine's texture processing
in the study's own order from the study's own source paintings, so every map both men share
with the study's man is the study's map, texel for texel.  The two maps that belong to the
ferry (its porthole view and nameplate) are left out; the wash they would have drawn is still
drawn, which keeps the maps after them unchanged.
"""

from functools import lru_cache

import numpy as np

import art
from characters.bones import CAST

A = np.asarray


@lru_cache(maxsize=16)
def read(name):
    image = art.read(CAST / (name + ".png"))
    image.flags.writeable = False
    return image


def study():
    paint = art.Painter(1138)
    wash, size = paint.wash, art.size

    def mineral(s, n, amt):
        return paint.mineral(read(s), n, amt)

    co = read("oil")
    maps = {
        "grain": wash(64, l=0.074) * np.ones(3),
        "flesh": mineral("cotton_jersey", 56, 0.029),
        "metal": mineral("brushed_concrete", 96, 0.104),
        "elm": mineral("weathered_plank_siding", 144, 0.208),
        "cloth": mineral("cotton_jersey", 88, 0.069),
        "rib": mineral("cotton_jersey", 64, 0.069) * (1 + 0.18 * np.cos(np.arange(64) * np.pi * 0.5))[None, :, None],
        "flat": np.ones((2, 2, 3)),
        "sleeve": size(co[633:1248, 634:1249], 65) * wash(65, l=0.086),
        "shell": size(co[627:1254, :627], 101) * wash(101, l=0.084),
        "locks": size(co[:619, 632:1249], 66) * wash(66, l=0.13),
        "head": size(read("base"), 500),
        "twill": read("twill"),
        "paint": size(co[:627, :627], 122) * wash(122, l=0.047),
    }
    # The ferry's nameplate, rope and lamp drew from the same generator here.
    wash(246, l=0.05)
    wash(246, l=0.05)
    wash(40, 32, l=0.12)
    wash(40, l=0.058)
    maps["panel"] = mineral("weathered_plank_siding", 112, 0.076)
    maps["plaster"] = mineral("white_stucco", 162, 0.039)
    return maps
