import re
from pathlib import Path

p = Path("/workspace/shorts/lab/v3/mk003.py")
s = p.read_text()

for name in ("_pitcher", "_batter", "_catcher"):
    # drop each human actor entry: from its {"id": line to the closing "}," line
    pat = re.compile(r'\n\s*\{"id": "' + name + r'".*?\}\},?\n', re.S)
    s, n = pat.subn("\n", s, count=1)
    print(name, "removed" if n else "NOT FOUND")

# no humans: open up the two shots that framed them
s = s.replace('"rad": 3.6, "rad1": 3.2, "dy": 1.0, "dy1": 0.9, "fov": 34',
              '"rad": 7.2, "rad1": 6.6, "dy": 2.1, "dy1": 1.9, "fov": 34')
s = s.replace('"rad": 3.6, "rad1": 3.2, "dy": 1.1, "dy1": 1.0, "fov": 36',
              '"rad": 5.4, "rad1": 4.8, "dy": 1.7, "dy1": 1.5, "fov": 36')

p.write_text(s)
print("actors left:", s.count('"kind": "sphere"'))
