"""Audit dressed topology and contacts in every shot where each cast member appears."""
import hashlib
import sys
import json
from pathlib import Path
import numpy as np
import play
from characters import men, figure
from readings import V,sound
from model import Mesh

def records(arr):
    a=np.ascontiguousarray(arr)
    return a.view("V"+str(a.itemsize*a.shape[-1])).ravel()

def boundary(q):
    """Unindexed GPU vertices. Weld identical positions and walk each boundary."""
    _,idx,inv=np.unique(records(q.reshape(-1,3)),return_index=True,return_inverse=True)
    f=inv.reshape(-1,3)
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1)
    ends,mult=np.unique(edges[:,0]*len(idx)+edges[:,1],return_counts=True)
    assert max(mult)==2
    adj={}
    for code in ends[mult==1]:
        u,v=divmod(int(code),len(idx))
        adj.setdefault(u,set()).add(v)
        adj.setdefault(v,set()).add(u)
    assert all(len(x)==2 for x in adj.values())
    loops=[]
    while adj:
        u=next(iter(adj))
        loop=[]
        while u in adj:
            loop.append(u)
            other=adj.pop(u)
            u=next((v for v in other if v in adj),None)
        loops.append(q.reshape(-1,3)[idx[loop]])
    return sorted(loops,key=len)

def paired(one,two):
    d=np.linalg.norm(one[:,None]-two[None,:],axis=-1)
    return float(max(d.min(0).max(),d.min(1).max()))

def join_report(head, band, coat):
    loops=[boundary(v) for v in [head,band,coat]]
    sizes=[list(map(len,group)) for group in loops]
    n=figure.N
    assert sizes==[[n],[n,n],[20,20,n,60]],sizes
    h=loops[0][0]
    top,low=sorted(loops[1], key=lambda x:paired(h,x))
    return sizes,max(paired(h,top),paired(low,loops[2][2]))

def hits(a,b):
    """Non-coplanar triangle crossings, both directions, with AABB rejection."""
    lo,hi=b.min(1),b.max(1)
    left,right=a.min(1),a.max(1)
    i,j=np.where(np.logical_and.reduce([(right[:,d,None]>=lo[:,d]) & (left[:,d,None]<=hi[:,d]) for d in range(3)]))
    if not len(i):
        return []
    def test(p,q):
        n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        dist=((p-q[:,:1])*n[:,None]).sum(-1)
        end=np.roll(dist,-1,axis=1)
        r,s=np.where(dist*end<0.)
        t=dist[r,s]/(dist[r,s]-end[r,s])
        pt=p[r,s]+(p[r,(s+1)%3]-p[r,s])*t[:,None]
        delta=q[r]-pt[:,None]
        dots=(np.cross(delta,np.roll(delta,-1,axis=1))*n[r,None]).sum(-1)
        return r[np.all(dots>=0,axis=1)]
    p,q=a[i].astype(float),b[j].astype(float)
    found=np.union1d(test(p,q),test(q,p))
    return sorted(set(i[found].tolist()))

def eyes(k):
    import paint
    assert Path(paint.__file__).resolve()==play.ENGINE/"paint.py"
    ref=np.asarray(paint.eyes("D" if k in "CF" else k))
    assert np.array_equal(ref,men.PLAIN["eye"+k])
    stored=play.scope.atlas["eye"+k].read(alignment=1)
    assert stored==ref[::-1].tobytes()
    return hashlib.sha256(ref.tobytes()).hexdigest()

def triangles(v):
    return v[:,:3].reshape(-1,3,3)

def clipped_y(tris, z, front=True):
    """Y extremes over a half-space include vertices created by cutting each edge."""
    v=tris.astype(float)
    p=v.reshape(-1,3)
    q=np.roll(v,1,axis=1).reshape(-1,3)
    cross=(p[:,2]>z)!=(q[:,2]>z)
    a=p[cross]
    d=q[cross]-a
    cuts=a[:,1]+d[:,1]*(z-a[:,2])/d[:,2]
    keep=p[:,2]>=z if front else p[:,2]<=z
    return np.r_[p[keep,1],cuts]


