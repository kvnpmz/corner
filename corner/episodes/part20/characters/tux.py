"""Marv in a midnight-blue tuxedo: the engine's duty suit with satin lapels, a red square and a black bow.

The wool and the linen cuff are matched to the forearm painted into the pistol take
(`library/props/marv_pistol`). In the same light the take's sleeve measured 1.22 times the duty
cloth with the same hue, and its cuff 1.16 times the series cuff, so both are lifted here.
"""

from ensemble import formal, marv, men, suit
from ensemble.men import build, dress, pose  # noqa: F401  (registry operations)

KEY = "M"
DESIGN = marv.DESIGN
CROWN = marv.CROWN
# The lapel value scales the cloth colour, so a low value reads as black satin on midnight wool.
TUXEDO = dict(
    formal.DUTY,
    cloth="2e4665",
    stripe="324662",
    shirt="fffaf1",
    wing="fffaf1",
    lapel=0.30,
    collar="0b0c13",
    gold="af1926",
    button="0a0b10",
)
CUFF = "fbebd5"


def paint(key):
    men.shared()
    men.wear(key, TUXEDO)
    return dict(
        eye=men.series_eye(key),
        bind=dict(portrait="paint", cloth=key + "weave", skin="flesh", key=key + "key"),
    )


def cast(key, materials):
    man = formal.fit(men.cut(key, materials, DESIGN, CROWN, lean=1.0))
    man.design["cuffs"] = suit.cuffs(CUFF)
    return man
