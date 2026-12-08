p = 'kit/cast.py'
s = open(p).read()
old = '            f = names.index("foot.L" if p[0] >= 0 else "foot.R")'
assert old in s
# side of the centreline: the figure is not built mirrored - the standing render shows the
# left foot where the sign says left, so keep the sign but make it explicit and testable
new = '            f = names.index("foot.L" if p[0] >= 0 else "foot.R")   # side of the soles\' centreline'
s = s.replace(old, new)
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
