"""The moving crew and the staircase they use."""
import numpy as np
from characters import detail
CAST = {k: detail for k in detail.CREW}
PRINCIPAL = {"landing":"G","hands":"M"}
HIDDEN = {"seized":"Close insert of the numbered tag on the couch arm.",
          "receipt":"Gus tips the box up to read the label on the lid."}

def floor(k, f, xyz):
    if k in CAST and f <= 120:
        from blocking import TREAD, RISE
        return np.ceil(-xyz[:,2]/TREAD)*RISE
    return 0.