def examine(k,f):
    a,m=play.person(k,play.rows(f)[k],f)
    mesh=m.pack()
    packed=np.concatenate(list(mesh.values()))
    assert np.isfinite(packed).all()
    p=triangles(packed)
    u,v,w=p.transpose(1,0,2)
    double=np.linalg.norm(np.cross(v-u,w-u),axis=1)
    keys=np.sort(records(p.reshape(-1,3)).reshape(-1,3),axis=1)
    duplicate=len(p)-len(np.unique(records(keys)))
    maps=play.cast[k].design["maps"]
    head=triangles(mesh[maps["head"]])
    band=triangles(m.batches["cloth"][0])
    if k in "MG":
        loops,error=join_report(head,band,triangles(mesh[k+"front"]))
    else:
        h,=boundary(head)
        loops=[len(h),*[len(loop) for loop in boundary(band)]]
        error=min(paired(h,loop) for loop in boundary(band))
    gaps=dict(sole=float(mesh["elm"][:,1].min())+1e-6)
    crosses={}
    if (k=="C" and f>=1618) or (k=="F" and f>=1192):
        from locations import panel
        origin,basis=panel(f)
        # Triangles must clear the entire swept profile of the solid door,
        # including the raised panels and pull. Work in door coordinates.
        verts=(p-origin)@basis
        dist=np.maximum(verts.min(1)-[1.348,2.36,.138],[0,0,-.0365]-verts.max(1))
        gaps["door"]=float(dist.max(1).min())
        if k=="C":
            cloth=m.batches["cloth"]
            shins=triangles(np.vstack([cloth[3],cloth[5]]))
            satin=triangles(np.vstack([cloth[6],m.batches["rib"][-1]]))
            h=hits(shins,satin)
            if h:crosses["hem"]=h
    if k=="M" and "C" in play.cut[f]["visible"]:
        from scipy.spatial import cKDTree
        dress=play.person("C",play.rows(f)["C"],f)[1].pack()["cloth"][:,:3]
        tree=cKDTree(dress)
        for side,hand in zip(("lap","back"),m.batches["flesh"]):
            distance=float(tree.query(hand[:,:3])[0].min())
            gaps[side+"ContactMargin"]=.035-distance
    return dict(counts={name:len(v)//3 for name,v in mesh.items()},triangles=len(p),
                zero=int((double<1e-12).sum()),duplicates=duplicate,loops=loops,
                join=error,clearance=gaps,crossings=crosses)

def frame_report(f):
    return [(k,f,examine(k,f)) for k in play.cut[f]["visible"]]
def audit(frames,strict=True):
    import multiprocessing as mp
    play.data()
    play.make_cast(reuse_maps=True)
    results={}
    with mp.get_context("fork").Pool(4) as pool:
        for rows in pool.imap(frame_report,frames,8):
            for k,f,q in rows:
                info=results.setdefault(k,dict(frames=0,worst={},issues=[],triangles=q["triangles"],loops=q["loops"]))
                info["frames"]+=1
                for name,value in q["clearance"].items():
                    if name not in info["worst"] or value<info["worst"][name][0]:
                        info["worst"][name]=[value,f]
                for name in ("zero","duplicates","join"):
                    info[name]=max(info.get(name,0),q[name])
                if q["crossings"]:
                    info["issues"].append([f,q["crossings"]])
    play.open_stage(180,0)
    for k,info in results.items():
        info["eyeRGB"]=eyes(k)
        print(k,info["triangles"],info["worst"],"zero duplicate join",info["zero"],info["duplicates"],info["join"], flush=True)
    sound.dump(V/("cast.json" if strict else "probe.json"),results)
    if strict:
        assert set(results)==set("MGCF")
        for k,info in results.items():
            assert not info["issues"] and not info["duplicates"] and not info["zero"],k
            assert info["join"]<1e-9 and min(v[0] for v in info["worst"].values())>=0,(k,info)
        print("PASS dressed figures",len(frames),"frames")
if __name__=="__main__":
    play.data()
    if len(sys.argv)>1: audit([int(x) for x in sys.argv[1:]],False)
    else: audit(range(play.N))
