"""Everything here is in cues.json. TURN is when the door handle moves."""
import marv_pistol
from directions import COLUMNS

TURN = 1262
BUZZ, PEEL, PHONE = 236, 263, 351


def inputs():
    return ["episodes/part27/PROMPT.md"] + marv_pistol.inputs() + ["library/vehicles/pink_coupe/v1/"+name for name in
        ["actors.glsl","coupe.glsl","rig.json","maps.npz"]]
