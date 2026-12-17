"""Record the reference that part15/benchmark.py compares against, for the renderer lit at 720 x 1280.

    sh part15/run PATH/reference.py reference_720

Renders the 309-frame table test once through the tree's own render_movie and encode.encode, with
three mesh workers and three readbacks, and keeps what the benchmark's audit compares: each
frame's RGB, vertex batches and minimum luma, the room, the maps, the movie and its decoded
frames.  The vertex batches, the room and the maps must equal those of the first reference, lit
at 1080 x 1920, because the change is on the card alone.  The folder must not exist.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import presets
import table_render as table
from table_render import play, encode, sound, OUT, sources
from readings import V
from storage import output


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(movie, count):
    args = ["ffmpeg", "-v", "error", "-i", movie, "-map", "0:v", "-f", "framehash", "-hash", "sha256", "-"]
    frames = [line for line in subprocess.check_output(args, text=True).splitlines() if not line.startswith("#")]
    assert len(frames) == count
    return frames


def meshes(packed):
    return [[name, len(v) // 3, sha(np.ascontiguousarray(v))] for name, v in packed.items()]


def main(name):
    assert name.isidentifier()
    dest = output(V / "speed" / name)
    dest.mkdir()
    first = json.loads((V / "speed/reference/result.json").read_text())
    original = sources()
    table.verify()
    assert play.N == len(first["frames"]) == 309
    rows = [dict(f=i) for i in range(play.N)]
    movie = dest / "table.mp4"

    def hashed(render, *args):
        def checked(f):
            im = render(f)
            rows[f]["rgb"] = sha(im.tobytes())
            return im

        encode.encode(checked, *args)

    def inspect_scene(scene):
        frame, layers, _ = scene
        rows[frame]["mesh"] = [meshes(layer["mesh"]) for layer in layers]
        return scene

    scope, minima, workers = table.render_movie(
        movie, 720, 4, 3, 3, encoder=hashed, observe=inspect_scene, packed_rgb=True
    )
    assert workers == 3 and original == sources() and scope.ctx.error == "GL_NO_ERROR"
    assert (scope.w, scope.h, scope.samples, scope.once, scope.taps, scope.tiled) == (720, 1280, 4, True, 4, True)
    for row, value in zip(rows, minima, strict=True):
        row["luma"] = value
    record = dict(sources=original, frames=rows)
    record["room"] = [[k, vao.vertices // 3, sha(buf.read())] for k, vao, buf in play.fixed]
    record["textures"] = {k: sha(tx.read()) for k, tx in scope.atlas.items()}
    record.update(device=scope.ctx.info["GL_RENDERER"], driver=scope.ctx.info["GL_VERSION"])
    assert record["room"] == first["room"] and record["textures"] == first["textures"]
    assert [r["mesh"] for r in rows] == [r["mesh"] for r in first["frames"]]
    presets.delivery(movie)
    record["movie"] = sound.digest(movie)
    record["decoded"] = decode(movie, play.N)
    record["first_reference"] = dict(
        movie=first["movie"],
        same=["mesh", "room", "textures"],
        rgb_frames_differing=sum(a["rgb"] != b["rgb"] for a, b in zip(rows, first["frames"], strict=True)),
        luma_frames_differing=sum(a["luma"] != b["luma"] for a, b in zip(rows, first["frames"], strict=True)),
    )
    sound.dump(dest / "result.json", record)
    sound.dump(
        dest / "render.json",
        dict(
            renderer=record["device"],
            meshWorkers=workers,
            readbacks=3,
            msaa=scope.samples,
            internalWidth=scope.w,
            perSampleShading=False,
            mapTaps=scope.taps,
            preset="fast",
            minimumLuma=minima,
            width=720,
            frames=play.N,
            movie=record["movie"],
            sources=original,
        ),
    )
    shutil.copyfile(OUT / "look/table.srt", movie.with_suffix(".srt"))
    shutil.copyfile(__file__, dest / "record.py")
    print("PASS reference", name, record["movie"], record["first_reference"])


if __name__ == "__main__":
    main(sys.argv[1])
