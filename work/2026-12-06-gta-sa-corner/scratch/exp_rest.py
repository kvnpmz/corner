import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'kit'))
import importlib
import numpy as np
import cast_rig as R
lt, ls = R.leg_len()

# knee hinge: local z (0,0,1) of the shin; its pitch = atan2(z_world.y, ...)
def knee_axis(w, side):
    return w[R.NAMES.index('shin.' + side)][:3, :3] @ np.array([0.0, 0.0, 1.0])

w = R.fk({})
print('rest knee axis L', np.round(knee_axis(w, 'L'), 3), 'R', np.round(knee_axis(w, 'R'), 3))
print('foot rest', np.round(w[R.NAMES.index('foot.L')][:3, :3], 3).tolist())
w = R.fk({'thigh.L': (20, 0, 0)})
print('thigh 20 knee axis L', np.round(knee_axis(w, 'L'), 3))

# for each sign of shin x, where does the ankle go relative to the knee along -z (forward)?
for kn in (30, -30):
    w = R.fk({'shin.L': (kn, 0, 0), 'shin.R': (kn, 0, 0)})
    print('shin %+3d  ankle-knee fwd L %+.3f R %+.3f' % (kn,
          float(R.fwd(R.ankle(w, 'L') - R.knee(w, 'L'))), float(R.fwd(R.ankle(w, 'R') - R.knee(w, 'R')))))
# settle the hips: which translation does the rest sole need to be grounded?
w = R.fk({})
print('rest sole L', np.round(R.sole(w, 'L'), 3), 'toe', np.round(R.toe(w, 'L'), 3), 'heel', np.round(R.heel(w, 'L'), 3))
