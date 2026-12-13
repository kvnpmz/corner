from play import *
from snapshot import export
import play

data()
play.cast = {w: Actor(w) for w in "MG"}
root = Path("media/cast_part7")
counts = {}
paintroom()
for w, name in [("M", "Marv"), ("G", "Gus")]:
    for k, f in [("wedding", N - 1), ("shop", T("plum", 9)), ("car", T("time", 13))]:
        b = Batch()
        person(b, w, f)
        if k == "shop" and w == "G":
            coat(b, *hanger(f), cloth["G"])
        counts[name + "-" + k] = export(b, name + "-" + k, root)
dump(root / "triangles.json", counts)
