"""Marv in a midnight-blue tuxedo: the engine's duty suit with satin lapels, a red square and a black bow.

The wool and the linen cuff are matched to the forearm painted into the pistol take
(`library/props/marv_pistol`). In the same light the take's sleeve measured 1.22 times the duty
cloth with the same hue, and its cuff 1.16 times the series cuff, so both are lifted here.
"""

from model import A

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
    return {
        "eye": men.series_eye(key),
        "bind": {"portrait": "paint", "cloth": key + "weave", "skin": "flesh", "key": key + "key"},
    }


def cast(key, materials):
    man = formal.fit(men.cut(key, materials, DESIGN, CROWN, lean=1.0))
    man.design["cuffs"] = suit.cuffs(CUFF)
    return man


def earpiece(m, p):
    """Marv's earpiece, in his right ear, and its coiled lead down into the collar."""
    with m.at(p["H"], p["R"]["head"]):
        m.ball([-0.082, -0.02, -0.003], [0.01, 0.021, 0.015], "1b1b2b", "metal", 8, spec=42)
        m.ball([-0.091, -0.019, -0.002], [0.004, 0.012, 0.008], "b8b3a5", "metal", 6, spec=44)
        m.ball([-0.094, -0.016, 0.002], [0.003, 0.003, 0.003], "6beeff", "flat", 6, spec=52)
        m.tube(
            [
                [-0.082, -0.024, -0.006],
                [-0.086, -0.043, -0.021],
                [-0.077, -0.054, -0.057],
                [-0.049, -0.098, -0.084],
                [-0.045, -0.145, -0.097],
            ],
            0.0033,
            "302c35",
            "metal",
            5,
            spec=42,
        )


EAR = A([-0.0903, -0.015, 0.001])  # between the two finger pads on the receiver, head space
