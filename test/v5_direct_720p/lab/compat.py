"""Do callers that open the look the earlier way still get the same pixels from this tree's engine?

    sh part15/run PATH/compat.py SAMPLES TILED SHADING

Opens look.Look(1080, deliver=720) directly, as the Part 15 stage did before it was lit at the
delivered size and as the scratch lanes and the ferry proof do, draws every tenth frame of the
table test and prints one digest.  SHADING=1 turns on per-sample shading the way play.open_stage
used to.  Run it in the pristine copy and in the changed one: the digests must agree.
"""
import ctypes
import hashlib
import sys

import look
import play
import room
from characters import men
from model import Mesh

samples, tiled, shading = (int(a) for a in sys.argv[1:4])
play.data()
play.make_cast()
scope = play.scope = look.Look(1080, deliver=720, samples=samples, episode=play.EPISODE,
                               samplers=men.SAMPLERS, tiled=bool(tiled))
if shading:
    gl = ctypes.CDLL("libGL.so.1")
    gl.glMinSampleShading.argtypes = (ctypes.c_float,)
    gl.glMinSampleShading.restype = None
    scope.ctx.enable_direct(0x8C36)
    gl.glMinSampleShading(1.0)
men.upload(scope)
still = Mesh()
room.make(still)
packed = still.pack()
play.fixed = scope.upload(packed, compact=all((v[:, 11] == -10).all() for v in packed.values()))
total = hashlib.sha256()
frames = range(0, 300, 10)
for f in frames:
    image = play.draw(play.rows(f), f, play.lenses[f])[0]
    assert image.shape == (1280, 720, 3)
    total.update(image.tobytes())
assert scope.ctx.error == "GL_NO_ERROR"
print("COMPAT", samples, tiled, shading, "tiled" if scope.tiled else "untiled", len(frames), total.hexdigest())
