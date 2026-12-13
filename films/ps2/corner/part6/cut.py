from board import *
from sound import *
import sys

alts = {"knew": "gentle"}
events = schedule("part6", lines, gaps, alts, "voices" in sys.argv)
board = compose(events)
print(board["frames"], board["frames"] / 30)
lock = root / "approved.json"
manifest = {r["id"]: [r["take"], r["path"], r["sha256"]] for r in events}
if "voices" in sys.argv:
    dump("out/part6/audition.json", events)
    x = np.zeros(board["frames"] * spf, "f")
    for r in events:
        v = wav(r["path"])
        t = r["start"] * spf
        x[t : t + len(v)] = v / max(abs(v)) * 0.85
    wavfile.write("out/part6/audition.wav", rate, x)
else:
    if "approve" in sys.argv:
        dump(lock, manifest)
    if manifest != json.loads(lock.read_text()):
        raise ValueError("Take mismatch. Audition before approving.")
    write(board, "STORYBOARD")
    dump(root / "shots.json", board)
    dump(root / "performance.json", events)
