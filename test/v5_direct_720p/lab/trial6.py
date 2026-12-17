"""A whole V5 movie with trial switches, on the clocks of live5.py.

Usage, through lab/run v5 NAME ../lab/trial6.py @ [pixel] [taps18] [preset=NAME] [crf=N] [workers=N]

pixel        the light pass runs once per pixel at a covered point of the pixel (centroid)
             instead of once per sample.  Coverage stays four samples.  See where5.py.
taps18       contact shading takes every other one of its 36 taps.
preset=NAME  the libx264 preset in place of fast.  Nothing else in the encoder command changes.
crf=N        the libx264 rate factor in place of 15.
workers=N    mesh worker processes in place of three.  The meshes do not depend on the count.

With no switch this is live5.py and must give V5's movie.  The shaders are changed in a private
copy that is removed again once the stage is open.  The V5 sources stay as they are.
"""
from time import perf_counter as now
start = now()
import ctypes
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import look
import table_render as t
from storage import output
from benchmark import TEN_MOVIE, MASTER
from table_render import encode, play

name, *switches = sys.argv[1:]
assert name.isidentifier()
pixel, taps18 = "pixel" in switches, "taps18" in switches
preset = next((s.split("=")[1] for s in switches if s.startswith("preset=")), "fast")
crf = next((s.split("=")[1] for s in switches if s.startswith("crf=")), "15")
workers = int(next((s.split("=")[1] for s in switches if s.startswith("workers=")), 3))
assert set(switches) <= {"pixel", "taps18", f"preset={preset}", f"crf={crf}", f"workers={workers}"}
V5 = "bdb879c5706d44df9cccee09d9d37b190ed949ff2f75644297a22ddc93f473ac"
dest = output(t.OUT / "verification/v5" / name)
dest.mkdir(parents=True)
original = t.sources()
t.verify()
stage = play.open_stage


def open_stage(width, samples):
    if not (pixel or taps18):
        return stage(width, samples)
    folder = Path(tempfile.mkdtemp(dir=dest))
    for path in look.HERE.glob("*.glsl"):
        shutil.copy(path, folder)
    vertex = look.VERTEX
    if pixel:
        light = (folder / "light.glsl").read_text()
        geom = ("#ifdef COMPACT_SURFACE\n    geom=gl_SampleID==0 ? vec4(n,length(eye-pos)) : vec4(0.);\n"
                "#else\n    geom=vec4(n,length(eye-pos));\n#endif\n")
        ins = "in vec3 pos,nor,col;\nin vec2 uv;\nin float tag;\n"
        outs = "out vec3 pos,nor,col;out vec2 uv;out float tag;\n"
        assert light.count(geom) == light.count(ins) == vertex.count(outs) == 1
        light = light.replace(geom, "    geom=vec4(n,length(eye-pos));\n")
        light = light.replace(ins, "centroid in vec3 pos,nor,col;\ncentroid in vec2 uv;\ncentroid in float tag;\n")
        (folder / "light.glsl").write_text(light)
        look.VERTEX = vertex.replace(outs, "centroid out vec3 pos,nor,col;centroid out vec2 uv;centroid out float tag;\n")
    if taps18:
        contact = (folder / "contact.glsl").read_text()
        loop = "for(int i=0;i<36;i++){"
        assert contact.count(loop) == 1
        (folder / "contact.glsl").write_text(contact.replace(loop, "for(int i=0;i<36;i+=2){"))
    home, look.HERE = look.HERE, folder
    try:
        s = stage(width, samples)
    finally:
        look.HERE, look.VERTEX = home, vertex
        shutil.rmtree(folder)
    if pixel:
        s.ctx.disable_direct(play.GL_SAMPLE_SHADING)
    return s


def encoder(render, out, w, first, end, mix):
    real = encode.sp

    def popen(cmd, **options):
        cmd = list(cmd)
        at, rate = cmd.index("-preset"), cmd.index("-crf")
        assert cmd[at + 1] == "fast" and cmd[rate + 1] == "15"
        cmd[at + 1], cmd[rate + 1] = preset, crf
        return real.Popen(cmd, **options)

    encode.sp = SimpleNamespace(Popen=popen, PIPE=real.PIPE, check_output=real.check_output)
    try:
        return encode.encode(render, out, w, first, end, mix)
    finally:
        encode.sp = real


play.open_stage = open_stage
before = now()
mp4 = dest / "ten.mp4"
if (preset, crf) == ("fast", "15"):
    s, mins, w = t.render_movie(mp4, 720, 4, workers, count=300)
else:
    s, mins, w = t.render_movie(mp4, 720, 4, workers, count=300, encoder=encoder, packed_rgb=True)
stop = now()
gl = ctypes.CDLL("libGL.so.1")
gl.glIsEnabled.restype = ctypes.c_ubyte
assert w == workers and len(mins) == 300 and t.sources() == original
assert s.samples == 4 and (s.w, s.h) == (720, 1280) and s.tiled and s.ctx.error == "GL_NO_ERROR"
assert bool(gl.glIsEnabled(play.GL_SAMPLE_SHADING)) == (not pixel)
digest = t.sound.digest(mp4)
if not switches:
    assert digest == V5
record = dict(elapsed=stop - before, with_imports_and_gates=stop - start, frames=300, sha256=digest,
              switches=switches, preset=preset, crf=crf, workers=workers, internal=[s.w, s.h], msaa=s.samples,
              reused_maps=s.reused_maps, tiled=s.tiled, mesh=t.packed.mesh_type().__name__,
              bytes=mp4.stat().st_size, device=s.ctx.info["GL_RENDERER"], minimumLuma=mins)
print({k: v for k, v in record.items() if k != "minimumLuma"})
t.sound.dump(dest / "result.json", dict(record, sources=original))
