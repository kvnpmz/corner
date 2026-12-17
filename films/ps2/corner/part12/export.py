"""Independent editable poses for inspection, including the shared grip."""

import play as p
from snapshot import export
from pathlib import Path
from sound import dump

p.setup(180, 0)
p.data()
hero=dict(M=929,G=996,X=193,B=218,D=1127,S=221,T=571,P=347,Q=921,H=232,Y=277)
names = dict(T="Skip",M="Marv", G="Gus", D="Destiny", X="Ex", S="Girlfriend", B="Bride", P="Priest")
models = Path("media/cast_part12")
extras = Path("media/part12")
counts = {}


def save(w, f, tag=""):
    b = p.Batch()
    p.person(b, w, f)
    name = names.get(w, "Guest-" + w) + tag
    count = export(b, name, models)
    assert 5650 < count < 8500
    counts[name] = count


for w in p.cast:
    save(w, hero.get(w, 124))
for w in "MGXS":save(w,0,"-seated")
dump(models / "triangles.json", counts)
P=p.A([0.,0.,0.])
def group(b,ws,f):
    for w in ws:p.person(b,w,f)
    p.props(b,f,p.rows_at(f),ws)
    if f==0:
        for i in range(4):p.chair(b,p.A([1.45+i*.637,0,14.66]),i)
items = {}
for name, fn in [
    ("single", lambda b: p.single(b, P)),
    ("double", lambda b: p.burger(b, P, True, True, 0.44)),
    ("bag", lambda b: p.sack(b, P, 0)),
    ("bouquet", lambda b: p.bouquet(b, P)),
    ("front",lambda b:group(b,"MGXS",0)),
    ("handoff",lambda b:group(b,"QG",1003)),
    ("sightline",lambda b:group(b,"GMD",1743)),
    ("profiles",lambda b:group(b,"BH",52)),
    ("chair",lambda b:group(b,"MD",155)),
    ("switch",lambda b:group(b,"MYQ",786)),
    ("lift",lambda b:group(b,"MQ",1251)),
    ("wreck",lambda b:group(b,"MQBP",1464)),
]:
    b = p.Batch()
    fn(b)
    items[name] = export(b, name, extras)
dump(extras / "triangles.json", items)
print(counts, items)
