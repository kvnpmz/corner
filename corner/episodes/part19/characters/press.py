"""Silent, only seen through the geraniums."""
import numpy as np
from ensemble import men, marv, formal
from ensemble.men import build, pose, dress
from ensemble.marv import DESIGN
men.SEED['P']=1966
def paint(key):
    men.shared()
    men.wear(key,dict(formal.DUTY,cloth='857356',stripe='968362',collar='412d28',shirt='202431'))
    return dict(eye=men.series_eye('D'),bind=dict(portrait='paint',cloth='Pweave',skin='flesh',key='Pkey'))
def cast(key,materials):
    man=men.cut(key,materials,DESIGN,marv.CROWN,1)
    man.design.update(tie=None,crown=None)
    return man
