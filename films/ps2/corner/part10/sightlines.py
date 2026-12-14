"""Reproject world directions onto the production lens. The sightline is clear until the guests cross."""
import play as p, numpy as np, json
from pathlib import Path
from sound import dump,digest
import preflight as pf
base=Path("out/part10")
v=base/'verification'
path=Path("out/part10.mp4")
if not path.exists():path=base/"candidate.mp4"
sha=digest(path)
assert sha==json.load(open(base/"detail/frames.json"))["sha256"]==json.load(open(v/"eyes.json"))["movie_sha256"]
p.setup(180,0);p.data();pf.clock(p)
def inspect(w,o,f):
    rows=p.rows_at(f)
    r=rows[w]
    origin=p.eye(r);delta=p.eye(rows[o])-origin
    angle=r[16:18]+[1.3,7]
    n=p.rot(*r[6:9])@p.rot(-angle[1],angle[0])[:,2]
    error=np.rad2deg(np.arccos(np.clip(n@p.unit(delta),-1,1)))
    pos,aim,fov=p.lenses[f]
    z=p.unit(aim-pos);x=p.unit(np.cross(z,[0,1,0]));y=p.unit(np.cross(x,z))
    d=origin-pos
    screen=640/(np.tan(np.deg2rad(fov*.5))*(d@z))*np.array([d@x,-d@y])+[360,640]
    blockers={}
    for k,row in rows.items():
        if k in (w,o):continue
        rel=row[:3]+[0,.045,0]-origin
        along=p.unit(delta)@rel
        if not 0<along<np.linalg.norm(delta):continue
        dist=np.linalg.norm(rel-p.unit(delta)*along)
        if dist<.14:blockers[k]=float(dist)
    return dict(frame=f,actor=w,other=o,at=origin.tolist(),aim=n.tolist(),distance=float(np.linalg.norm(delta)),angle_error=float(error),right=float(n@x),screen=screen.tolist(),interference=blockers)
def pair(lo,hi):
    return [inspect(w,o,f) for f in range(lo,hi) for w,o in ('GX','XG')]
first=pair(0,46)
second=pair(p.start['almost']+28,p.start['rise'])
last=[inspect('M','D',f) for f in range(p.N-55,p.N)]
assert all(d['angle_error']<.01 and not d['interference'] for d in first[:36]+second+last)
assert any(d['interference'] for d in first[36:])
assert 4.85<first[0]['distance']<4.92 and first[0]['right']>.08
assert .49<second[0]['distance']<.76 and second[0]['right']>.1 and second[1]['right']<-.1
assert last[-1]['right']<-.1
assert [p.seats[w] for w in "MGXS"]==sorted(p.seats[w] for w in "MGXS")
dump(v/'sightlines.json',dict(sha256=sha,first=first,second=second,last=last,places=p.seats,reserved=[.813,.50,14.66]))
print(first[0],second[0],last[-1])
