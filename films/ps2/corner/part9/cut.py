from board import *
from sound import *
import sys

alternates = {
    "hot": ["Is everybody here hot."],
    "far": ["So far,"],
    "priest": ["Even the priest,"],
    "what": [
        "So what if my girl is ran through?",
        "So what if my girl is ran through.",
        "So what if my girl, is ran through?",
        "So what if my girl IS ran through?",
        "So what, if my girl is ran through?",
    ],
    "means": [
        "That just means, that all of those other guys,",
        "That just means that all of those other guys,",
        "That just means... that all of those other guys,",
        "That just means, that all of those other guys.",
        "That just means that ALL of those other guys,",
        "That just means, that all of those other guys",
        "That just means... that all of those other guys.",
    ],
    "once": ["had her physically, one time,", "had her physically one time."],
    "forever": ["But I have her heart, forever.", "But I have her heart... forever."],
    "eat": ["Have you eaten since your fitting?"],
    "mint": ["I had a mint,"],
    "remember": ["You remembered...", "You remembered!", "You remembered?"],
    "ours": ["Our ex,"],
    "how": ["How do I look."],
    "always": ["Like you always do,", "Like you always do..."],
}
choices = dict(what=4, means=5, once=1, forever=2, eat=1, ours=1, always=2)


def take(row, i, generate):
    k, w, text, d = row
    read = alternates[k][i - 1] if i else text
    if k == "eat" and not i:
        read = "You eat since your fitting?"
    return schedule("part9", [row], {k: 0}, {k: "p9-" + k + "-" + str(i)}, generate, deliveries={k: read})[0]


if "voices" in sys.argv:
    takes = [take(row, i, True) for row in lines for i in range(len(alternates.get(row[0], [])) + 1)]
    dump("out/part9/audition.json", takes)
    wavfile.write(
        "out/part9/audition.wav",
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
