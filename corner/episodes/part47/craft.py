"""Appointments on Fifth Street."""
from ensemble import men, women

men.SEED.setdefault("R", 4705)
CAST = {"R": women}
HIDDEN = {
    "fifty":"A waist-level insert of Marv pocketing the bill.",
    "trayback":"Hands only. The receptionist finishes her goodbye off camera.",
    "national":"Marv's view across the street. The two men are behind the camera."
}
PRINCIPAL={"regular":"R"}
MATCH=[17,46,53,70,279,322,438,570,1490,1567,1593]

def inputs():
    import marv_pistol
    return marv_pistol.inputs()
