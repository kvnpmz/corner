"""The second guest, with silver temples and a bristling moustache."""
from ensemble import men, women
from ensemble.men import pose, build

men.SEED.setdefault("D", 2805)
DESIGN = women.DESIGN
paint = women.paint
cast = women.cast

def dress(m, man, p):
    man.dress(m, p)
    with m.at(p["H"], p["R"]["head"]):
        for s in (-1, 1):
            m.tube([[0,-.052,.111],[s*.019,-.054,.106],[s*.035,-.064,.095]],
                   [.006,.010,.004],"54413a","flesh",7,.6,3)
