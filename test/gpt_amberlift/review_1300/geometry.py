"""Check complete animated geometry, including the independent actor transforms of the stress test."""
import sys, json, hashlib, time, os
from pathlib import Path
import numpy as np
sys.path.insert(0, sys.argv[1]+'/src')
import scene, paint, model, moderngl
from model import Mesh
from collections import Counter
out={}
def store(mesh,name):
    geo=mesh.pack()
    h=hashlib.sha256()
    for k,v in geo.items():
        assert np.isfinite(v).all()
        h.update(k.encode())
        h.update(v.tobytes())
    out[name]=[h.hexdigest(),sum(len(v)//3 for v in geo.values())]
gpu=moderngl.create_standalone_context(backend='egl')
print(gpu.info['GL_RENDERER'],flush=True)
a=paint.make()
m=Mesh()
scene.environment(m,a)
store(m,'fixed')
b=paint.make()
print('textures that change on repeat make()', [k for k in b if not np.array_equal(a[k],b[k])], flush=True)
start=time.process_time()
for f in range(150):
    m = Mesh()
    scene.animate(m,f/30)
    store(m,'frame%03d'%f)
print('animation and geometry hashing CPU',round(time.process_time()-start,4),flush=True)
for f in [0,65,143]:
    for i in range(1,12):
        actor = Mesh(compact=True)
        ti=(f/30+0.47*i)%5
        with actor.at([.5*(i%4)-.75,.17*(i//4),-.25*(i//4)]):
            scene.character(actor,ti,scene.action(ti))
        store(actor,'extra%03d_%02d'%(f,i))
        assert list(out.values())[-1][-1] == 7500
print(Counter(v[1] for v in out.values()),flush=True)
Path(sys.argv[1]+'-geometry.json').write_text(json.dumps(out,indent=2))
