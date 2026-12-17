"""Direct production call for ten seconds on the V5 copy.

The clocks are the ones in the C session's live.py (out/part15/verification/speed3/live.py):
the engine encoder prints its own render-and-encode time, `elapsed` is the whole render_movie
call and `with_imports_and_gates` runs from the first import.  Only the checks after the clock
differ, because a V5 frame is not expected to equal a V4 frame.
"""
from time import perf_counter as now
start=now()
import sys
import json
import os
from pathlib import Path
import table_render as t
from storage import output
from benchmark import TEN_MOVIE,MASTER
name=sys.argv[1]
assert name.isidentifier()
dest=output(t.OUT/'verification/v5'/name)
dest.mkdir(parents=True)
original=t.sources()
t.verify()
before=now()
mp4=dest/'ten.mp4'
s,mins,w=t.render_movie(mp4,720,4,count=300)
stop=now()
import ctypes
gl=ctypes.CDLL('libGL.so.1')
shading=ctypes.c_float()
gl.glGetFloatv(0x8C37,ctypes.byref(shading))
gl.glIsEnabled.restype=ctypes.c_ubyte
assert w==3 and len(mins)==300 and t.sources()==original
assert s.samples==4 and [tex.samples for tex in s.spread]==[4,4]
assert gl.glIsEnabled(0x8C36) and shading.value==1.0
mode='v4 size' if os.getenv('CORNER_SUPERSAMPLE') else 'v5'
assert (s.w,s.h)==((1080,1920) if mode=='v4 size' else (720,1280))
digest=t.sound.digest(mp4)
if mode=='v4 size':
    assert mins==MASTER['minimumLuma'][:300] and digest==TEN_MOVIE
record=dict(elapsed=stop-before,with_imports_and_gates=stop-start,frames=300,sha256=digest,
            mode=mode,internal=[s.w,s.h],msaa=s.samples,min_sample_shading=shading.value,
            reused_maps=s.reused_maps,tiled=s.tiled,mesh=t.packed.mesh_type().__name__,
            untiled_requested=bool(os.getenv('CORNER_UNTILED')),
            device=s.ctx.info['GL_RENDERER'],driver=s.ctx.info['GL_VERSION'],minimumLuma=mins)
print({k:v for k,v in record.items() if k!='minimumLuma'})
t.sound.dump(dest/'result.json',dict(record,sources=original))
