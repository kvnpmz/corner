"""Reconstruct the mutual sightline from the locked cameras, motion and frame list."""
from pathlib import Path
import json
import numpy as np
import play as p
import preflight
from sound import digest, dump
from storage import output

base = output("out/part9")
v = base / "verification"
movie = output("out/part9.mp4") if output("out/part9.mp4").exists() else base / "candidate.mp4"
sha = digest(movie)
assert sha == json.load(open(base / "detail/frames.json"))["sha256"] == json.load(open(v / "eyes.json"))["movie_sha256"]
p.setup(180, 0)
p.data()


def compare(path, obj):
    assert (json.dumps(obj, indent=1) + "\n").encode() == Path(path).read_bytes(), path
    print("Exact motion data", path)


p.dump = compare
p.log()


def look(actor, i):
    row = p.curves[actor][i]
    yaw, elevation = row[16:18] + [1.3, 7]
    # Positive elevation rotates about negative X in this coordinate system.
    direction = p.rot(*row[6:9]) @ p.rot(-elevation, yaw, 0)[:, 2]
    a = p.eye(row)
    b = p.eye(p.curves["X" if actor == "G" else "G"][i])
    error = np.degrees(np.arccos(np.clip(p.unit(b - a) @ direction, -1, 1)))
    pos, aim, fov = p.lenses[i]
    z = p.unit(aim - pos)
    x = p.unit(np.cross(z, [0, 1, 0]))
    y = p.unit(np.cross(x, z))
    delta = a - pos
    xy = 640 / (np.tan(np.deg2rad(fov * .5)) * (delta @ z)) * np.array([delta @ x, -delta @ y]) + [360, 640]
    return dict(frame=i, actor=actor, at=a.round(7).tolist(), aim=direction.round(7).tolist(),
                distance=round(float(np.linalg.norm(b-a)), 4), angle_error_deg=round(float(error), 5),
                screen_xy=xy.round(2).tolist(), rightward_component=round(float(x @ direction), 5),
                lid=round(float(row[14]), 5))


last = {}
for s in p.shots[-3:]:
    actor = s["visible"][0]
    last[s["id"]] = [look(actor, f) for f in range(s["start"], s["end"])]
    print(s["id"], last[s["id"]][-1])
assert last["meet"][-1]["angle_error_deg"] < 1
assert last["meet"][-1]["rightward_component"] < -.09 and last["lift"][-1]["rightward_component"] > .09
both = [[look(w, f) for w in "GX"] for f in range(p.start["lift"], p.N)]
lock = [pair[0]["frame"] for pair in both if max(r["angle_error_deg"] for r in pair) < .001]
assert lock == list(range(1704, 1711)), lock
for f in lock:
    preflight.sight(p, f)
for f in range(p.start["lift"], p.N):
    preflight.lift(p, f)
print("Mutual", lock)
dump(v / "recognition.json", dict(sha256=sha, last_shots=last, mutual_frames=lock, world_pair=both,
                                  heart=json.load(open("part9/animation.json"))["heart"]))
