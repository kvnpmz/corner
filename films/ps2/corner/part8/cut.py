from board import *
from sound import *
import sys

alternates = dict(
    he=["He?!", "He,", "He."],
    burger=["And you think a cheeseburger is gonna do it?"],
    wait=["Wait mister!", "Wait, mister.", "WAIT, mister!", "Wait mister.", "Wait! Mister!", "Wait, Mister!", "Wait Mister!"],
    seeds=["He hates the seeds,", "He hates the seeds!"],
    guy=["Still the same guy Marv.", "Still the same guy, Marv,"],
    there=["There he is,", "There he is!"],
    grandkids=[
        "Fifty years from now I can show our grandkids,",
        "Fifty years from now, I can show our grandkids.",
    ],
    grandma=["That's the first meal I ever bought your grandma!"],
    years=["I said fifty years Gus, I'm not rushing her.", "I said fifty years, Gus, I'm not rushing her."],
    yeah=["Yeah,", "Yeah!", "Yeah."],
    suit=["The suit takes it from there,", "The suit takes it from there!"],
    cab=["I'll get her a cab,", "I'll get her a cab!", "I'll get her a cab."],
)
choices = dict(
    he=2, burger=1, wait=0, seeds=1, guy=0, there=0, grandkids=1, grandma=0, years=0, yeah=2, suit=2, cab=0
)


def take(row, i, generate):
    k, w, text, d = row
    read = alternates[k][i - 1] if i else text
    if k == "burger" and i == 0:
        read = "And you think a cheeseburger's gonna do it?"
    return schedule("part8", [row], {k: 0}, {k: ("p8-mister-" if k == "wait" else "p8-") + str(i)}, generate, deliveries={k: read})[0]


if "voices" in sys.argv:
    takes = [take(row, i, True) for row in lines for i in range(len(alternates.get(row[0], [])) + 1)]
    dump("out/part8/audition.json", takes)
    wavfile.write(
        "out/part8/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    events = []
    clock = 0
    for row in lines:
        k = row[0]
        e = take(row, choices.get(k, 0), False)
        a = clock + gaps[k]
        clock = a + e["end"]
        e.update(start=a, end=clock, startSample=a * spf, endSample=a * spf + e["samples"])
        events.append(e)
        print(k, a, clock)
    board = compose(events)
    print(board["frames"], board["frames"] / 30)
    lock = root / "approved.json"
    manifest = {r["id"]: [r["take"], r["path"], r["sha256"]] for r in events}
    if "approve" in sys.argv:
        dump(lock, manifest)
    if manifest != json.loads(lock.read_text()):
        raise ValueError("Take mismatch. Audition before approving.")
    write(board, "STORYBOARD")
    dump(root / "shots.json", board)
    dump(root / "performance.json", events)
