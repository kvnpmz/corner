"""Small generated scenes. Run with only the engine, without cast assets, files or EGL."""
from contextlib import ExitStack

from hypothesis import strategies as st
import numpy as np

import directions
from gestures import SPEECH, require


def scene_cases():
    return st.fixed_dictionaries(dict(
        lines=st.integers(0, 2), length=st.integers(1, 24), gap=st.integers(0, 12),
        offset=st.integers(0, 1599), move=st.sampled_from(["ease", "linear"]),
        angle=st.integers(20, 85), lead=st.integers(0, 5), hidden=st.booleans(),
        gesture=st.sampled_from(["nod", "glance", "lean", "expression"]),
    ))


def trial(case, validate):
    """Test known frames and values independently of the cue resolver."""
    length, count, offset = case["length"], case["lines"], case["offset"]
    cut = length + case["gap"]
    last = cut + length
    n = last + 32
    events = []
    for key, speaker, start in [("a", "X", 0), ("b", "Y", cut)][:count]:
        begin, end = start * 1600 + offset, (start + length) * 1600
        events.append(dict(id=key, speaker=speaker, start=start, end=start + length,
                           startSample=begin, endSample=end, samples=end - begin))
    at = [cut, f'line.a.end+{case["gap"]}', "line.b.start"][count]
    tail = "line.b.end+32" if count == 2 else n
    eye = [0, 1, 4, 0, 1, 0, case["angle"]]
    to = [2, 1, 3, 0, 1, 0, 52]
    scene = dict(version=1, end=tail, actors={"X": {}, "Y": {}},
                 cameras={"one": eye, "move": {"from": eye, "to": to, "curve": case["move"]}},
                 shots=[dict(id="first", at=0, camera="one", visible=[] if case["hidden"] else ["X"]),
                        dict(id="second", at=at, camera="move", visible=["X"])],
                 actions=[
                     ["wait", "X", "almost", f"shot.second.start+{length + 9}"],
                     ["blink", "X", "blink", "cue.wait.peak+4"],
                     ["look", "Y", "turn", "cue.wait.peak", dict(lead=case["lead"], eyes=[8, 1], rise=4)],
                     ["beat", "X", case["gesture"], "cue.blink.peak", dict(rise=3, fall=4)],
                     ["rest", "Y", "settle", "shot.second.end-1", dict(rise=4)],
                 ])
    plan = directions.resolve_scene(scene, events)
    board, beats, _ = plan
    validate(board, events)
    require(board["frames"] == n and [s["start"] for s in board["shots"]] == [0, cut],
            "cut", "lost the line or changed the tail")
    require(board["shots"][1]["offscreen"] == (["Y"] if count == 2 else []),
            "second", "offscreen speaker mismatch")
    cameras = directions.camera_frames(scene, board)
    require(len(cameras) == n and cameras[cut-1] == ["first", *eye]
            and cameras[cut] == ["second", *eye] and cameras[-1] == ["second", *to],
            "move", "camera endpoints or cut drifted")
    t = np.linspace(0, 1, n-cut)
    if case["move"] == "ease":
        t = 3*t**2 - 2*t**3
    require(np.allclose([r[1] for r in cameras[cut:]], 2*t), "move", "camera interpolation drifted")
    art = {k: np.zeros((n, 4)) for k in scene["actors"]}
    for e in events:
        art[e["speaker"]][e["start"]:e["end"]] = [.6, .3, .2, .1]
    result = directions.animate(scene, events, plan, art)
    columns = result["columns"]
    for k, rows in result["actors"].items():
        require(np.array_equal(np.asarray(rows)[:, [columns.index(c) for c in SPEECH]], art[k]),
                k, "gesture changed recorded speech")
    x, y = (np.array(result["actors"][k]) for k in "XY")
    peak = last + 9
    require(beats["wait"]["start"] == last and beats["blink"]["peak"] == peak+4
            and np.argmax(result["silent"]["X"]) == peak and np.argmax(x[:, columns.index("blink")]) == peak+4,
            "reaction", "silent reply or blink lost its anchor")
    require(y[peak, columns.index("yaw")] == 18 and np.argmax(y[:, columns.index("gazeX")]) == peak-case["lead"]
            and y[-1, columns.index("bx")] == -3, "look", "eye lead, head turn or held pose drifted")
    control, value = {"nod": ("pitch", 6), "glance": ("gazeX", 12),
                      "lean": ("bx", 4), "expression": ("brow", .4)}[case["gesture"]]
    require(x[peak+4, columns.index(control)] == value and x[peak+8, columns.index(control)] == 0,
            "beat", "gesture missed its peak or recovery")


def _geometry(frame, batch):
    vertices = np.full((1 + frame % 3, 12), frame, dtype=np.float32)
    return [dict(mesh={"one": vertices, "two": -vertices})]


def order(case):
    """Run the actual worker slots and encoder queue with frame-labelled geometry, before EGL."""
    import movie

    first, count = case["first"], case["count"]
    end = first + count
    reason = movie._fallback()
    require(not reason, "workers", f"cannot safely start movie workers ({reason})")
    stats = dict(peakVertices=0, sharedFrames=0, nativeBatches=0)
    with ExitStack() as stack:
        frames = movie._scenes(stack, _geometry, movie.Mesh, range(first, end),
                               min(count, movie.WORKERS), stats)

        def payloads():
            for f, layers in frames:
                mesh = layers[0]["mesh"]
                require(np.all(mesh["one"] == f) and np.all(mesh["two"] == -f)
                        and len(mesh["one"]) == 1 + f % 3, f, "worker slot corruption")
                yield f, int(mesh["one"][0, 0])

        def consume(take):
            for f in range(first, end):
                require(take(f) == f, f, "encoder received the wrong picture")

        movie._encode(payloads(), consume, first, end)
    require(stats["sharedFrames"] == count, "workers", "shared frames missing")


def generated(checks, validate):
    start = checks.count
    checks.property("direct.scene", scene_cases(), lambda case: trial(case, validate), budget=64)
    scenes = checks.count - start
    if checks.args.deep or "direct.order" in checks.saved:
        checks.property("direct.order", st.fixed_dictionaries(dict(
            first=st.integers(0, 1750), count=st.integers(1, 24))), order, budget=1,
            external=True, required=[dict(first=11, count=17), dict(first=1633, count=5),
                                     dict(first=1598, count=2)])
    return scenes
