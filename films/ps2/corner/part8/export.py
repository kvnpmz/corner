from play import *
from snapshot import export
import play

data()
play.cast = {w: Actor(w) for w in "MG"}
paper_art()
root = Path("media/cast_part8")
counts = {}
for w, name in [("M", "Marv"), ("G", "Gus")]:
    for k, f in [
        ("seated", T("guy", 10)),
        ("driving", T("receipt", -43)),
        ("handoff", T("back", -171)),
        ("souvenir" if w == "M" else "double", T("back", -124 if w == "M" else 81)),
    ]:
        b = Batch()
        person(b, w, f)
        counts[name + "-" + k] = export(b, name + "-" + k, root)
dump(root / "triangles.json", counts)
out = Path("media/part8")
food = {}
for k in ("single", "double", "bag", "ticket", "combo"):
    b = Batch()
    if k == "bag":
        sack(b, A([0, 0, 0]), -122)
    elif k == "ticket":
        ticket_mesh(b, A([0, 0, 0]), -81)
    elif k == "combo":
        for w in "MG":
            person(b, w, T("back", 76))
        burger(b, meal(76))
        sack(b, bagpos(76), 76)
    else:
        burger(b, A([0, 0, 0]), k == "double", k == "double")
    food[k] = export(b, k, out)


def count(b):
    return sum(i.size // 3 for _, faces, _ in b.parts.values() for i in faces)


world = street()
food.update(
    wagon=count(wagon()),
    service=count(location()),
    sliding=count(hatch()),
    coupe=count(coupe()),
    neighborhood=count(world),
    cabin=sum(count(m) for m in cabin()) + count(liner()),
)
dump(out / "triangles.json", food)
