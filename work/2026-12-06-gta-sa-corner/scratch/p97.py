p = 'kit/animate.py'
s = open(p).read()
i = s.index('    b = bones_of(key)')
j = s.index('    del b["__hip_y"]')
new = '''    b = bones_of(key)
    for side in ("L", "R"):
        # MEASURED (scratch/p91.py, p94.py - a coarse scan of the rig): this cast's knee, seen
        # from the seat, swings the shin UP-FORWARD for +shin and BACKWARD for -shin, while
        # +thigh carries the knee FORWARD (and nearly level, at 90 deg).  One thigh at 90
        # cannot put a shin below it; the leg that hangs over a seat pan is thigh 80 forward and
        # shin -80 back (the knee 0.42 ahead, the ankle below and level with it), and the foot
        # undoes the shin's world angle so the sole lies flat on the pan
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh, 0.0, 0.0)
        b["foot." + side] = (-(th + sh), 0.0, 0.0)
'''
s = s[:i] + new + s[j:]
s = s.replace('SIT = dict(hip_y=0.92, thigh=90.0, shin=-90.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=80.0, shin=-80.0, lean=2.0, torso=8.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
