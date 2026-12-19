"""Marv, in a midnight blue driving suit. His face, skeleton and eye maps come from the V6 study."""

from model import rx, rz
from ensemble import men
from ensemble.men import build, dress, pose  # noqa: F401  (registry operations)

KEY = "M"
DESIGN = dict(
    head="renzo.npz",
    rest=None,
    face=1,
    coat=17,
    ring=False,
    maps=dict(
        head="head", hair="locks", skin="flesh", band="cloth", coat="Mfront", legs="Mweave", shoes="elm"
    ),
    hair=None,
    hand="bb774b",
    band=dict(colour="d9ccb0", tile=(2.82, 0.57), tones=[0.70, 0.97, 1.04, 0.94, 0.84]),
    seat="c9c9c9",
    legs="ffffff",
    seat_tile=(3.0, 0.65),
    legs_tile=(2.0, 3.8),
    shoes=["060817", "0e0e14", "181617", "252128", "17181c", "12121a", "211c21", "121112"],
)
CROWN = dict(centre=(-3.0, 93.0, -6.0), tilt=rz(-9.0) @ rx(-7.0))


def paint(key):
    men.shared()
    from ensemble import formal

    men.wear(key, dict(formal.DUTY, shirt="fffaf1", wing="fffaf1"))
    return dict(
        eye=men.series_eye(key),
        bind=dict(portrait="paint", cloth=key + "weave", skin="flesh", key=key + "key"),
    )


def cast(key, materials):
    return men.cut(key, materials, DESIGN, CROWN, lean=1.0)
