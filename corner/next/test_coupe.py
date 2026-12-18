from grove import paint
import numpy as np
from road import tile,relative,distance
import play
for i in range(4):
    a=paint(i)
    assert a.shape[2]==4 and a[:,:,3].min()==0 and a[:,:,3].max()==255
for i in range(0,27):
    blocks=tile(i)
    cards=np.vstack([v for k,v in blocks.items() if k.startswith('oak')]).reshape(-1,6,12)
    assert len(cards)==24
    centers=cards[:,:,:3].mean(1)
    for q,p in zip(cards,centers):
        match=cards[np.linalg.norm(centers-p,axis=1)<.01]
        assert len(match)==2 and abs(match[0,0,3:6]@match[1,0,3:6])<.001
play.data()
for f in range(play.N-1):
    p,r=relative(f)
    q,_=relative(f+1)
    assert abs(np.linalg.norm(q-p)-(distance(f+1)-distance(f)))<.0001
print('PASS painted X cards, wheel travel and car root')
