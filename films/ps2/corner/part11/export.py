"""Independent editable poses for inspection, including the shared grip."""

import play as p
from snapshot import export
from pathlib import Path
from sound import dump

p.setup(180, 0)
p.data()
hero=dict(M=p.m+13,G=p.w0+11,X=p.l+14,B=p.z+67,D=p.z+67,S=p.s+12,T=50,P=p.z+67)
names = dict(T="Skip",M="Marv", G="Gus", D="Destiny", X="Ex", S="Girlfriend", B="Bride", P="Priest")
models = Path("media/cast_part11")
extras = Path("media/part11")
counts = {}


def save(w, f, tag=""):
    b = p.Batch()
    p.person(b, w, f)
    name = names.get(w, "Guest-" + w) + tag
    count = export(b, name, models)
    assert 5900 < count < 8300
    counts[name] = count


for w in p.cast:
    save(w, hero.get(w, 124))
for w in "MGXS":save(w,p.load,"-seated")
dump(models / "triangles.json", counts)
P=p.A([0.,0.,0.])
def group(b,ws,f):
    for w in ws:p.person(b,w,f)
    p.props(b,f,p.rows_at(f),ws)
    if f>=0:
        for i in range(-1,4):p.chair(b,p.A([1.45+i*.637,0,14.66]),i)
items = {}
for name, fn in [
    ("single", lambda b: p.single(b, P)),
    ("double", lambda b: p.burger(b, P, True, True, 0.44)),
    ("bag", lambda b: p.sack(b, P, 0)),
    ("bouquet", lambda b: p.bouquet(b, P)),
    ("front",lambda b:group(b,"MGXS",p.N-1)),
    ("handoff",lambda b:group(b,"GX",p.load)),
    ("sightline",lambda b:group(b,"GXS",p.w0)),
]:
    b = p.Batch()
    fn(b)
    items[name] = export(b, name, extras)
dump(extras / "triangles.json", items)
print(counts, items)
