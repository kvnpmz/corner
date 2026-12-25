"""The removal detail. Six silent men in Bureau windbreakers and field caps."""
import numpy as np
from model import ry, rx
from ensemble import men, marv, formal, suit
from ensemble.men import build, pose

CREW = "ABDEHJ"
for i, k in enumerate(CREW):
    men.SEED[k] = 3601 + i

def paint(key):
    men.shared()
    if key == CREW[0] or 'Aweave' not in men.LIBRARY:
        men.wear('A',dict(formal.DUTY,cloth='182941',stripe='1d3047',collar='112039',
                          shirt='242838',wing='273544',gold='bc9756'))
    return dict(eye=men.series_eye('D'),
                bind=dict(portrait='paint',cloth='Aweave',skin='flesh',key='Akey'))

def cast(key, materials):
    i = CREW.index(key)
    design = dict(marv.DESIGN, face=21, maps=dict(marv.DESIGN['maps'],legs='Aweave',coat='Afront'),
                  hand=('b97a52','704431','c68663','ae6842','7b533a','bf7957')[i])
    man = men.cut(key,materials,design,marv.CROWN,1)
    man.design.update(crown=None,tie=None,cuffs=suit.cuffs('192436'),
                      band=dict(design['band'],colour='1b263c'))
    head = man.d['base'].copy()
    x,y,z = head.copy().T
    cheek = np.exp(-((y+.045)/.056)**2 - ((abs(x)-.04)/.028)**2)
    head[:,0] += np.sign(x) * cheek * (.004+.002*(i%3))
    head[:,2] += np.exp(-((y+.062)/.03)**2) * (.003*(i%3)-.002)
    man.d['base'] = head
    return man

def dress(m,man,p):
    man.dress(m,p)
    with m.at(p["H"],p["R"]["head"]):
        # Storm blue cap, stitched peak, insignia and dark lenses.
        with m.at([0,.005,-.005],rx(-2)):
            m.lathe([0,0,0],[(.033,0),(.033,.109,.127),(.101,.108,.129),
                    (.135,.081,.099),(.154,.039,.044),(.155,0)],'1a2e4c','cloth',16,.46)
            m.ball([0,.157,0],[.013,.008,.013],'14223a','cloth',8)
            m.ball([0,.033,.113],[.111,.011,.087],'1c3150','cloth',14,.26)
            m.quad([[-.062,.044,.128],[.062,.044,.128],[.062,.1,.128],[-.062,.1,.128]],'ffffff','bureau',spec=31)
        for s in [-1,1]:
            with m.at([s*.04,-.006,.103],ry(s*22)):
                m.ball([0,0,0],[.043,.032,.011],'101522','metal',10,.42)
                m.tube([[-.032,.012,.006],[.015,.017,.01],[.036,.016,.005]],.0027,'829798','metal',5)
            m.tube([[s*.073,.009,.088],[s*.091,.005,.056],[s*.095,.008,-.017]],.005,'161824','metal',5)
        m.box([0,.005,.11],[.038,.01,.009],'17131d','metal')
        if man.key in 'BH':
            m.tube([[-.049,-.07,.086],[-.027,-.056,.105],[0,-.055,.112],[.027,-.056,.105],[.049,-.07,.086]], [.003,.012,.01,.012,.003],'302423','grain',6)
