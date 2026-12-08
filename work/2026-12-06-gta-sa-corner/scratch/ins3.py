import sys
import numpy as np
sys.path.insert(0, 'kit')
import cast, cast_export as E
import cast_rig as R

wb = R.fk(E.A.bones_of(E.A.walk_at(12 / 30.0, E.A.WALK['cycle'] / 30.0)))
MR = np.array(R.fk({}, hip_y=0.0))
M = np.array([m @ np.linalg.inv(r) for m, r in zip(wb, MR)])
print('hips rotation col0', M[1][:3, 0], '-> a (0,0,1) vertex under hips goes to', M[1][:3, :3] @ [0, 0, 1])
feet = [i for i, n in enumerate(R.NAMES) if n.startswith('foot')]
print('feet idx', feet)
for P in ([0, 0, 0], [0, 0.05, 0], [0, 0, -0.1]):
    out = np.einsum('nij,j->ni', M[feet, :3, :3], np.array(P, float)) + M[feet, :3, 3]
    print(P, '->', np.round(out, 3))
fig = cast.Figure('carl'); fig.assemble()
print('V range', fig.V.min(0).round(3), fig.V.max(0).round(3))
