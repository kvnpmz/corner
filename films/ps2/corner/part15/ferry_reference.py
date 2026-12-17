"""Reference side of the ferry proof: the Afterrain V4 study renders its own ferry shot.

Run with the project Python and the study's OpenCV, never through `part15/run`:

    /workspace/venv/bin/python3 -B part15/ferry_reference.py

The study's source is imported read-only and its `render.frame` is used exactly as written.
For each frame this keeps what the engine side needs to redraw the same scene (meshes, camera
and uniforms from the study's own functions) and what it is judged against (the lit frame
before finishing, the finished 1080 frame and the delivered 720 frame).  Everything is written
under `out/part15`; nothing is written to the study.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = Path("/workspace/test/afterrain/v4")
sys.path.insert(0, str(V4 / "src"))
import cv2 as cv  # noqa: E402
import numpy as np  # noqa: E402

import actor  # noqa: E402
import art  # noqa: E402
import deck  # noqa: E402
import motion  # noqa: E402
import render  # noqa: E402
from model import Mesh, sat  # noqa: E402

FRAMES = 180
KEEP = (0, 37, 98, 179)
out = ROOT / "out/part15/tmp/ferry"
out.mkdir(parents=True, exist_ok=True)
for module in (actor, art, deck, motion, render):
    assert Path(module.__file__).resolve().parent == V4 / "src", module


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def scene(f):
    """What `render.frame` builds for frame f, from the same calls."""
    t = f / 30
    dynamic = Mesh()
    a = actor.draw(dynamic, t, False)
    deck.move(dynamic, t)
    eye, aim, fovy = deck.camera(t)
    uniforms = dict(
        cabin=0, anchor=a["S"], speech=a["talk"], cup=motion.mug(t),
        leftBoot=a["P"]["foot.L"], rightBoot=a["P"]["foot.R"], time=t, mode=0,
    )
    return dynamic.pack(), dict(eye=eye, aim=aim, fovy=fovy), uniforms


library = art.library()
maps = {}
for name, im in library.items():
    pixels = np.uint8(sat(im[::-1] * 0.5) * 255 + 0.5)
    np.save(out / f"map-{name}.npy", im)
    maps[name] = dict(shape=list(im.shape), dtype=str(im.dtype), image=digest(im), pixels=digest(pixels))

fixed = Mesh()
deck.make(fixed)
np.savez(out / "set.npz", **fixed.pack())

lit = {}
seconds = dict(finish=0.0, frame=0.0, reduce=0.0)
finish = render.finish


def watched(a, f):
    lit["raw"] = a.copy()
    start = time.perf_counter()
    result = finish(a, f)
    seconds["finish"] += time.perf_counter() - start
    return result


render.finish = watched
frame = render.build(1080, False)
frames = {}
for f in range(FRAMES):
    mesh, camera, uniforms = scene(f)
    again = scene(f)[0]
    assert mesh.keys() == again.keys() and all(np.array_equal(mesh[k], again[k]) for k in mesh)
    start = time.perf_counter()
    full = frame(f)
    seconds["frame"] += time.perf_counter() - start
    start = time.perf_counter()
    small = cv.resize(full, (720, 1280), interpolation=cv.INTER_AREA)
    seconds["reduce"] += time.perf_counter() - start
    raw = lit["raw"]
    assert raw.shape == (1920, 1080, 3) and raw.dtype == np.float32
    np.savez(
        out / f"scene-{f:03d}.npz",
        **{"mesh:" + k: v for k, v in mesh.items()},
        **{"camera:" + k: np.asarray(v, dtype=float) for k, v in camera.items()},
        **{"uniform:" + k: np.asarray(v) for k, v in uniforms.items()},
    )
    np.save(out / f"full-{f:03d}.npy", full)
    np.save(out / f"small-{f:03d}.npy", small)
    if f in KEEP:
        np.save(out / f"raw-{f:03d}.npy", raw.astype(np.float16))
        assert np.array_equal(raw.astype(np.float16).astype(np.float32), raw)
    frames[str(f)] = dict(
        raw=digest(raw), full=digest(full), small=digest(small),
        triangles=int(sum(len(v) for v in mesh.values()) // 3),
    )
    if f % 30 == 0:
        print(f, frames[str(f)]["full"][:12], flush=True)

report = dict(
    study=str(V4), frames=frames, maps=maps, kept=list(KEEP),
    opencv=cv.__version__, ipp=bool(cv.ipp.useIPP()), numpy=np.__version__,
    seconds_per_frame={k: v / FRAMES for k, v in seconds.items()},
    set_triangles=int(sum(len(v) for v in fixed.pack().values()) // 3),
)
(ROOT / "out/part15/verification/ferry-reference.json").write_text(json.dumps(report, indent=1) + "\n")
print("RESULT ferry reference", FRAMES, "frames; processor finishing %.1f ms a frame" % (1000 * seconds["finish"] / FRAMES))
