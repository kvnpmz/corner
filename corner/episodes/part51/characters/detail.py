"""The officer, alone on today's shift."""
from ensemble import men, marv, formal
from ensemble.men import build, pose, dress
men.SEED['O'] = 5172
DESIGN=dict(marv.DESIGN,maps=dict(marv.DESIGN["maps"],coat="Ofront",legs="Oweave"))

def paint(key):
    men.shared()
    men.wear(key,dict(formal.DUTY, cloth='253044',stripe='2c3948',collar='1a2030',shirt='232832'))
    return dict(eye=men.series_eye('D'),bind=dict(portrait='paint',cloth='Oweave',skin='flesh',key='Okey'))

def cast(key, materials):
    man=men.cut(key,materials,DESIGN,marv.CROWN,1)
    man.design.update(tie=None,crown=None)
    return man
