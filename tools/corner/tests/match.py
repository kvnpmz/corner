"""Compare a rehearsal folder, including the manually retimed legacy control. Read only."""
import json
from pathlib import Path
import sys

import numpy as np


def read(root, name):
    return json.loads((root / name).read_bytes())


def compare(folder, old, new):
    a, b = (folder / name / "next" for name in (old, new))
    for name in ("cameras.json", "performance.json", "articulation.json"):
        assert read(a, name) == read(b, name), name
    for name in ("audio/mix.wav", "candidate.srt"):
        assert (a / name).read_bytes() == (b / name).read_bytes(), name
    l, r = (read(root, "animation.json") for root in (a, b))
    assert l["columns"] == r["columns"]
    largest = 0.
    for k in "MG":
        expected, actual = (np.array(o["actors"][k]) for o in (l, r))
        if "silent" not in l:
            # Four Stars used the stride channel for the silent jaw in its car rig.
            col = r["columns"].index("step")
            assert np.all(actual[:, col] == 0.)
            actual[:, col] = r["silent"][k]
        largest = max(largest, float(np.abs(expected - actual).max()))
        assert largest < 1e-12
    print(old, "vs", new, "exact speech, camera, mix and captions, max channel delta", largest)
    a, b = (root / "work/frames" for root in (a, b))
    changed = []
    for left, right in zip(read(a, "metrics.json"), read(b, "metrics.json"), strict=True):
        for key in left.keys() - {"sha"}:
            np.testing.assert_allclose(left[key], right[key], rtol=0, atol=1e-12)
        f = left["f"]
        if left["sha"] != right["sha"]:
            x, y = (np.fromfile(root / f"{f}.rgb", dtype=np.uint8).reshape(1280,720,3) for root in (a,b))
            delta = np.abs(x.astype(int) - y)
            count = int(np.any(delta, axis=2).sum())
            changed.append((f, count, int(delta.max())))
            assert count <= 10 and delta.max() <= 1, changed
    print("Raw RGB differences (frame, pixels, max level)", changed)


def main(folder):
    compare(folder, "original", "full")
    compare(folder, "legacy-delay", "delay")
    compare(folder, "full", "rebuild")
    original, shifted = (folder / name / "next" for name in ("full", "delay"))
    assert (original / "cues.json").read_bytes() == (shifted / "cues.json").read_bytes()
    for root, delay in [(original, 0), (shifted, 6)]:
        timeline = read(root, "direction.json")["beats"]
        assert read(root, "shots.json")["shots"][-1]["start"] == 1530 + delay
        assert timeline["answer"]["peak"] == 1542 + delay
        assert timeline["swallow"]["peak"] == 1550 + delay
        frames = read(root, "work/frames/metrics.json")
        assert len(frames) == 50
        assert frames[3]["gusEye"][0] > .95 and frames[-1]["gusEye"][2] > .98
        assert frames[-1]["gusChest"][1][2] - frames[3]["gusChest"][1][2] > .04
        print("PASS", root.parent.name, "Gus turns forward and settles, timing", 1530 + delay)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
