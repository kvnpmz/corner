"""Run via the isolated project's next/run. Measure the rendered ending and both rigs."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import play
import preflight
import sound

assert Path.cwd().is_relative_to("/tmp") and sys.argv[1].isidentifier()
play.data()
dest = Path("next/work") / sys.argv[1]
dest.mkdir(exist_ok=False)
offset = int(sys.argv[2])
stop = next(e for e in play.events if e["id"] == "stop")
a = 1530 + offset
assert stop["end"] == a + 3 and play.N == a + 47
assert play.cut[a - 1]["id"] == "quote" and play.cut[a]["id"] == "peace"
assert "peace" in play.GLASS
speech = sound.shapes(sound.wav(stop["path"]))
assert len(speech) == stop["end"] - stop["start"]
play.setup(720, 4)
stats = []
for f in [801, *range(a - 2, play.N)]:
    m, g = (play.pose(k, f) for k in "MG")
    hands = preflight.hand_points(m)
    error = max(float(np.linalg.norm(np.subtract(*preflight.grip(hands, f, s)))) for s in (-1, 1))
    gaze = float(np.degrees(np.arccos(preflight.sight(m)[2])))
    assert error < .004 and gaze < 6
    if stop["start"] <= f < stop["end"]:
        jaw, fric, rnd, wide = speech[f - stop["start"]]
        assert np.allclose([g["talk"], g["round"], g["wide"]], [jaw*(1-.35*fric), rnd, wide])
    elif f >= stop["end"]:
        assert not g["talk"]
    image = play.render(f)
    (dest / f"{f}.rgb").write_bytes(image.tobytes())
    if f - offset in (1528,1529,1530,1532,1542,1548,1550,1552,1558,1560,1570,1576):
        image.save(dest / f"{f}.png")
    stats.append(dict(f=f, sha=hashlib.sha256(image.tobytes()).hexdigest(), grip=error, gaze=gaze,
                      gusEye=preflight.sight(g).tolist(), gusChest=g["C"].tolist(), gusTalk=float(g["talk"]),
                      marvTalk=float(m["talk"]), marvBlink=float(m["blink"]), gusBlink=float(g["blink"])))
for field, peak in [("marvTalk", 1542), ("marvBlink", 1550), ("gusBlink", 1558)]:
    assert max(stats[1:], key=lambda row: row[field])["f"] == peak + offset
(dest / "metrics.json").write_text(json.dumps(stats))
print("PASS", a, len(stats), "RGB frames, max grip and gaze", max(r["grip"] for r in stats), max(r["gaze"] for r in stats))
