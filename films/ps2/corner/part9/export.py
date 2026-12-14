"""Independent editable poses for inspection, including the shared grip."""

import play as p
from snapshot import export
from pathlib import Path
from sound import dump

p.setup(180, 0)
p.data()
hero = {
    "M": p.T("forever", 13),
    "G": p.start["held"] + 23,
    "D": p.T("remember", 19),
    "X": p.N - 1,
    "S": p.start["find"] + 14,
    "C": p.start["guest"] + 14,
    "J": p.start["guest"] + 14,
    "P": p.start["book"] + 22,
    "B": p.start["sisters"] + 28,
}
names = dict(M="Marv", G="Gus", D="Destiny", X="Ex", S="Girlfriend", B="Bride", P="Priest")
models = Path("media/cast_part9")
extras = Path("media/part9")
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
for w in "MD":
    save(w, p.start["give"] + 20, "-transfer")
for w in "MG":
    save(w, 63, "-stride")
save("G", p.start["weight"] + 21, "-lapel")
dump(models / "triangles.json", counts)
f = p.start["give"] + 20
rows = p.rows_at(f)
P = p.A([0.0, 0.0, 0.0])


def combo(b):
    for w in "MD":
        p.person(b, w, f)
    p.props(b, f, rows, "MD")


def pair(b):
    for w in "GX":
        p.person(b, w, p.N - 1)
    p.props(b, p.N - 1, p.rows_at(p.N - 1), "GX")
    p.heart_mesh(b, p.heart_pose(p.N - 1))


items = {}
for name, fn in [
    ("single", lambda b: p.single(b, P)),
    ("double", lambda b: p.burger(b, P, True, True, 0.44)),
    ("bag", lambda b: p.sack(b, P, 0)),
    ("bouquet", lambda b: p.bouquet(b, P)),
    ("combo", combo),
    ("sightline", pair),
]:
    b = p.Batch()
    fn(b)
    items[name] = export(b, name, extras)
dump(extras / "triangles.json", items)
print(counts, items)
