"""Where in the frame does a V5 pixel start to differ from V4?  A diagnostic, not a benchmark.

For the frames named on the command line, keep the resolved colour before contact shading, the
lit frame after it and the finished frame, as float arrays under out/part15/verification/v5/NAME.
Run once as V5 and once with CORNER_SUPERSAMPLE=1, then compare with lab/passes_compare.py.
"""
import os
import sys

import numpy as np

import table_render as t
from storage import output
from table_render import play

name, *wanted = sys.argv[1:]
assert name.isidentifier() and wanted
dest = output(t.OUT / "verification/v5" / name)
dest.mkdir(parents=True)
t.verify()
play.make_cast(reuse_maps=True)
scope = play.open_stage(720, 4)
for f in map(int, wanted):
    finished, _ = play.draw(play.rows(f), f, play.lenses[f])
    h, w = scope.h, scope.w
    paint = np.frombuffer(scope.fbo.read(components=3, attachment=0, dtype="f4", alignment=1), "f4").reshape(h, w, 3)[::-1]
    np.savez(dest / f"{f:03d}.npz", paint=paint, lit=scope.raw(), full=scope.full(), finished=finished)
    print("kept", f, scope.w, scope.h, finished.shape)
assert scope.ctx.error == "GL_NO_ERROR"
