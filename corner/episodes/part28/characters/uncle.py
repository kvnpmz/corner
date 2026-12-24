"""The second guest, with silver temples and a bristling moustache."""
from ensemble import men, women
from ensemble.men import pose, build

men.SEED.setdefault("D", 2805)
DESIGN = women.DESIGN
paint = women.paint
def cast(key,materials):
    actor=women.cast(key,materials)
    actor.design.update(band=dict(colour="323653",tile=(2.,.62)),hand="aa6647")
    return actor

def dress(m, man, p):
    man.dress(m, p)
    with m.at(p["H"], p["R"]["head"]):
        for s in (-1, 1):
            for i in range(3):
                m.tube([[s*.077,.063,-.032],[s*.085,.038,.007+i*.007],
                        [s*(.083-i*.002),-.016,.027+.004*i]],[.009,.007,.002],
                        ["78665d","51453d","a29683"][i],"flesh",6,.55,3)
            m.tube([[0,-.052,.111],[s*.019,-.054,.106],[s*.035,-.064,.095]],
                   [.006,.010,.004],"483129","flesh",7,.6,3)
            m.tube([[s*.004,-.051,.117],[s*.019,-.054,.115],[s*.032,-.063,.103]],
                   [.002,.0027,.001],"644f43","flesh",6,.6,3)
