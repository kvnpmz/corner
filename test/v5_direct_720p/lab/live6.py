"""Direct production call for ten seconds on the V6 copy, on the clocks of live5.py.

V6 as it stands must give the movie the trial runner gave for once-per-pixel shading with the
four-point map lookup and the superfast preset.  CORNER_SINGLE_TAP=1 takes the lookup back to
one read, which is V6's first build.  CORNER_SAMPLE_SHADING=1 and CORNER_PRESET=fast each take
one more change back.  The movie must then equal the matching trial, V5's movie with all taken
back, and V4's with CORNER_SUPERSAMPLE=1 as well.
"""
from time import perf_counter as now
start = now()
import ctypes
import os
import sys

import table_render as t
from storage import output
from benchmark import TEN_MOVIE, MASTER

name = sys.argv[1]
assert name.isidentifier()
dest = output(t.OUT / "verification/v6" / name)
dest.mkdir(parents=True)
original = t.sources()
t.verify()
before = now()
mp4 = dest / "ten.mp4"
s, mins, w = t.render_movie(mp4, 720, 4, count=300)
stop = now()
gl = ctypes.CDLL("libGL.so.1")
shading = ctypes.c_float()
gl.glGetFloatv(0x8C37, ctypes.byref(shading))
gl.glIsEnabled.restype = ctypes.c_ubyte
per_sample = bool(os.getenv("CORNER_SAMPLE_SHADING"))
taps = 1 if per_sample or os.getenv("CORNER_SINGLE_TAP") else 4
preset = os.getenv("CORNER_PRESET", "superfast")
v4_size = bool(os.getenv("CORNER_SUPERSAMPLE"))
TRIALS = {
    (False, 4, "superfast"): "5191cee2fd243ecaaa886ccc11f334326db4ec8945b14690dfc0fc20c8b12972",
    (False, 4, "fast"): "4aa2c6e8932e7c0f401c6b8bf29e2260426c4bde694979332bd37c4c5dbcf132",
    (False, 1, "superfast"): "0733c0d94135705dd7a5fb0c810b4d901ace6029941c06b82084c09b2d69dd2f",
    (False, 1, "fast"): "b88b56a84f832ae374130bd6c6e5236267d23ddb0961e7b72f303c6b8694fc4f",
    (True, 1, "superfast"): "461a3581d4c6df6228769ac55ad42a4ca85903a35873b6499cf4c73a6cff985c",
    (True, 1, "fast"): "bdb879c5706d44df9cccee09d9d37b190ed949ff2f75644297a22ddc93f473ac",
}
assert w == 3 and len(mins) == 300 and t.sources() == original
assert s.samples == 4 and [tex.samples for tex in s.spread] == [4, 4] and s.tiled
assert s.once == (not per_sample) and s.taps == taps and bool(gl.glIsEnabled(0x8C36)) == per_sample
assert not per_sample or shading.value == 1.0
assert (s.w, s.h) == ((1080, 1920) if v4_size else (720, 1280)) and s.ctx.error == "GL_NO_ERROR"
digest = t.sound.digest(mp4)
if v4_size:
    expected = TEN_MOVIE if (per_sample, preset) == (True, "fast") else None
    assert expected is None or mins == MASTER["minimumLuma"][:300]
else:
    expected = TRIALS.get((per_sample, taps, preset))
assert expected is None or digest == expected, digest
record = dict(elapsed=stop - before, with_imports_and_gates=stop - start, frames=300, sha256=digest,
              once_per_pixel=s.once, map_taps=s.taps, preset=preset, internal=[s.w, s.h], msaa=s.samples,
              matches_expected_movie=expected is not None, reused_maps=s.reused_maps, tiled=s.tiled,
              mesh=t.packed.mesh_type().__name__, bytes=mp4.stat().st_size,
              device=s.ctx.info["GL_RENDERER"], driver=s.ctx.info["GL_VERSION"], minimumLuma=mins)
print({k: v for k, v in record.items() if k != "minimumLuma"})
t.sound.dump(dest / "result.json", dict(record, sources=original))
