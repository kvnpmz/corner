"""What Marv and Gus share as registered characters: the map library and the operations.

Each man is a `figure.Figure` with his own design.  `paint` paints his maps into the library
below, `cast` cuts his figure and fits his crown, and `pose`, `build` and `dress` hand a row to
the seated performance and the pose to the figure.  A batch is a `model.Mesh`.

The eyes are the series eyes: `paint.eyes(id)` of the live engine, the texture Part 14 drew,
stored as it comes with no processing at all.
"""

import numpy as np

import art
from characters import figure, maps, perform, suit

LIBRARY = {}    # name -> processed float map, for `look.Look.map`
PLAIN = {}      # name -> eight-bit image stored as painted, for `look.Look.plain`
SAMPLERS = ("key",)
SEED = dict(M=1501, G=1502)


def shared():
    if "tie" not in LIBRARY:
        LIBRARY.update(maps.study())
        paint = art.Painter(1500)
        LIBRARY["tie"] = suit.tie(paint)
        LIBRARY["paper"] = suit.paper(paint)


def series_eye(key):
    """The Part 14 eye of this character, texel for texel."""
    import paint as legacy

    name = "eye" + key
    PLAIN[name] = np.asarray(legacy.eyes(key).convert("RGB")).copy()
    return name


def wear(key, look):
    """Paint one suit; returns the painter so the character can go on with it."""
    paint = art.Painter(SEED[key])
    rng = np.random.default_rng(SEED[key])
    LIBRARY[key + "weave"] = suit.weave(look, paint)
    LIBRARY[key + "front"], LIBRARY[key + "key"] = suit.front(look, paint, rng)
    return paint


def cut(key, materials, design, crown, lean):
    man = figure.Figure(dict(design, eyes=suit.eyeball(materials["eye"])))
    # Cover the occiput between the swept locks. The original cap cut through
    # the skull behind both ears, only visible from behind the table.
    original = man.style.get("sweep")
    def fit_back(p, a):
        if original:
            p = original(p, a)
        back = np.clip(-np.cos(a)*2.,0.,1.)
        amount = np.array([0, 6, 14, 13, 8, 2, 0, 0])[:,None] * back
        p[:,:,0] += amount*np.sin(a)
        p[:,:,2] += amount*np.cos(a)
        return p
    man.style = dict(man.style, sweep=fit_back)
    man.key = key
    man.materials = materials
    man.bind = materials["bind"]
    man.crown = suit.Crown(man, **crown)
    man.tie = suit.Tie(lean)
    man.design.update(tie=man.tie.draw, crown=man.crown.draw, cuffs=suit.cuffs())
    return man


def pose(row, frame):
    return perform.pose(row, frame)


def build(batch, man, p):
    man.build(batch, p)


def dress(batch, man, p):
    man.dress(batch, p)


def upload(scope):
    """Send every painted map to a `look.Look`."""
    scope.maps(LIBRARY)
    for name, image in PLAIN.items():
        scope.plain(name, image)
