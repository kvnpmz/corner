p = 'kit/cast.py'
s = open(p).read()
old = '''        if p[1] < 0.13 * h / 1.80:'''
assert old in s
new = '''        if p[1] > 0.805 * h:
            W[vi, head_i] = 1.0
            J[vi, 0] = head_i
            continue
        if p[1] < 0.13 * h / 1.80:'''
s = s.replace(old, new, 1)
# the later duplicate head test is now dead: remove the second occurrence
first = s.index('if p[1] > 0.805 * h:')
second = s.index('if p[1] > 0.805 * h:', first + 10)
end = s.index('continue', second) + len('continue')
block = s[second:end]
s = s[:second] + s[end:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
