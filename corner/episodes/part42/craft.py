"""Episode checks for Above and Beyond."""
from characters import don

CAST = {"D": don}
PRINCIPAL = {"warning":"D"}
HIDDEN = {"skyline":"Tracking up behind the coupe", "exit":"Looking at their backs as they stand",
          "tally":"Two level plates in Marv's hands", "dishes":"The pass from hand to hand",
          "open":"The invitation is Gus's palm"}
UNAUDITED = {"C":"Bare feet and dress hand built. Checked against the floor in this episode."}

# The car, dance break and wordless nod are louder. Measure each line against its own backing.
MIN_SEPARATION_DB = 5


def check_stems(events, stems):
    import numpy as np
    from directions import require
    bed = stems["music"] + stems["atmosphere"] + stems["foley"]
    for event in events:
        window = slice(event["startSample"],event["endSample"])
        gap = 20*np.log10(stems["dialogue"][window].std()/bed[window].std())
        require(gap > 9.5, event["id"], f"Dialogue just {gap:.1f} dB clear")
