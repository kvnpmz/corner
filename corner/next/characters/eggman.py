"""The egg man of Hard Boiled: a bald, placid stranger in a yolk-yellow jacket over a cream shirt.

He is built on the shared figure the way `ensemble.women` derives Claire and Nell: Gus's sculpt
and paintings, a `fit` that rounds the head into an egg, a head map with every hair painted out
and no hair cap at all.  His face has its own tag so the episode shader can give him his own
pale complexion.  He is local to this episode and never speaks.
"""

import numpy as np
from scipy.ndimage import gaussian_filter

from model import ease
from ensemble import gus, men, suit
from ensemble.men import build, dress, pose  # noqa: F401  (registry operations)

men.SEED.setdefault("E", 1805)

FACE = 31
YOLK = dict(
    suit.GUS,
    cloth="e0a21a",
    stripe="d99a16",
    pane=None,
    lapel=1.07,
    collar="c98d10",
    shirt="f1e4c6",
    wing="faf0d6",
    gold="f4ead0",
    button="7c5210",
    icing=False,
)
DESIGN = dict(head=gus.DESIGN["head"])


def egg(p, x, y, z, brow):
    """Round Gus's sculpt into an egg standing on its wide end: full cheeks under a tall smooth dome."""
    low = ease((-y + 0.012) / 0.075)
    high = ease((y - 0.035) / 0.085)
    back = ease((0.03 - z) / 0.09)
    # Full, soft cheeks and jowls. Keep the mouth and nose where the painting expects them.
    side = ease((np.abs(x) - 0.018) / 0.04)
    p[:, 0] *= 1 + 0.15 * low * side
    p[:, 2] += 0.006 * low * side * ease((z - 0.02) / 0.05)
    p[:, 1] -= 0.006 * ease((-y - 0.07) / 0.03) * (1 - ease((z - 0.07) / 0.03))
    # A taller, narrower crown that closes smoothly over the top and the back.
    p[:, 1] += 0.016 * high
    p[:, 0] *= 1 - 0.10 * high
    p[:, 2] *= 1 - 0.05 * high * back
    p[:, 1] += 0.002 * brow * np.exp(-(((x + 0.03) / 0.025) ** 2))


def headmap(rng):
    """Gus's head map with the hair, the hairline and the dark brows painted out to clean skin."""
    n = 500
    base = gus.headmap(rng).astype(float)
    pos = gus.chart(n)
    on = np.isfinite(pos[:, :, 0])
    near = gus.fill(np.nan_to_num(pos), on, 2.0)
    x, y, z = np.where(on[:, :, None], np.nan_to_num(pos), near).transpose(2, 0, 1)
    lum = base @ gus.LUMA
    forehead = on & (z > 40) & (y > 20) & (y < 50) & (np.abs(x) < 40)
    skin = np.median(lum[forehead])
    wide = gaussian_filter(on.astype(float), 2.0) > 0.02
    scalp = (y > 44) | ((z < 30) & (y > -30)) | ((np.abs(x) > 52) & (y > -20) & (z < 62))
    brows = (y > 2) & (y < 30) & (np.abs(x) < 66) & (z > 44)
    dark = wide & (lum < 0.86 * skin)
    gone = (dark & (scalp | brows)) | (wide & scalp & (y > 60))
    keep = on & ~dark & (y < 46) & (z > 30)
    flat = gus.fill(base, keep, 14.0)
    mottle = 1 + 0.05 * gaussian_filter(rng.standard_normal((n, n)), (3.0, 4.0)) / 0.06 * 0.06
    soft = np.clip(gaussian_filter(gone.astype(float), 3.0) * 2.0, 0, 1) * wide
    out = base * (1 - soft[:, :, None]) + flat * mottle[:, :, None] * soft[:, :, None]
    return gaussian_filter(out.astype("f"), (1.2, 1.2, 0))


def paint(key):
    import paint as series

    men.shared()
    painter = men.wear(key, YOLK)
    rng = np.random.default_rng(men.SEED[key] + 100)
    men.LIBRARY[key + "paint"] = gus.portrait(painter, amplitude=0.7)
    men.LIBRARY[key + "head"] = headmap(rng)
    men.PLAIN["eye" + key] = np.asarray(series.eyes(key).convert("RGB")).copy()
    return dict(
        eye="eye" + key,
        bind=dict(portrait=key + "paint", cloth=key + "weave", skin="flesh", key=key + "key"),
    )


def cast(key, materials):
    maps = dict(gus.DESIGN["maps"], head=key + "head", hair="flesh", coat=key + "front", legs=key + "weave")
    design = dict(
        gus.DESIGN,
        maps=maps,
        fit=egg,
        face=FACE,
        hand="e2a077",
        legs="5a463f",
        seat="503e38",
        shoes=["3a2a20", "3b2b21", "4b3626", "5f432c", "573d29", "4c3626", "3f2d22", "36271e"],
    )
    man = men.cut(key, materials, design, gus.CROWN, lean=-1.0)
    man.design.update(crown=None, tie=None)
    # Bald: the head mesh is his whole scalp, so the cap and the locks are never drawn.
    man.hair = lambda m, t: None
    return man
