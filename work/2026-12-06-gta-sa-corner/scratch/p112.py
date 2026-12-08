import re
p = 'kit/animate.py'
s = open(p).read()
s = s.replace(',,,', ',').replace(',,', ',')
i = s.index('def sit_key(')
j = s.index('def seated_world(')
blk = s[i:j]
blk = re.sub(r'"spine": \([^\n]*\),', '"spine": (SIT["torso"] * 0.4 + breath, 0.0, 0.0),', blk, count=1)
blk = re.sub(r'"chest": \([^\n]*\),', '"chest": (SIT["torso"] * 0.6 + breath, 0.0, 0.0),', blk, count=1)
blk = re.sub(r'"head": \([^\n]*\),', '"head": (-SIT["torso"] * 0.8 + 6.0, head_turn, 0.0),', blk, count=1)
s = s[:i] + blk + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print(s[i:i + 1400])
