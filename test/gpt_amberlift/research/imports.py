import ast
from pathlib import Path
for file in Path('src').glob('*.py'):
 s=file.read_text()
 if 'from model import *' not in s:continue
 t=ast.parse(s); allnames=set(a.id for a in ast.walk(t) if isinstance(a,ast.Name))
 used=sorted(allnames & set("A X Y Z O Rng root data norm rx ry rz align sat ease mix col lit normals tri uvquad Mesh Path np pi cos sin rad".split()))
 s=s.replace('from model import *','from model import '+','.join(used))
 file.write_text(s)
