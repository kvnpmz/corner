"""Print posed joint tips for a pose, so pose angles can be tuned without rendering."""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from rig import Rig
from poses import POSES

v = np.load(os.path.join(ROOT, '..', 'blend', 'body.npz'))['v']
rig = Rig(v)
name = sys.argv[1] if len(sys.argv) > 1 else 'rest'
rig.pose(v, POSES[name], skin=False)
for b in ('head', 'spine03', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L',
          'upperleg01.L', 'lowerleg01.L', 'foot.L', 'upperleg01.R', 'lowerleg01.R', 'foot.R'):
    t = rig.bone_tip(b) * 0.1
    h = rig.hp[b] * 0.1
    print(f'{b:14s} head=({h[0]:+.2f},{h[1]:+.2f},{h[2]:+.2f})  tip=({t[0]:+.2f},{t[1]:+.2f},{t[2]:+.2f})')
