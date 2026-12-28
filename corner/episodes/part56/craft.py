"""Where only Gus's shoes, his hands or Marv's door are meant to be read."""
import blocking as b
from pink_coupe.cabin import FLOOR as CAR_FLOOR

HIDDEN=dict(echo="Phone and knob in profile as Gus turns his head.",
            bell="Both ends of the call in one profile.",busy="Watch the two ends of the call in profile.",
            paris="Side angle pairs Gus and the door.",orders="Wide view of both hands on the approach.",
            speaker="Follow the thumb and screen down into his pocket.",
            ride="Car pulls away into the street behind the windshield.",
            shoe="Only the shoe and the can precede Gus.",
            iron="Insert on the base of the can, just off the fabric.",
            count="Gus counts floorboards with his shoe.",
            draw="Profile of the draw under the pocket.",
            heel="Heel landing on the knot.",
            knock="Only the tin spout and the door are in focus.",
            man="Profile tilts off his face to the holster on the word gun.",
            back="Repeat the long step in the same frame.",
            drink="The spout and fern, through the curtain.",
            lift="Match the pot to the passenger seat.")
SILENCE=[("music","moment.off","moment.on"),("dialogue","line.home.end",None)]
MATCH=[620,621,854,985,995,1544,1693]

def floor(k,f,xyz):
    return CAR_FLOOR if f>=1724 else 0.
