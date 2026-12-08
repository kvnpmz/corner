p='kit/cast.py'
s=open(p).read()
i=s.index('    def weights(self, V):')
j=s.index('def self_weights(seg, V, h):')
k=s.index('    def atlas(self):')
helper=s[j:k].rstrip()+'\n\n\n'
head=s[:i].rstrip()+'\n\n'
tail=s[k:]
s=head+tail
anchor='# ---------------------------------------------------------------- the figure\nclass Figure:'
assert anchor in s
s=s.replace(anchor, helper+anchor, 1)
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
