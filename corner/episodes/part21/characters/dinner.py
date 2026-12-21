from ensemble import men, marv, formal, suit
from ensemble.men import build, dress, pose

KEY = 'M'
def paint(key):
    men.shared()
    men.wear(key, dict(formal.DUTY, cloth='2e4665',stripe='324662',shirt='fffaf1',
                       wing='fffaf1',lapel=.30,collar='0b0c13',gold='af1926',button='0a0b10'))
    return dict(eye=men.series_eye(key),bind=dict(portrait='paint',cloth='Mweave',skin='flesh',key='Mkey'))

def cast(key, materials):
    m=formal.fit(men.cut(key,materials,marv.DESIGN,marv.CROWN,1.0))
    m.design['cuffs']=suit.cuffs('fbebd5')
    return m
DESIGN=marv.DESIGN
