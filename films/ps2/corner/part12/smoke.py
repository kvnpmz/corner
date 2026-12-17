import play as p, sys, os, preflight as pf
from pathlib import Path
p.setup(180,0);p.data();pf.clock(p)
for w in p.cast:
    pf.cast_eyes(w)
    b=p.Batch()
    p.person(b,w,907)
    n=sum(v.size//3 for _,ix,_ in b.parts.values() for v in ix)
    print(w,n,flush=True)
    pf.costume(p,w,907)
for k in ('stage','rig','paint','players','wardrobe','sound','registry','motion'):
    assert Path(sys.modules[k].__file__).resolve().parent==Path(os.environ['CORNER_ENGINE'])
for f in (0,49,135,800,1236,1427,1769):
    before=p.render(f).tobytes();p.render(101);assert before==p.render(f).tobytes(),f
print('PASS random access, paint, registry and costumes')
