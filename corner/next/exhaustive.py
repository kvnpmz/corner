"""Recompute both grips and carrying surfaces across the cut, measure the dressed rigs at every set-up."""
import numpy as np
from readings import V,sound
import play,preflight,road,coupe
from cabin import FLOOR,HUB,TILT,RADIUS
from model import rx
from clearance import triangles,crossings
from characters.suit import cast_on
play.data()
play.make_cast()
ceiling=triangles('headliner').reshape(-1,3)[:,[0,2,1]]
faces=np.arange(len(ceiling)).reshape(-1,3)
def measure(k,f):
    p,b=play.person(k,f)
    mesh=b.pack()
    v=np.vstack(list(mesh.values()))
    assert np.isfinite(v).all() and len(v)//3<8000
    hair=mesh['locks' if k=='M' else 'Glocks'][:,:3]
    height=cast_on(hair[:,[0,2]],ceiling,faces)
    clearance=(height-hair[:,1]).min()
    assert clearance>.032,(f,k,clearance)
    for sign in (-1,1):
        shoes=mesh['elm'][:,:3]
        assert abs(shoes[(shoes[:,0]-p['P']['root'][0])*sign>0,1].min()-FLOOR)<1e-5
    legs=(mesh[k+'weave'][:,:3]-HUB)@rx(TILT)
    gap=np.hypot(np.linalg.norm(legs[:,:2],axis=1)-RADIUS,legs[:,2])-.016
    assert gap.min()>.012
    if k=='M':
        hits=crossings(mesh['flesh'][:,:3].reshape(-1,3,3),triangles('steering',coupe.Controls(front_steer=road.steering(f))))
        assert hits[:,0].min()<.23 and hits[:,0].max()>.51
    assert p['strap'][0,0]*p['strap'][-1,0]>0
    return dict(triangles=len(v)//3,roof=float(clearance),legWheel=float(gap.min()))
checks={}
angles=[]
errors=[]
for f in range(play.N):
    p=play.pose('M',f)
    hands=preflight.hand_points(p)
    for s in (1,-1):
        a,b=preflight.grip(hands,f,s)
        errors.append(np.linalg.norm(a-b))
    angles.append(np.degrees(np.arccos(preflight.sight(p)[2])))
    if f in preflight.frames(play) or f in (play.cut[f]['start'],play.cut[f]['end']-1):
        checks[f]={k:measure(k,f) for k in 'MG'}
        ctrl=coupe.Controls(travel=road.distance(f),front_steer=road.steering(f))
        wheels=coupe.make(ctrl,cabin=False,glass=False).pack()['grain']
        for side in (-1,1):
            for axle in (-1,1):
                tyre=wheels[(wheels[:,11]==43)&(wheels[:,0]*side>0)&(wheels[:,2]*axle>0)]
                assert abs(tyre[:,1].min())<1.e-6
assert max(angles)<6 and max(errors)<.004
sound.dump(V/'cast.json',dict(samples=checks,frames=play.N,maxGaze=max(angles),maxGrip=max(errors)))
print('PASS',play.N,'frames',len(checks),'poses',max(angles),max(errors))
