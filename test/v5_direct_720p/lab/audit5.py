"""Render the 300 frames once on the V5 copy and keep what the comparison needs.

Every pre-encode RGB frame is hashed (and written out with --frames).  Each frame's vertex
batches, the room and the 28 uploaded maps are compared with the V4 reference audit, so a
difference in rigging, animation, geometry or materials would show here.  Cameras and shader
uniforms are hashed for comparison between two runs of this script.  Nothing here is timed.
"""
import ctypes
import json
import os
import sys

import numpy as np

import benchmark as b
import table_render as t
from storage import output
from table_render import encode, play, sound

name = sys.argv[1]
assert name.isidentifier()
keep = "--frames" in sys.argv
dest = output(t.OUT / "verification/v5" / name)
dest.mkdir(parents=True)
base = json.loads((b.ROOT / "reference/result.json").read_text())
original = t.sources()
t.verify()
count = 300
rows = [dict(f=i) for i in range(count)]
raw = open(dest / "frames.rgb", "wb") if keep else None


def plain(value):
    return np.asarray(value, dtype=np.float64).tolist()


def audited(render, *args):
    def checked(f):
        image = render(f)
        data = image.tobytes()
        rows[f]["rgb"] = b.sha(data)
        if raw:
            raw.write(data)
        return image

    encode.encode(checked, *args)


def inspect_scene(scene):
    frame, layers, common = scene
    rows[frame]["mesh"] = [b.meshes(layer["mesh"]) for layer in layers]
    state = dict(
        common={k: plain(v) for k, v in sorted(common.items())},
        layers=[{k: plain(v) for k, v in sorted(layer["uniforms"].items())} for layer in layers],
        bind=[sorted(layer["bind"].items()) for layer in layers],
        lens=[plain(part) for part in play.lenses[frame]],
    )
    rows[frame]["state"] = b.sha(json.dumps(state, sort_keys=True).encode())
    return scene


movie = dest / "ten.mp4"
scope, minima, workers = t.render_movie(
    movie, 720, 4, encoder=audited, observe=inspect_scene, packed_rgb=True, count=count
)
if raw:
    raw.close()
gl = ctypes.CDLL("libGL.so.1")
shading = ctypes.c_float()
gl.glGetFloatv(0x8C37, ctypes.byref(shading))
gl.glIsEnabled.restype = ctypes.c_ubyte
assert workers == 3 and original == t.sources() and scope.ctx.error == "GL_NO_ERROR"
assert gl.glIsEnabled(0x8C36) and shading.value == 1.0
for row, value in zip(rows, minima, strict=True):
    row["luma"] = value
room = [[k, vao.vertices // 3, b.sha(buf.read())] for k, vao, buf in play.fixed]
textures = {k: b.sha(tx.read()) for k, tx in scope.atlas.items()}
reference = base["frames"][:count]
against_v4 = dict(
    mesh_frames_differing=[i for i, (x, y) in enumerate(zip(rows, reference, strict=True)) if x["mesh"] != y["mesh"]],
    rgb_frames_differing=sum(x["rgb"] != y["rgb"] for x, y in zip(rows, reference, strict=True)),
    luma_frames_differing=sum(x["luma"] != y["luma"] for x, y in zip(rows, reference, strict=True)),
    room_equal=room == base["room"],
    textures_equal=textures == base["textures"],
    texture_count=len(textures),
    movie_equal=sound.digest(movie) == b.TEN_MOVIE,
)
record = dict(
    name=name,
    mode="v4 size" if os.getenv("CORNER_SUPERSAMPLE") else "v5",
    untiled_requested=bool(os.getenv("CORNER_UNTILED")),
    internal=[scope.w, scope.h],
    delivered=list((scope.small or scope.final)[1][0].size),
    msaa=scope.samples,
    min_sample_shading=shading.value,
    tiled=scope.tiled,
    compact_room=len(scope.shaders) > 1,
    reused_maps=scope.reused_maps,
    mesh=t.packed.mesh_type().__name__,
    device=scope.ctx.info["GL_RENDERER"],
    driver=scope.ctx.info["GL_VERSION"],
    movie=sound.digest(movie),
    decoded=b.sha("\n".join(b.decode(movie, count)).encode()),
    against_v4=against_v4,
    frames=rows,
    room=room,
    textures=textures,
    sources=original,
)
sound.dump(dest / "result.json", record)
assert not against_v4["mesh_frames_differing"] and against_v4["room_equal"] and against_v4["textures_equal"]
if record["mode"] == "v4 size":
    assert not against_v4["rgb_frames_differing"] and not against_v4["luma_frames_differing"]
    assert against_v4["movie_equal"] and record["decoded"] == b.TEN_DECODED
print("PASS", name, {k: v for k, v in record.items() if k not in ("frames", "room", "textures", "sources")})
