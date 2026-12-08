
p='kit/cast.py'
s=open(p).read()
i=s.index('def self_weights(seg, V, h):')
j=s.index('        return W, J' if '        return W, J' in s[i:i+5000] else '    return W, J', i)
j = s.index('return W, J', i) + len('return W, J')
new = open('/workspace/work/2026-12-06-gta-sa-corner/scratch/_sw.txt').read()
s = s[:i] + new + s[j:]
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
