"""Time the live table test and compare the actual frames handed to the protected encoder.

The reference is the table test from the renderer lit at 720 x 1280 and shaded once per pixel,
recorded in REFERENCE with the delivery encode. The first look test, lit at 1080 x 1920, stays
in `reference` and `out/part15/look`.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter as now

start = now()
import numpy as np
import table_render as table
from table_render import play, presets, sound, OUT, HERE, sources
from readings import V
from storage import output

ROOT = V / "speed"
REFERENCE = ROOT / "reference_720"
MOVIE = REFERENCE / "table.mp4"
MASTER = json.loads(MOVIE.with_name("render.json").read_text())
TEN_MOVIE = "4aa2c6e8932e7c0f401c6b8bf29e2260426c4bde694979332bd37c4c5dbcf132"
TEN_DECODED = "99f1bbd6ebb51b8b24fedaceaf88237be1fdd9d001c00a6f8d1425a044f2ae2f"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(movie, count=309):
    args = ["ffmpeg", "-v", "error", "-i", movie, "-map", "0:v", "-f", "framehash", "-hash", "sha256", "-"]
    frames = [
        line for line in subprocess.check_output(args, text=True).splitlines() if not line.startswith("#")
    ]
    assert len(frames) == count
    return frames


def meshes(packed):
    return [[name, len(v) // 3, sha(np.ascontiguousarray(v))] for name, v in packed.items()]


def measure(name, workers, depth, audit, *, ten=False):
    """Exercise the same render_movie and presets.encode as the live look build."""
    from inspect import getfile
    import shutil

    assert name.isidentifier() and 0 <= workers <= 8 and 1 <= depth <= 4
    dest = output(ROOT / name)
    dest.mkdir()
    base = json.loads((REFERENCE / "result.json").read_text())
    assert sound.digest(MOVIE) == MASTER["movie"] == base["movie"]
    assert play.ENGINE == HERE.parent / "engine"
    original = sources()
    for p in play.ENGINE.glob("*.py"):
        if p.stem in sys.modules:
            assert Path(getfile(sys.modules[p.stem])).resolve() == p
    expected = TEN_MOVIE if ten else base["movie"]
    record = dict(sources=original, original=expected, workers=workers, depth=depth, audit=audit)
    times = record["seconds"] = dict(imports=now() - start)
    t = now()
    table.verify()
    assert play.N == len(base["frames"]) == 309
    times["gates"] = now() - t
    count = 300 if ten else play.N
    rows = record["frames"] = [dict(f=i) for i in range(count)]
    movie = dest / "table.mp4"
    shutil.copyfile(MOVIE.with_suffix(".srt"), movie.with_suffix(".srt"))

    def timed(render, *args):
        def checked(f):
            t0 = now()
            im = render(f)
            rows[f]["wait_image"] = now() - t0
            rows[f]["rgb"] = sha(im.tobytes())
            return im

        times["before_encode"] = now() - start
        t0 = now()
        presets.encode(checked, *args, mode="benchmark")
        times["encode"] = now() - t0

    def inspect_scene(scene):
        frame, layers, _ = scene
        rows[frame]["mesh"] = [meshes(layer["mesh"]) for layer in layers]
        return scene

    scope, minima, actual = table.render_movie(
        movie, 720, 4, workers, depth, encoder=timed, observe=inspect_scene if audit else None,
        packed_rgb=True, count=count,
    )
    times["total"] = now() - start
    record["workers"] = actual
    record.update(reused_maps=scope.reused_maps, tiled=scope.tiled,
                  mesh=table.packed.mesh_type().__name__,
                  packed_rgb=table.packed.library() is not None and scope.ctx.version_code >= 450)
    record.update(device=scope.ctx.info["GL_RENDERER"], driver=scope.ctx.info["GL_VERSION"])
    assert "Iris" in record["device"] and "Xe" in record["device"]
    assert (scope.w, scope.h, scope.samples) == (720, 1280, 4)
    assert scope.small is None and [tex.samples for tex in scope.spread] == [4, 4]
    import ctypes

    GL_SAMPLE_SHADING = 0x8C36
    gl = ctypes.CDLL("libGL.so.1")
    gl.glIsEnabled.restype = ctypes.c_ubyte
    assert scope.once and scope.taps == 4 and not gl.glIsEnabled(GL_SAMPLE_SHADING)
    record["map_taps"] = scope.taps
    assert original == sources()
    for row, value in zip(rows, minima, strict=True):
        row["luma"] = value
    presets.delivery(movie)
    record["movie"] = sound.digest(movie)
    assert decode(MOVIE) == base["decoded"]
    record["decoded"] = decode(movie, count)
    diffs = record["differences"] = {}
    if audit:
        record["room"] = [[k, vao.vertices // 3, sha(buf.read())] for k, vao, buf in play.fixed]
        record["textures"] = {k: sha(tx.read()) for k, tx in scope.atlas.items()}
        assert record["room"] == base["room"] and record["textures"] == base["textures"]
    for field in ("rgb", "mesh", "luma") if audit else ("rgb", "luma"):
        diffs[field] = [
            i for i, (x, y) in enumerate(zip(rows, base["frames"][:count], strict=True)) if x[field] != y[field]
        ]
    if ten:
        decoded = sha("\n".join(record["decoded"]).encode())
        diffs["decoded"] = [] if decoded == TEN_DECODED else [decoded]
    else:
        diffs["decoded"] = [
            i for i, (x, y) in enumerate(zip(record["decoded"], base["decoded"], strict=True)) if x != y
        ]
    sound.dump(dest / "result.json", record)
    assert scope.ctx.error == "GL_NO_ERROR"
    assert actual == workers, f"Requested {workers} workers, ran with {actual}"
    assert not any(diffs.values()), diffs
    assert minima == MASTER["minimumLuma"][:count]
    assert record["movie"] == expected
    sound.dump(
        dest / "render.json",
        dict(
            renderer=record["device"],
            meshWorkers=actual,
            readbacks=depth,
            msaa=scope.samples,
            internalWidth=scope.w,
            perSampleShading=False,
            mapTaps=scope.taps,
            preset="fast",
            minimumLuma=minima,
            width=720,
            frames=count,
            movie=record["movie"],
            sources=original,
        ),
    )
    print("PASS", name, times["total"], "seconds", record["movie"])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("workers", type=int, nargs="?", default=table.WORKERS)
    parser.add_argument("depth", type=int, nargs="?", default=table.READBACKS)
    parser.add_argument("mode", choices=("timed", "audit", "ten", "ten_audit"), nargs="?", default="timed")
    args = parser.parse_args()
    measure(args.name, args.workers, args.depth, args.mode.endswith("audit"), ten=args.mode.startswith("ten"))
