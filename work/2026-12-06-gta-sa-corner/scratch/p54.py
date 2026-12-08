p = 'kit/animate.py'
s = open(p).read()
i = s.index('def seated_world(')
j = s.index('def drive_key(')
new = '''def seated_world(key, hip_y=None):
    """the seated joints on the ground the figure was built on: the rig's own seat body
    (fk, the hips' joint at their rest height 0.92 - the soles on the ground, as every standing
    pose is), then raised so the hips' JOINT sits at `hip_y` if one is given.  One rigid lift
    moves the crown by exactly the lift, so the scene can put the hip 0.27 over the floor pan."""
    w = R.fk(key)
    if hip_y is None:
        return w
    h = R.NAMES.index("hips")
    lower = np.eye(4)
    lower[1, 3] = hip_y - w[h][1, 3]
    return [lower @ m for m in w]


'''
s = s[:i] + new + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
