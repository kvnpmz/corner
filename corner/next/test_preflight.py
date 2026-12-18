import play,preflight,road,copy
from board import compose
import numpy as np
play.data()
assert compose(play.events)==play.B
for f in preflight.frames(play):
    assert play.cut[f]['start']<=f<play.cut[f]['end']
    p=play.pose('M',f)
    hands=preflight.hand_points(p)
    for s in (1,-1):
        a,b=preflight.grip(hands,f,s)
        assert np.linalg.norm(a-b)<.004
try:
    preflight.grip({1:np.full((8,3),3.)},0,1)
    raise RuntimeError('failed to detect slip')
except AssertionError:pass
bad=copy.deepcopy(play.events)
bad[2]['start']=0
try:
    compose(bad)
    raise RuntimeError('missed a reversed cut')
except AssertionError:pass
print('PASS cue and hand checks with negative controls')
