"""Skin constraints in the local frames of the props. Distances are in metres."""
from functools import lru_cache
import numpy as np
from model import norm

@lru_cache(None)
def hand_data(side):
    from ensemble.perform import rig
    weights=rig.hands[side+'weight']
    thumb=np.sum(weights[:,[rig.names.index('finger1-%d.'%i+side) for i in (1,2,3)]],axis=1)
    faces=rig.hands[side+'faces']
    return thumb,faces

def wrap(q,faces,r):
    # Project whole edges, including the chord between knuckles. Clamping
    # vertices alone leaves triangular bites in a finger against a round prop.
    for _ in range(4):
        tri=q[faces]
        direction=norm(tri.mean(1))
        d=r-np.einsum('ij,ikj->ik',direction,tri)
        rows,cols=np.where(d>0)
        if not len(rows):break
        idx=faces[rows,cols]
        push=np.zeros_like(q)
        np.add.at(push,idx,d[rows,cols,None]*direction[rows])
        q+=push/np.maximum(1,np.bincount(idx,minlength=len(q)))[:,None]
    return q

def plunger(c):
    return .067-.022*c['press']

def grip(q,c):
    thumb,faces=hand_data('L')
    pad=plunger(c)
    # Fold the thumb over the moving cap. The other fingers curl below it.
    selected=thumb>.45
    travel=np.clip((q[:,2]+.041)/.041,0,1)*selected
    q[:,1]+=travel*(pad-.050)
    q[:,0]-=.006*travel
    q[:,2]-=.003*travel
    rim=selected & (np.linalg.norm(q[:,[0,2]],axis=1)<.034)
    q[rim,1]=np.maximum(q[rim,1],pad+.0002)

    # Web of index and thumb runs around the rear of the top ring.
    web=selected & (q[:,2]<-.018)
    q[web,0]=np.maximum(q[web,0],.023)
    below=faces[(~selected[faces]).all(1)]
    q[:,[0,2]]=wrap(q[:,[0,2]],below,.0183)

def cheek(v):
    # Separate the broad cheek from the much narrower bridge and nose.
    x,y,z=v.T
    cheek=1-(x/.092)**2-((y+.038)/.103)**2
    nose=np.clip(1.6-(x/.047)**2-((y+.040)/.065)**2,0,1)
    fence=.042+.063*np.sqrt(np.maximum(0,cheek))
    active=(cheek>0)&(z>.025)
    z[active]=np.maximum(z[active],np.maximum(fence,.084+.0345*nose)[active])
