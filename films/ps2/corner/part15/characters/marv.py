"""Marv: the rigged man of the Afterrain V4 study, as the study painted and built him.

Head, face paint, hair, skin, hands and skeleton are the study's own and are not touched here.
What is his from the series: the red eyes with his iris, the petrol pinstripe suit with the
dried icing, the "NO PLANS TODAY" tie and the gold paper crown.  No ring.
"""

from model import rx, rz
from characters import men, suit
from characters.men import build, dress, pose  # noqa: F401  (registry operations)

KEY = "M"
DESIGN = dict(
    head="renzo.npz", rest=None, face=1, coat=17, ring=False,
    maps=dict(head="head", hair="locks", skin="flesh", band="cloth", coat="Mfront", legs="Mweave", shoes="elm"),
    hair=None, hand="bb774b",
    band=dict(colour="d9ccb0", tile=(2.82, 0.57), tones=[0.70, 0.97, 1.04, 0.94, 0.84]),
    seat="c9c9c9", legs="ffffff", seat_tile=(3.0, 0.65), legs_tile=(2.0, 3.8),
    shoes=["16130f", "17130f", "2b1d16", "4f3020", "44291c", "3a231a", "2b1b17", "241612"],
)
CROWN = dict(centre=(-3.0, 93.0, -6.0), tilt=rz(-9.0) @ rx(-7.0))


def paint(key):
    men.shared()
    men.wear(key, suit.MARV)
    return dict(eye=men.series_eye(key), bind=dict(portrait="paint", cloth=key + "weave", skin="flesh", key=key + "key"))


def cast(key, materials):
    return men.cut(key, materials, DESIGN, CROWN, lean=1.0)
