from play import *
from snapshot import export

root = Path("media/cast_part6")
data()
cast = {w: Actor(w) for w in "MG"}
import play

play.cast = cast
counts = {}
for w, name, f in [("M", "marv", T("bed", 10)), ("G", "gus", T("who", 7))]:
    b = Batch()
    player(b, w, f, play.curves[w][f])
    counts[name] = export(b, name, root)
faceplate(121, 0.5)
paint()
counts["breakfast"] = export(plated(), "breakfast", root)
dump(root / "triangles.json", counts)
