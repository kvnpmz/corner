import ast
from pathlib import Path

p = Path("/workspace/shorts/scripts/export.py")
s = p.read_text()

old = '''           "-c:v", "libx264", "-preset", preset, *venc,'''
new = '''           # single-threaded x264: on this box a threaded run can emit a
           # broken bitstream under load, and a broken mp4 still probes "ok"
           "-c:v", "libx264", "-preset", preset, "-threads", "1", *venc,'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new, 1)
ast.parse(s)
p.write_text(s)
print("export threads ok")
