import sys
src=open('kit/cast.py').read()
i=src.index('def self_weights')
j=src.index('return W, J', i) + len('return W, J')
fn_src = src[i:j]
fn_src = fn_src.replace('            continue\n', '            raise SystemExit("hit continue at line %d" % 0)\n')
# annotate each line number
lines = fn_src.splitlines()
out = []
for k, l in enumerate(lines, 1):
    if 'raise SystemExit' in l:
        l = '            raise SystemExit("continue at rel line %d")' % k
    out.append(l)
src = src[:i] + '\n'.join(out) + src[j:]
open('/tmp/cast_probe.py','w').write(src)
print('ok')
