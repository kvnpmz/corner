"""The payroll runners. Number 2 is Dave."""
import numpy as np
from model import ry, rx
from ensemble import men, marv, formal, suit
from ensemble.men import build, pose

DESIGN = marv.DESIGN
TEAM = "DABEH"
COLOURS = ['137581', 'ca562a', '36508f', 'efb339', '7b3352']
for i, k in enumerate(TEAM):
    men.SEED[k] = 3801 + i


def paint(key):
    men.shared()
    if 'Dweave' not in men.LIBRARY:
        men.wear('D', dict(formal.DUTY, cloth='182941', stripe='1d3047'))
    return dict(eye=men.series_eye('D'),
                bind=dict(portrait='paint',cloth='Dweave',skin='flesh',key='Dkey',bib='bib'+key))


def cast(key, materials):
    i = TEAM.index(key)
    design = dict(marv.DESIGN, face=21, maps=dict(marv.DESIGN['maps'],legs='Dweave',coat='Dfront'),
                  shoes=['f2e9d0','feebcf',COLOURS[i],'dddacf','f2e9cf','faf4ed','e14424','fcd153'],
                  hand=('bf7051','704431','c68663','ae6842','875036')[i])
    man = men.cut(key, materials, design, marv.CROWN, 1)
    man.design.update(crown=None, tie=None, cuffs=suit.cuffs('fceac8'),
                      band=dict(design['band'],colour=COLOURS[i]))
    head = man.d['base'].copy()
    x,y,z = head.copy().T
    head[:,0] += np.sign(x) * np.exp(-((y+.046)/.046)**2 - ((abs(x)-.04)/.034)**2) * (.011-.002*i)
    head[:,2] += .009*np.exp(-((y+.038)/.021)**2-(x/.027)**2)*np.clip(z*18,0,1)
    man.d['base'] = head
    return man


def dress(m, man, p):
    man.dress(m, p)
    i = TEAM.index(man.key)
    # Knit track jerseys with race bibs printed on the deforming fronts.
    m.batches["Dfront"] = [v.copy() for v in m.batches["Dfront"]]
    for v in m.batches["Dfront"]:
        local = (v[:,:3]-p["S"]) @ p["C"]
        v[:,6:8] = local[:,:2]/[.238,.203]+[.5,1.33]
        v[:,8] = local[:,2]
        v[:,11] = 32
    with m.at(p["H"],p["R"]["head"]):
        if not i:
            with m.at([0,.024,0], rx(-3)):
                for y,h,c in [(0,.048,'ed251d'),(.012,.006,'fff4ce'),(-.012,.006,'fff4ce')]:
                    w = .107 if y else .106
                    m.lathe([0,y,0],[(-h/2,w,w+.025),(h/2,w,w+.025)],c,'cloth',24,.5,34)
            for s in (-1,1):
                m.tube([[.001*s,-.055,.11],[.023*s,-.059,.104],[.045*s,-.064,.086],[.049*s,-.078,.073]],
                       [.008,.012,.01,.003],'512619','grain',7,.45,34)
        elif i in (1,4):
            m.ball([0,.081,-.01],[.11,.082,.135],COLOURS[i],'cloth',12)
            m.ball([0,.053,.098],[.11,.012,.102],COLOURS[i],'cloth',12)
