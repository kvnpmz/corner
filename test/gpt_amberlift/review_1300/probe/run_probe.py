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
args=sys.argv[1:]
n=int(args[0]) if args else 3
take=[int(f) for f in args[1:]]
p.setup(720,4)
a=json.load(open('part12/animation.json'))
l=json.load(open('part12/cameras.json'))['frames']
p.curves={k:np.array(rows) for k,rows in a['actors'].items()}
p.lenses=[(np.array(q[1:4]),np.array(q[4:7]),q[7]) for q in l]
print('setup',round(clock()-t0,3),flush=True)
shots=json.load(open('part12/shots.json'))['shots']
frames=[(s['start']+s['end'])//2 for s in shots] if not take else take
lengths={i:next(s['duration'] for s in shots if s['start']<=i<s['end']) for i in frames}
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
        tmp[:,11]={1:.09,2:-1.,3:.3,6:-2.,7:.9,8:-1.,10:-1.,21:.18,23:.25}.get(mode,.04)
        mesh.batches[tex].append(tmp)
        count+=len(indices)//3
    return count
def scene_geometry(m,t):
    f=round(t*30)
    rows=p.rows_at(f)
    active=p.drawlist(f,p.lenses[f])
    assert list(active)==a['show'][f],(f,active,a['show'][f])
    b=stage.Batch()
    tt=clock()
    for w in active:p.person(b,w,f)
    p.props(b,f,rows,active)
    td=clock()
    tri=convert(b,m)
    per_frame[f]=[len(active),tri,td-tt,clock()-td]
    return {}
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
    return anchor+.48*d-.49*side+[0,.67,0],anchor
def environment(entry,mesh):
    stand=p.party if entry=='hall' else p.world
    z=convert(stand,mesh)
    if entry=='opening':z+=convert(p.auto,mesh,[0.,0.,-3.1])
    count[entry]=z
    assert z>0
def resize(draw,job):
    return cv.resize(draw.finish(job),(720,1280),interpolation=cv.INTER_AREA)
def sample(draw,idx):
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending=[]
        start=clock()
        for f in idx:
            j=draw.raw(f/30)
            pending.append(pool.submit(resize,draw,j))
            if len(pending)==2: pending.pop(0).result()
        im=pending[-1].result()
        sec=clock()-start
    return im,sec
def oldsample(idx):
    start=clock()
    for f in idx:im=np.asarray(p.render(f))
    return im,clock()-start
for entry in ['opening','hall']:
    keep=[f for f in frames if (f>=116)==(entry=='hall')]
    if not keep:continue
    t=clock()
    draw=backend.build(1080,lambda m:environment(entry,m),scene_geometry,camera,light)
    print(entry,'static triangles',count[entry],'load',round(clock()-t,3),flush=True)
    warm=keep[0]
    im=resize(draw,draw.raw(warm/30))
    im=p.render(warm)
    for j,f in enumerate(keep):
        idx=list(range(f-n//2,f+n-n//2))
        if j%2:
            new,dt=sample(draw,idx)
            old,dt0=oldsample(idx)
        else:
            old,dt0=oldsample(idx)
            new,dt=sample(draw,idx)
        assert old.shape==new.shape==(1280,720,3)
        for kind,pic in [('old',old),('new',new)]:
            Image.fromarray(pic).save(where/f'{kind}_{idx[-1]}.jpg',quality=96,subsampling=0)
        stats[f]={'shot':l[f][0],'last':idx[-1],'weight':lengths[f],'n':n,'old_s':dt0/n,'probe_s':dt/n, 'actors':per_frame[f][0], 'dynamic_tris':per_frame[f][1], 'build_s':statistics.mean(per_frame[q][2] for q in idx),'convert_s':statistics.mean(per_frame[q][3] for q in idx)}
        print(f,l[f][0],per_frame[f][:2], 'old, probe seconds/frame',round(dt0/n,3), round(dt/n,3),flush=True)
    del draw
    stage.ctx.gc()
print('weighted averages',flush=True)
for k in ['old_s','probe_s','actors','dynamic_tris','build_s','convert_s']:
    print(k, sum(d[k]*d['weight'] for d in stats.values())/sum(d['weight'] for d in stats.values()))
(where/('spot.json' if take else 'timings.json')).write_text(json.dumps(stats,indent=2))
print('total',round(clock()-t0,3))
