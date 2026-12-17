"""V6 with the map lookup taken at the pixel's four sample points, as frames or as a movie.

Usage, through lab/run v6 NAME ../lab/trial7.py @ frames|movie|loop [taps4|taps2]

V6 runs the light shader once per pixel, so a painted map is read at one point of the pixel
where V5 read it at four.  The lookup snaps toward texel centres, which is the look's crisp
texel, and one snapped read per pixel moves in small steps when a surface drifts slowly.
taps4 reads the map at the four sample points of the pixel and averages, inside the once per
pixel shader.  taps2 reads two of them.  Nothing else is shaded more than once.

frames   keeps the 300 frames in frames.rgb, untimed.
movie    the production call on the clocks of live6.py.  With no switch it must give V6's movie.
loop     the frame loop alone, four times, as where5.py times it: drawing with packed RGB
         readback and no encoder, with the card's busy time from this process's DRM record.

The shader is changed in a private copy that is removed once the stage is open.
"""
from time import perf_counter as now
start = now()
import ctypes
import hashlib
import json
import shutil
import sys
import os
import tempfile
from contextlib import ExitStack
from pathlib import Path
from time import process_time

import look
import table_render as t
from storage import output
from table_render import play

name, mode, *switches = sys.argv[1:]
assert name.isidentifier() and mode in ("frames", "movie", "loop") and set(switches) <= {"taps4", "taps2"} and len(switches) < 2
V6 = "0733c0d94135705dd7a5fb0c810b4d901ace6029941c06b82084c09b2d69dd2f"
SPOTS = [(-0.125, -0.375), (0.375, -0.125), (-0.375, 0.125), (0.125, 0.375)]
OLD = """vec3 mapAt(sampler2D t,vec2 coord) {
    vec2 res=vec2(textureSize(t,0));
    vec2 a=coord*res-.5;
    vec2 at=(floor(a)+smoothstep(.105,.895,fract(a))+.5)/res;
    return textureGrad(t,at,dFdx(coord),dFdy(coord)).rgb*2.;
}
"""
NEW = """const vec2 SPOT[4]=vec2[4](%s);
vec3 mapAt(sampler2D t,vec2 coord) {
    vec2 res=vec2(textureSize(t,0));
    vec2 dx=dFdx(coord),dy=dFdy(coord);
    vec3 sum=vec3(0.);
    for(int i=0;i<4;i+=STEP){
        vec2 a=(coord+dx*SPOT[i].x+dy*SPOT[i].y)*res-.5;
        vec2 at=(floor(a)+smoothstep(.105,.895,fract(a))+.5)/res;
        sum+=textureGrad(t,at,dx,dy).rgb;
    }
    return sum*(.5*float(STEP));
}
""" % ",".join(f"vec2({x},{y})" for x, y in SPOTS)
dest = output(t.OUT / "verification/v6" / name)
dest.mkdir(parents=True)
original = t.sources()
t.verify()
stage = play.open_stage


def open_stage(width, samples):
    if not switches:
        return stage(width, samples)
    folder = Path(tempfile.mkdtemp(dir=dest))
    for path in look.HERE.glob("*.glsl"):
        shutil.copy(path, folder)
    light = (folder / "light.glsl").read_text()
    assert light.count(OLD) == 1
    step = 1 if switches == ["taps4"] else 3
    (folder / "light.glsl").write_text(light.replace(OLD, NEW.replace("STEP", str(step))))
    home, look.HERE = look.HERE, folder
    try:
        return stage(width, samples)
    finally:
        look.HERE = home
        shutil.rmtree(folder)


digests = []


def dump(render, out, w, first, end, mix):
    with open(out, "wb") as handle:
        for f in range(first, end):
            data = render(f).tobytes()
            digests.append(hashlib.sha256(data).hexdigest())
            handle.write(data)


def card_ns():
    clients = {}
    for fd in Path("/proc/self/fd").iterdir():
        try:
            if not os.readlink(fd).startswith("/dev/dri/"):
                continue
            text = (Path("/proc/self/fdinfo") / fd.name).read_text()
        except OSError:
            continue
        rows = dict(line.split(":", 1) for line in text.splitlines() if ":" in line)
        if "drm-client-id" in rows:
            clients[int(rows["drm-client-id"])] = int(rows.get("drm-engine-render", "0 ns").split()[0])
    return sum(clients.values())


def loops():
    t.packed.mesh_type()
    play.make_cast(reuse_maps=True)
    with ExitStack() as stack:
        copies = []
        for f, layers, common in t._scenes(stack, 3, 300):
            for layer in layers:
                layer["mesh"] = {k: v.copy() for k, v in layer["mesh"].items()}
            copies.append((f, layers, common))
    s = play.open_stage(720, 4)
    rows = []
    for _ in range(4):
        wall, cpu, card = now(), process_time(), card_ns()
        count = sum(1 for _ in t.images(s, ((f, list(layers), common) for f, layers, common in copies), 3, packed_rgb=True))
        s.ctx.finish()
        rows.append(dict(wall=now() - wall, cpu=process_time() - cpu, card=(card_ns() - card) / 1e9))
        assert count == 300
    return s, rows


play.open_stage = open_stage
before = now()
timed = None
if mode == "loop":
    s, timed = loops()
    mins, w = [0] * 300, 3
elif mode == "frames":
    s, mins, w = t.render_movie(dest / "frames.rgb", 720, 4, count=300, encoder=dump, packed_rgb=True)
else:
    s, mins, w = t.render_movie(dest / "ten.mp4", 720, 4, count=300)
stop = now()
gl = ctypes.CDLL("libGL.so.1")
gl.glIsEnabled.restype = ctypes.c_ubyte
assert w == 3 and len(mins) == 300 and t.sources() == original
assert s.once and s.samples == 4 and (s.w, s.h) == (720, 1280) and s.tiled and s.ctx.error == "GL_NO_ERROR"
assert not gl.glIsEnabled(play.GL_SAMPLE_SHADING)
s.many.use()
spot = (ctypes.c_float * 2)()
found = []
for i in range(4):
    gl.glGetMultisamplefv(0x8E50, i, spot)
    found.append((round(spot[0] - 0.5, 4), round(spot[1] - 0.5, 4)))
assert s.ctx.error == "GL_NO_ERROR"
record = dict(mode=mode, switches=switches, elapsed=stop - before, with_imports_and_gates=stop - start, frames=300,
              sample_points=found, sample_points_as_assumed=sorted(found) == sorted(SPOTS))
if timed:
    record["loops"] = timed
elif mode == "movie":
    record["sha256"] = t.sound.digest(dest / "ten.mp4")
    record["bytes"] = (dest / "ten.mp4").stat().st_size
    assert switches or record["sha256"] == V6
elif mode == "frames":
    record["frame_digests"] = digests
print({k: v for k, v in record.items() if k != "frame_digests"})
(dest / "result.json").write_text(json.dumps(dict(record, minimumLuma=mins)))
