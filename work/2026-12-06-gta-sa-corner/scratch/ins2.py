import sys
import numpy as np
sys.path.insert(0, 'kit')
import cast_export as E
import cast_rig as R

wb = R.fk(E.A.bones_of(E.A.walk_at(12 / 30.0, E.A.WALK['cycle'] / 30.0)))
names = ['root', 'hips', 'foot.L', 'foot.R', 'thigh.L']
for nm in names:
    i = R.NAMES.index(nm)
    print(nm, np.round(wb[i][:3, 3], 3))
MR = np.array(R.fk({}, hip_y=0.0))
for nm in names:
    i = R.NAMES.index(nm)
    print('rest', nm, np.round(MR[i][:3, 3], 3))
