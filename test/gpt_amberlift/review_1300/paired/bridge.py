"""Smoke test two drawing paths with the exact same Part 12 actors, props and camera.

Run from the scratch Corner directory through its local Part 12 run wrapper.
Both paths consume the frozen precomputed performance and use one EGL context.
The probe excludes film encoding and motion setup from per frame time.
"""
from time import perf_counter as clock
t0=clock()
import sys,json,os,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import play as p, stage
import numpy as np
from PIL import Image
where=Path(__file__).resolve().parent
sys.path.insert(0,str(where))
sys.path.append('/workspace/venv/lib/python'+str(sys.version_info.major)+'.'+str(sys.version_info.minor)+'/site-packages')
import backend
import cv2 as cv
p.setup(720,4)
a=json.load(open('part12/animation.json'))
l=json.load(open('part12/cameras.json'))['frames']
p.curves={k:np.array(rows) for k,rows in a['actors'].items()}
p.lenses=[(np.array(q[1:4]),np.array(q[4:7]),q[7]) for q in l]
print('setup',round(clock()-t0,3),flush=True)
shots=json.load(open('part12/shots.json'))['shots']
count,per_frame,stats={},{},{}
# Preserve UV, normals and diffuse vertex data, expand only at the adapter.
def convert(batch,mesh,offset=None):
    count=0
    for (tex,mode),(vv,ii,_) in batch.parts.items():
        if not vv:continue
        indices=np.concatenate(ii)
        verts=np.concatenate(vv)
        tmp=np.empty((len(indices),12),dtype='f')
        tmp[:,:11]=verts[indices]
        if offset is not None: tmp[:,:3]+=offset
        if not np.isfinite(tmp[:,3:6]).all():
            tmp[~np.isfinite(tmp[:,3:6]).all(axis=1),3:6]=(0,1,0)
        tmp[:,11]={1:-.12,2:-1.,3:.3,6:-2.,7:.9,8:-1.,10:-1.,21:.18,23:.25}.get(mode,.04)
        mesh.batches[tex].append(tmp)
        count+=len(indices)//3
    return count
def scene_geometry(m,t):
    f=round(t*30)
    rows=p.rows_at(f)
    active=p.drawlist(f,p.lenses[f])
    assert sorted(active)==sorted(a["show"][f]),(f,active,a["show"][f])
    b=stage.Batch()
    tt=clock()
    for w in active:p.person(b,w,f)
    p.props(b,f,rows,active)
    td=clock()
    tri=convert(b,m)
    per_frame[f]=[len(active),tri,td-tt,clock()-td]
    feet=[[*point,.265] for w in active for point in p.footprints(w,f,rows[w])]
    return {"feet":(feet+[[0,0,0,0]]*40)[:40]}
def camera(t):
    return p.lenses[round(t*30)]
def light(t):
    f=round(t*30)
    shot=p.cut[f]
    ref=(shot['start']+shot['end'])//2
    eye,aim,_=p.lenses[ref]
    d=eye-aim
    d[1]=0
    d/=np.linalg.norm(d)
    side=np.cross([0.,1.,0.],d)
    anchor=aim.copy()
    anchor[1]=max(1.18,min(anchor[1],1.65))
    return anchor+.62*d-.47*side+[0,.65,0],anchor
def environment(entry,mesh):
    stand=p.party if entry=='hall' else p.world
    z=convert(stand,mesh)
    if entry=='opening':z+=convert(p.auto,mesh,[0.,0.,-3.1])
    count[entry]=z
    assert z>0
def resize(draw,job):
    return cv.resize(draw.finish(job),(720,1280),interpolation=cv.INTER_AREA)

# Grade on each process, with one inner thread per operation.
import fx
fx._LIN_THREADS=1
os.environ["CEDAR_THREADS"]="1"
draws={name:backend.build(1080,lambda m:environment(name,m),scene_geometry,camera,light) for name in ("opening","hall")}
