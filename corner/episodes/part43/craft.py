"""Checks for this film's inserts and performances."""
from pink_coupe.cabin import FLOOR as FOOTWELL

HIDDEN = {"lock":"Marv's hand on the key", "light":"Marv's hand on the knob",
          "offer":"Linda's message in Marv's hand", "timeout":"The lock screen clock",
          "miss":"Only the radio clock"}
PRINCIPAL = {"party":"G","window":"M","sixty":"M"}


def floor(k, f, xyz):
    from directions import when
    return FOOTWELL if k=="M" and f>=when("moment.radio") else 0.


def repair(key, name, raw):
    """Gus gives three instructions. Retain a short rest after each of the first two."""
    import sound
    assert (key, name) == ("go", "shortbeats")
    return sound.shorten(sound.shorten(raw, 61, 83), 23, 39)
