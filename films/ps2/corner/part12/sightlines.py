"""Measure the direction of the painted pupil on the decoded edit's clock."""
import play as p,numpy as np,json
from sound import dump,digest
from pathlib import Path
from verify_motion import project
from preflight import clock
base=Path('out/part12')
v=base/'verification'
sha=digest(Path('out/part12.mp4') if Path('out/part12.mp4').is_file() else base/'candidate.mp4')
assert sha==json.load(open(base/'detail/frames.json'))['sha256']==json.load(open(v/'eyes.json'))['movie_sha256']
p.setup(180,0);p.data();clock(p)
def examine(w,k,f):
    rows=p.rows_at(f)
    r=rows[w]
    origin=p.eye(r);delta=p.eye(rows[k])-origin
    angle=r[16:18]+[1.3,7]
    n=p.rot(*r[6:9])@p.rot(-angle[1],angle[0])[:,2]
    error=float(np.rad2deg(np.arccos(np.clip(n@p.unit(delta),-1,1))))
    xy=project(origin,p.lenses[f])
    blockers={}
    for j,row in rows.items():
        if j in (w,k):continue
        rel=p.eye(row)-origin
        along=p.unit(delta)@rel
        if not 0<along<np.linalg.norm(delta):continue
        dist=np.linalg.norm(rel-p.unit(delta)*along)
        if dist<.103:blockers[j]=float(dist)
    return dict(frame=f,actor=w,other=k,aim=n.tolist(),error=error,screen=xy.tolist(),interference=blockers)
groups={}
for k,w,lo,hi in [('carry','MD',0,1),('dry','GM',78,86),('sweetheart','YH',261,280),('rescue','MY',340,360),('bait','YM',448,492),('warning','GM',653,674),('info','MG',683,711),('switch','MQ',789,818),('tango','QM',791,815),('trade','MQ',929,971),('coach','DQ',1130,1153),('son','QM',1276,1300),('melt','MQ',1300,1331),('payment','QY',1556,1571),('wave','YM',1573,1595),('tease','DM',1608,1646),('peer','GM',1666,1699),('news','MG',1712,1748),('echo','MD',1764,1770)]:
    rows=[examine(*w,f) for f in range(lo,hi)]
    groups[k]=rows
    print(k,'max degrees',round(max(q['error'] for q in rows),3),'blocked',sum(bool(q['interference']) for q in rows))
    assert np.isfinite([q['error'] for q in rows]).all()
dump(v/'sightlines.json',dict(sha256=sha,checks=groups))
failed=[(k,q['frame'],q['error'],q['screen']) for k,rows in groups.items() for q in rows if q['error']>1.0 or q['interference'] or not all(0<=x<=1 for x in q['screen'])]
assert not failed,(failed[:4],list(set(q[0] for q in failed)))
print('PASS',sum(map(len,groups.values())),'sightlines')
