p = 'kit/animate.py'
s = open(p).read()
i = s.index('    b = bones_of(key)')
j = s.index('    del b["__hip_y"]')
new = '''    b = bones_of(key)
    for side in ("L", "R"):
        # solved as a small two-bone IK in the seat (scratch/p102.py): thigh 120 forward folds the
        # knee up off the seat and the shin -77 back hangs it over the pan - ankle 0.24 below the
        # knee joint, 0.43 ahead of the hip - and the foot takes the shin's world angle +90, so
        # the sole lies on the floor pan, toes forward.  (The cast's knee is a real hinge: +shin
        # swings the shin up-forward, -shin down-backward; measured, scratch/p91.py.)
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh, 0.0, 0.0)
        b["foot." + side] = (90.0, 0.0, 0.0)
'''
s = s[:i] + new + s[j:]
s = s.replace('SIT = dict(hip_y=0.92, thigh=80.0, shin=-80.0, lean=2.0, torso=14.0)',
              'SIT = dict(hip_y=0.92, thigh=120.0, shin=-77.0, lean=2.0, torso=14.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
