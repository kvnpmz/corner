"""replace the walk-heading block in kit/blocking.py with the tangent/seat blend."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()
i = s.index("                # B5: he faces the way he is about to go")
j = s.index("                manyaw = math.atan2(heading_of(PATH, p), 1.0)", i) if \
    "manyaw = math.atan2(heading_of(PATH, p), 1.0)" in s[i:] else None
# end of block: the line after the last 'manyaw = math.atan2(' of the block
k = s.index("lerp(math.cos(tang)", i) if "lerp(math.cos(tang)" in s[i:] else None
print("prev block?")
print(s[i:i + 1400])
