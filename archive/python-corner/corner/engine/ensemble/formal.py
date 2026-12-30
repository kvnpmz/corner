"""Ivory dinner suit, silk bow tie and foundation materials."""

from model import ry, rz
from ensemble import suit

DINNER = dict(
    suit.MARV,
    cloth="efdcb7",
    stripe="efdbb7",
    lapel=0.135,
    collar="191827",
    shirt="fff4da",
    wing="fff4de",
    icing=False,
    gold="af1926",
)
DUTY = dict(
    suit.MARV,
    cloth="263953",
    stripe="293950",
    lapel=1.38,
    collar="16263c",
    shirt="cad5cc",
    wing="e7eee8",
    icing=False,
    gold="e4b575",
)


def bow(m, p):
    with m.at(p["S"] + p["C"] @ [-0.004, 0.012, 0.16], p["C"] @ rz(-8)):
        for s in (-1, 1):
            with m.at([s * 0.039, 0, -0.006], ry(15 * s)):
                m.ball([0, 0, 0], [0.037, 0.031, 0.013], "15131d", "cloth", 8, 0.37, 8)
                for k in (-1, 1):
                    m.tube(
                        [[-0.028 * s, 0.003 * k, 0.01], [0.018 * s, k * 0.016, 0.011]],
                        0.003,
                        "353342",
                        "cloth",
                        5,
                        0.2,
                        8,
                    )
        m.ball([0, 0, 0.006], [0.019, 0.02, 0.016], "201c23", "cloth", 8, 0.4, 8)


def fit(man):
    dinner = man.key == "M"
    man.design.update(crown=None, tie=bow if dinner else None)
    if dinner:
        man.design["band"] = dict(man.design["band"], colour="fff4de")
    return man
