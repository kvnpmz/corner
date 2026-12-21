"""Two men outside the hotel."""
from ensemble import men, marv, formal
from ensemble.men import build, dress, pose
men.SEED.update(B=2105,P=2117)
DESIGN=marv.DESIGN

def paint(key):
    men.shared()
    cloth,stripe=('986144','be9261') if key=='B' else ('6f2025','842427')
    men.wear(key,dict(formal.DUTY,cloth=cloth,stripe=stripe,shirt='f9eacc',wing='faecda'))
    return dict(eye=men.series_eye(key),bind=dict(portrait='paint',cloth=key+'weave',skin='flesh',key=key+'key'))

def cast(key,materials):
    maps=dict(DESIGN['maps'],coat=key+'front',legs=key+'weave')
    m=men.cut(key,materials,dict(DESIGN,maps=maps),marv.CROWN,.8)
    m.design.update(crown=None)
    return m
