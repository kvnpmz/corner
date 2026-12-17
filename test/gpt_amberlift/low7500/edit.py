from pathlib import Path
path=Path("src/scene.py")
s=path.read_text()
s=s.replace('from model import (','from model import (\n    Mesh,')
for old,new in [('d7c7af", "flat", 16','d7c7af", "flat", 12'), ('392519", "grain", 12','392519", "grain", 8'), ('180e10", "flat", 10','180e10", "flat", 6'),('ffe6bc", "flat", 6','ffe6bc", "flat", 4'),('else "canvas", 8, 0.52','else "canvas", 8 if c == fur else 5, 0.52'),('"94754a", spec=', '"94754a", sides=6, spec='),('"ebc496")','"ebc496", sides=6)'),('"dc9f79")','"dc9f79", sides=6)'),('skin, "grain", 7, 0.78','skin, "grain", 6, 0.78')]:
 assert old in s
 s=s.replace(old,new)
s=s.replace('def animate(m, t):\n    snow(m, t)\n    a = action(t)','def character(m, t, a):')
s=s.replace('        mug(m, a["tilt"], ease((t - 2.03) / 0.36))\n','')
s=s.replace('    return a\n\n\nfrom place','''

def animate(m, t):
    snow(m,t)
    a=action(t)
    with m.at(a["cup"], a["cr"]):
        mug(m, a["tilt"], ease((t - 2.03) / 0.36))
    actor = Mesh()
    character(actor,t,a)
    for name, vertices in actor.pack().items():
        m.batches[name].append(vertices)
    return a


from place''')
path.write_text(s)
p=Path('src/model.py')
s=p.read_text().replace('        self.batches[tex].append(v.reshape(-1, 12))','''        # Only keep one triangle for each cap wedge at a tube end or a sphere pole.
        if tex != 'flat' or len(f)<1000:
            a,b,d=p[f].transpose(1,0,2)
            v=v[np.linalg.norm(np.cross(b-a,d-a),axis=1)>1.e-12]
        self.batches[tex].append(v.reshape(-1, 12))''')
s=s.replace('def __init__(self):','def __init__(self, compact=False):\n        self.compact=compact').replace("if tex != 'flat' or len(f)<1000:",'if self.compact:')
p.write_text(s)
p=Path('src/scene.py');s=p.read_text().replace('actor = Mesh()','actor = Mesh(compact=True)');p.write_text(s)
