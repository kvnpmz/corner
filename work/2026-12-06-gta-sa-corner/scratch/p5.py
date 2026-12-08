
import re
p='kit/cast.py'
s=open(p).read()
i=s.index('def weights(self, V):')
j=s.index('return W, J', i)
head=s[i:j]
# inside the per-vertex loop, every 'continue' is a jump back to the NEXT vertex; it must be
# 'break' (end THIS vertex) or every vertex after the first foot vertex is skipped
k=head.index('for vi, p in enumerate(V):')
loop=head[k:]
n=loop.count('continue')
loop=loop.replace('continue','break')
s = s[:i] + head[:k] + loop + s[j:]
open(p,'w').write(s)
print('replaced', n)
