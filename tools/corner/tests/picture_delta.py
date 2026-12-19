"""Compare compiled inputs exactly and measure raw picture changes across isolated GPU runs."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import play

assert Path.cwd().is_relative_to("/tmp") and sys.argv[1] in ("before", "answer", "camera")
play.data()
play.setup(360, 4)
mode = sys.argv[1]
dest = Path("next/work") / f"{mode}.rgb"
def input_hash(f):
    eye, aim, lens = play.lenses[f]
    channels = [*eye, *aim, lens]
    for row in play.rows(f).values():
        channels.extend(row)
    return hashlib.sha256(json.dumps([play.cut[f], channels]).encode()).hexdigest()

inputs = [input_hash(f) for f in range(play.N)]
dest.with_suffix(".json").write_text(json.dumps(inputs))
with dest.open("wb") as stream:
    for f in range(play.N):
        stream.write(play.render(f).tobytes())
if mode != "before":
    before = dest.with_name(("before" if mode == "answer" else "answer") + ".rgb")
    baseline = json.loads(before.with_suffix(".json").read_text())
    edited = {i for i,pair in enumerate(zip(inputs,baseline,strict=True)) if pair[0] != pair[1]}
    def pixels(path):
        return np.memmap(path, mode='r', dtype='uint8', shape=(play.N,640,360,3))
    a, b = pixels(before), pixels(dest)
    counts = [int(np.any(x != y, axis=2).sum()) for x,y in zip(a,b,strict=True)]
    changed = {i for i,c in enumerate(counts) if c}
    span = play.beats["answer"] if mode == "answer" else play.shots[-1]
    expected = set(range(span["start"], span["end"]))
    assert edited == expected and expected <= changed
    # Report even single-level roundoff. Require exact inputs and bound independent GPU noise.
    for i in sorted(changed-expected):
        peak = int(np.abs(a[i].astype(int)-b[i]).max())
        print("outside edit", i, counts[i], "pixels, max code difference", peak)
        assert counts[i] <= 2 and peak <= 1
    print("PASS", mode, len(edited), "changed inside", min(edited), max(edited),
          "unchanged inputs outside", play.N-len(expected))
