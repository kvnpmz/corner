"""Exercise the actual edit checks with an unrelated miniature episode, entirely in a scratch directory."""

from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, sys, os
from types import SimpleNamespace
import numpy as np

root = Path(__file__).resolve().parents[1]
from check import editorial
from sound import schedule, takepath, dump, digest
from encode import encode
from PIL import Image
from scipy.io import wavfile

os.chdir(root)
e = json.loads(Path("part11/performance.json").read_text())
line = next(r for r in e if r["id"] == "seduction")
before = digest(line["path"])
delivery = line.get("delivery", line["text"])
test = schedule(
    "trial",
    [("new-id", line["speaker"], line["text"], "new direction")],
    {"new-id": 3},
    {"new-id": line["take"]},
    deliveries={"new-id": delivery},
)[0]
assert before == test["sha256"] and test["path"] == line["path"] and test["start"] == 3
assert test["text"] == line["text"] and test.get("delivery", test["text"]) == delivery
assert str(takepath(line["voice"], delivery + "!", line["take"], line["engine"])) != line["path"]
assert str(takepath(line["voice"], delivery, "main", line["engine"])) != line["path"]
with TemporaryDirectory(dir="out/part11") as d:
    d = Path(d).resolve()
    ep = d / "mini"
    ep.mkdir()
    out = d / "elsewhere"
    out.mkdir()
    examples = [next(r for r in e if r["id"] == k).copy() for k in ("seduction", "lunch")]
    shots = []
    for k, a, b, vis, live in [
        ("silent", 0, 10, ["G"], []),
        ("look", 10, 40, ["G"], [0]),
        ("turn", 40, 50, ["X"], [1]),
        ("insert", 50, 69, [], [1]),
        ("rest", 69, 70, ["G"], []),
    ]:
        speakers = [examples[i]["speaker"] for i in live]
        shots.append(
            dict(
                id=k,
                start=a,
                end=b,
                visible=vis,
                speakers=speakers,
                lines=[examples[i]["id"] for i in live],
                offscreen=[w for w in speakers if w not in vis],
            )
        )
    art = {w: np.zeros((70, 4)) for w in "GX"}
    for r, start in zip(examples, [10, 40]):
        r["start"] = start
        r.update(startSample=start * 1600, endSample=start * 1600 + r["samples"])
        r["end"] = start + (r["samples"] + 1599) // 1600
        art[r["speaker"]][start : r["end"], 0] = np.linspace(0, 1, r["end"] - start)
    dump(ep / "articulation.json", {w: v.tolist() for w, v in art.items()})
    dump(
        ep / "animation.json",
        dict(columns=["jaw", "blink", "wide", "fric"], actors={w:art[w].tolist() for w in "GX"}),
    )
    cams = [[s["id"], 0, 0, 1, 0, 0, 0, 48] for s in shots for _ in range(s["start"], s["end"])]
    dump(ep / "cameras.json", {"frames": cams})
    o = SimpleNamespace(
        root=root, episode=ep, board=dict(frames=70, shots=shots), events=examples, out=out, count=70
    )
    res = editorial(o)
    assert res["silent_shots"] == ["silent", "rest"] and res["across_cuts"] == ["lunch"]
    print("5 shots, 2 takes, 2 visible actors, offscreen across insert, 2 silent reactions passed")

    def reject():
        try:
            editorial(o)
        except ValueError as exc:
            print("Expected rejection", str(exc))
            return
        raise AssertionError("Failed negative control")

    examples[1]["sha256"] = "stale"
    reject()
    examples[1]["sha256"] = digest(examples[1]["path"])
    shots[3]["lines"] = []
    reject()
    shots[3]["lines"] = ["lunch"]
    cams[-1][0] = "bad"
    dump(ep / "cameras.json", {"frames": cams})
    reject()
    wavfile.write(ep / "mix.wav", 48000, np.zeros((70 * 1600, 2), "f"))
    encode(
        lambda f: Image.new("RGB", (180, 320), (f * 3, 160, 210)),
        out / "proof.mp4",
        180,
        0,
        70,
        ep / "mix.wav",
    )
    assert (out / "proof.mp4").stat().st_size and not (root / "proof.mp4").exists()
prompt = Path("PLAN_NEXT.md").read_text()
for clause in [
    "ordinary chat text",
    "that question alone",
    "End your turn immediately",
    "explicit answer",
    "one question per turn",
    "Silence never",
    "no investigation or background work",
    "inspect the repository",
    "retrieve sessions",
    "read skills",
    "analyze references",
    "plan, prepare a specification or write files",
    "directly in chat",
    "separate autonomous",
]:
    assert clause in prompt, clause
print("Planning interview contract present, isolated preview and take reuse passed")
