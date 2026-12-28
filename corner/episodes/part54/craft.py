"""Exceptions name only inserts whose faces are deliberately out of frame."""
from characters import vesuvio
CAST = {k:vesuvio for k in "BEAD"}
HIDDEN = {
    "glass":"Fork at the rim of the glass.",
    "slide":"The phone travels alone.",
    "locked":"Insert on the bolt beside the guard's dark suit. His eyes are behind sunglasses.",
    "open":"Hand on the door bolt.",
    "basket":"Overhead of the last phone.",
    "send":"Push from above the far place setting.",
    "catch":"An open hand arrests the slide.",
    "risk":"Revolver and hand.",
    "free":"Same frame. Hand lifts.",
    "bundle":"Napkin changes hands.",
    "row":"Through the rear glass.",
    "rim":"Gus cleaning the rim.",
    "knob":"Radio close up.",
    "tail":"Car recedes down the street.",
}
def floor(k,f,xyz):
    return .203 if f>=1542 else 0.

def landmarks(k,f,p):
    import screening
    # The Don has Gus's sockets. The suits use Marv's.
    return screening.landmarks("G" if k in ("B","G") else "M",f,p)
