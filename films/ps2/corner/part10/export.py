"""Independent editable poses for inspection, including the shared grip."""

import play as p
from snapshot import export
from pathlib import Path
from sound import dump

p.setup(180, 0)
p.data()
hero=dict(M=1652,G=12,X=947,B=1378,D=1354,S=887,T=808,P=982)
names = dict(T="Skip",M="Marv", G="Gus", D="Destiny", X="Ex", S="Girlfriend", B="Bride", P="Priest")
models = Path("media/cast_part10")
extras = Path("media/part10")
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
for w in "MGXS":save(w,922,"-seated")
save("M",1223,"-chair")
save("T",1497,"-bend")
save("T",720,"-pockets")
dump(models / "triangles.json", counts)
P=p.A([0.,0.,0.])
def group(b,ws,f):
    for w in ws:p.person(b,w,f)
    p.props(b,f,p.rows_at(f),ws)
    if f<18:p.heart_mesh(b,p.heart_pose(f))
    if f>800:
        for i in range(-1,4):p.chair(b,p.A([1.45+i*.637,0,14.66]),i)
items = {}
for name, fn in [
    ("single", lambda b: p.single(b, P)),
    ("double", lambda b: p.burger(b, P, True, True, 0.44)),
    ("bag", lambda b: p.sack(b, P, 0)),
    ("bouquet", lambda b: p.bouquet(b, P)),
    ("front",lambda b:group(b,"MGXS",926)),
    ("offer",lambda b:group(b,"MD",1225)),
    ("sightline",lambda b:group(b,"GX",8)),
]:
    b = p.Batch()
    fn(b)
    items[name] = export(b, name, extras)
dump(extras / "triangles.json", items)
print(counts, items)
