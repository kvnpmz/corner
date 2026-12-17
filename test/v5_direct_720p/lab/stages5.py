"""Separate 300-frame diagnostics on the V5 copy, after the C session's stages.py.

Meshes are prepared first, then drawing with RGB readback and the unchanged encoder are timed
apart, three times each, then once together.  CORNER_SUPERSAMPLE=1 measures V4's size in the
same code.  Frames and movies are checked outside the clocks.  The stages overlap in a live
movie, and after the first few seconds the package is at its sustained power limit.
"""
import json
import os
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from time import perf_counter as now

import benchmark as b
import table_render as t
from storage import output
from table_render import encode, play, sound

name = sys.argv[1]
assert name.isidentifier()
dest = output(t.OUT / "verification/v5" / name)
dest.mkdir(parents=True)
n = 300
v4_size = bool(os.getenv("CORNER_SUPERSAMPLE"))
before = t.sources()
v4 = json.loads((b.ROOT / "reference/result.json").read_text())["frames"][:n]
if v4_size:
    ref, movie = v4, b.TEN_MOVIE
else:
    audit = json.loads((t.OUT / "verification/v5/a_fast_r2/result.json").read_text())
    ref, movie = audit["frames"], audit["movie"]
t.verify()
t.packed.mesh_type()
play.make_cast(reuse_maps=True)
times = {}
with ExitStack() as stack:
    copies = []
    start = now()
    for f, layers, common in t._scenes(stack, 3, n):
        for layer in layers:
            layer["mesh"] = {k: v.copy() for k, v in layer["mesh"].items()}
        copies.append((f, layers, common))
    times["mesh_workers_including_extra_copy"] = now() - start
for f, layers, common in copies:
    assert [b.meshes(layer["mesh"]) for layer in layers] == v4[f]["mesh"]
s = play.open_stage(720, 4)
assert s.tiled and s.ctx.error == "GL_NO_ERROR"
assert (s.w, s.h) == ((1080, 1920) if v4_size else (720, 1280))


def scenes():
    return ((f, list(layers), common) for f, layers, common in copies)


def render():
    start = now()
    images = [im for f, im in t.images(s, scenes(), 3, packed_rgb=True)]
    s.ctx.finish()
    times.setdefault("draw_and_rgb", []).append(now() - start)
    assert len(images) == n and s.ctx.error == "GL_NO_ERROR"
    for i, im in enumerate(images):
        assert im.minimum == ref[i]["luma"] and b.sha(im.tobytes()) == ref[i]["rgb"]
    return images


with tempfile.TemporaryDirectory(dir=dest) as tmp:
    for trial in range(3):
        frames = render()
        path = Path(tmp) / f"test{trial}.mp4"
        start = now()
        encode.encode(frames.__getitem__, path, 720, 0, n, "audio/part15/mix.wav")
        times.setdefault("ffmpeg_from_rgb", []).append(now() - start)
        assert sound.digest(path) == movie
        del frames
    start = now()
    path = Path(tmp) / "together.mp4"
    lows = t._encode(t.images(s, scenes(), 3, packed_rgb=True), encode.encode, path, 720, n)
    times["both_with_prepared_meshes"] = now() - start
    assert sound.digest(path) == movie and lows == [r["luma"] for r in ref]
times["median_draw_and_rgb"] = median(times["draw_and_rgb"])
times["median_ffmpeg_from_rgb"] = median(times["ffmpeg_from_rgb"])
print(times)
assert t.sources() == before
sound.dump(dest / "stages.json", dict(seconds=times, frames=n, movie=movie, internal=[s.w, s.h],
                                      device=s.ctx.info["GL_RENDERER"]))
