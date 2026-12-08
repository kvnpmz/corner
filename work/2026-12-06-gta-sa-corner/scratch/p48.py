import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast_rig as R, cast_export as CE
prim = dict(P=np.array([[0.0, 1.0, 0.0]]), JJ=np.zeros((1,20),np.uint8), WW=np.zeros((1,20)))
for g in (0, 5):
    WW = np.zeros((1,20)); WW[0,g]=1
    k = A.sit_key(0,0,0)
    W = R.fk(k)
    out = CE.skin_world(dict(P=prim['P'], WW=WW, JJ=prim['JJ']), W)
    out2 = CE.skin_world(dict(P=prim['P'], WW=WW, JJ=prim['JJ']), A.seated_world(k))
    print('joint', g, 'fk->', out.round(3), 'seated->', out2.round(3), 'joint pos', R.fk(k)[g][:3,3].round(3))
