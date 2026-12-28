"""For insert shots the audience follows hands or a screen rather than a face."""
from characters import dates
from pink_coupe.cabin import FLOOR as ROAD
CAST={"C":dates,"F":dates}
HIDDEN={"desk":"Seated in profile beyond the mouse and his raised shoes.","log":"Over his shoulder, only the paper and fingertip matter.",
        "mouse":"Marv's finger and mouse in extreme closeup.",
        "draw":"The gun and his eyes are in profile.",
        "size":"The scale of two men relative to the display.",
        "passenger":"We see the passenger from outside as she ducks into the car."}
def floor(k,f,xyz):
    return ROAD if (1480<=f<1550 or (k=="C" and 1433<=f<1480)) else 0.
