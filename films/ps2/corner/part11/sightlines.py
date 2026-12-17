"""Reproject world directions onto the production lens under actual wedding light."""
import play as p,numpy as np,json
from pathlib import Path
from sound import dump,digest
import preflight as pf
base=Path("out/part11")
v=base/'verification'
path=base/"candidate.mp4"
sha=digest(path)
assert sha==json.load(open(base/"detail/frames.json"))["sha256"]==json.load(open(v/"eyes.json"))["movie_sha256"]
p.setup(180,0);p.data();pf.clock(p)
def inspect(w,o,f):
    rows=p.rows_at(f)
    r=rows[w]
    origin=p.eye(r);delta=(p.lenses[f][0] if o=='lens' else p.eye(rows[o]))-origin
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
cases={}
for k,who,lo,hi in [
    ('opening',[('G','lens')],0,p.rv-6),
    ('lunch',['GX','XG'],p.t['lunch']+10,p.end['lunch']-3),
    ('order',['GX','XG'],p.t['pickles'],p.t['pickles']+28),
    ('sharing',['SG'],p.s,p.u),
    ('study',['SG','GS'],p.u+11,p.u+54),
    ('calculation',['GX','XG'],p.w0-69,p.w0-54),
    ('terms',['GS','SG'],p.w0-34,p.end['weekends']),
    ('couple',['XS','SX'],p.end['weekends']+34,p.c-27),
    ('advice',['MG'],p.c,p.end['christmas']),
    ('why',['MG','GM'],p.why-3,p.end['why']),
    ('sidepieces',['MG','GM'],p.m,p.z+14),
    ('correction',['SG','GS'],p.b-14,p.b+4),
    ('his',['SG','GS'],p.h,p.fin-22),
    ('lift',['GX','XG'],p.touch+43,p.touch+69)]:
    rows=[inspect(w,o,f) for f in range(lo,hi) for w,o in who]
    cases[k]=rows
    failures=[(r['actor'],r['frame'],round(r['angle_error'],3),r['interference'],round(r['right'],2))
              for r in rows if r['angle_error']>=.01 or r['interference'] or
              (r['other']!='lens' and (r['right']>0)!=(p.seats[r['actor']]<p.seats[r['other']]))]
    print(k,len(rows),len(failures),failures[:2],failures[-1:],flush=True)
    assert not failures,(k,failures[:2])
assert [p.seats[w] for w in "MGXS"]==sorted(p.seats[w] for w in "MGXS")
dump(v/'sightlines.json',dict(sha256=sha,checks=cases,places=p.seats,reserved=[.813,.50,14.66]))
print('PASS',sum(map(len,cases.values())),'sightlines')
