p = 'kit/animate.py'
s = open(p).read()
old = '''        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh, 0.0, 0.0)                 # local: + = the shin swings FORWARD
        b["foot." + side] = (th - sh, 0.0, 0.0)            # about the knee (k=100: down and 40
                                                           # forward), the sole flat on the pan'''
assert old in s
new = '''        # measured (scratch/p69.py): cast_rig's knee, from the seat, has +shin swinging the shin
        # UP-FORWARD from the thigh's line, so the seated shin hangs down-forward at -shin, and
        # the foot is the shin's world angle undone (90 - 60 = 30: the sole flat)
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (-sh, 0.0, 0.0)
        b["foot." + side] = (th - sh, 0.0, 0.0)'''
s = s.replace(old, new)
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
