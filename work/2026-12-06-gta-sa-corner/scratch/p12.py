
p='kit/cast.py'
s=open(p).read()
i=s.index('    @staticmethod\n    def _unused_weights(V):')
j=s.index('        return W, J', i)
# the old body, kept out of the class: no 'continue' skips a vertex (they become break, which
# ends this vertex's block - inside a for loop 'break' would leave the loop of ALL vertices)
body = s[i:j+len('        return W, J')]
lines = body.splitlines()
out = []
for l in lines:
    if l.strip() in ('@staticmethod', 'def _unused_weights(V):'):
        continue
    out.append(l)
body = '\n'.join(out)
body = body.replace('        return W, J\n', '    return W, J\n')
body = body[4:] if body.startswith('    ') else body
body = body.replace('continue', 'break')
s = s[:i] + 'def self_weights(seg, V, h):\n' + body + s[j+len('        return W, J'):]
open(p,'w').write(s)
print('ok')
