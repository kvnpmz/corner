
p='kit/cast.py'
s=open(p).read()
i=s.index('def weights(self, V):')
j=s.index('return W, J', i)
body=s[i:j]
k=body.index('for vi, p in enumerate(V):')
loop=body[k:]
n=loop.count('continue')
loop=loop.replace('continue','pass_end')
body=body[:k]+loop
# 'pass_end' was a marker so the replacement is visible in the file diff; it becomes nothing
body=body.replace('pass_end\n','\n')
open('/tmp/cast_new.py','w').write(s[:i]+body+s[j:])
print('replaced', n)
