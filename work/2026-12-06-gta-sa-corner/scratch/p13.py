
p='kit/cast.py'
s=open(p).read()
i=s.index('def self_weights(seg, V, h):')
j=s.index('        return W, J', i) + len('        return W, J')
body = s[i:j]
head = 'def self_weights(seg, V, h):\n    """the weights of every vertex over the bones (see Figure.weights)."""\n'
rest = body.split('\n', 1)[1]
lines = rest.splitlines()
ded = []
for l in lines:
    if l.startswith('        seg = self.segments'):
        continue
    ded.append(l)
ded = '\n'.join(ded)
ded = ded.replace('        ', '    ')  # dedent one level: the body's own 8 -> 4
ded = ded.replace('self.h', 'h')
s = s[:i] + head + ded + s[j:]
open(p,'w').write(s)
import ast
ast.parse(s)
print('ok')
