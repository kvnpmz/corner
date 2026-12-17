"""Audit the triangles passed to the renderer, on both men even off camera."""
import hashlib
import sys
import json
from pathlib import Path
import numpy as np
import play, room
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
    ref=np.asarray(paint.eyes(k))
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
    # Sort each face by vertex identity to catch reverse-wound duplicates too.
    keys=np.sort(records(p.reshape(-1,3)).reshape(-1,3),axis=1)
    duplicate=len(p)-len(np.unique(records(keys)))
    maps=play.cast[k].design["maps"]
    coat=triangles(mesh[k+"front"])
    band,*sleeves=[triangles(x) for x in m.batches["cloth"]]
    cuffs=np.concatenate(sleeves)
    blade,knot=[triangles(x) for x in m.batches["tie"]]
    head=triangles(mesh[maps["head"]])
    loops,error=join_report(head,band,coat)
    hair=triangles(mesh[maps["hair"]])
    hands=triangles(mesh["flesh"])
    paper=triangles(mesh["paper"])
    # Inside edges of cuffs and knot are intentionally inset into the shirt.
    visible=cuffs.reshape(2,32,3,3)[:,np.r_[8:16,24:32]].reshape(-1,3,3)
    # Wrist roots must pass through the sleeve. Test the distal hand against
    # the entire coat, and the whole hand separately against the chest.
    wrists=np.array([a["P"]["wrist."+s] for s in "LR"])
    distal=np.linalg.norm(hands.reshape(2,-1,3,3)-wrists[:,None,None],axis=3).min(2)>.066
    chest=a["coat"][0][a["chest_faces"]]@a["C"].T+a["S"]
    crosses=dict(stone=hits(triangles(mesh["flat"])[-24:],hair),blade=hits(blade,coat),knotFace=hits(knot[[0,5]],coat),
                 cuffRim=hits(visible,coat),crown=hits(paper,hair),
                 finger=hits(hands[distal.ravel()],coat),handShirt=hits(hands,chest))
    gaps={}
    for name,q in dict(tie=triangles(mesh["tie"]),cuff=cuffs,hand=hands,coat=coat).items():
        q=q.reshape(-1,3)
        gap=np.maximum(q[:,1]-room.TOP,room.EDGE-q[:,2])
        gaps[name+"Table"]=float(gap.min())
        # The brass edge extends 1.5 mm towards the seated men.
        y=clipped_y(q.reshape(-1,3,3),room.EDGE-.0015)
        if y.size:
            gaps[name+"Table"]=min(gaps[name+"Table"],float(y.min()-room.TOP))
    legs=triangles(mesh[k+"weave"])
    gaps["kneeApron"]=float(room.APRON-clipped_y(legs,room.EDGE+.065).max())
    gaps["kneeTop"]=float(.701-clipped_y(legs,room.EDGE).max())
    seat=clipped_y(legs,room.BENCH_Z+.229,front=False)
    foot=mesh["elm"][:,1]
    # Both are points of intended contact, measured to float32 tolerance.
    assert abs(seat.min()-room.PAD)<1e-6 and abs(foot.min())<1e-6
    for name,q in dict(hands=hands,cuffs=cuffs).items():
        q=q.reshape(-1,3)
        # Conservative radial allowance for each handle.
        gaps[name+"Cups"]=float(min(np.linalg.norm(q[:,[0,2]]-c[[0,2]],axis=1).min()-.093 for c in room.MUGS.values()))
    return dict(counts={name:len(v)//3 for name,v in mesh.items()}, triangles=len(p),
                zero=int((double<1e-12).sum()), duplicates=duplicate, loops=loops,
                join=error, clearance=gaps, crossings={key:l for key,l in crosses.items() if l})

def audit(frames,strict=True):
    play.setup(180,0)
    play.data()
    result={}
    for k in "MG":
        info=dict(eyeRGB=eyes(k), worst={},frames=len(frames),issues=[])
        result[k]=info
        for f in frames:
            q=examine(k,f)
            if "triangles" not in info:
                info.update({key:q[key] for key in ("triangles","counts","loops")})
                info["percentFrom7500"]=round(100*(info["triangles"]/7500-1),3)
            assert info["counts"]==q["counts"],(k,f,q["counts"])
            for name,value in q["clearance"].items():
                if name not in info["worst"] or value<info["worst"][name][0]:
                    info["worst"][name]=[value,f]
            for name in ("zero","duplicates","join"):
                info[name]=max(info.get(name,0),q[name])
            if q["crossings"]:
                info["issues"].append([f,q["crossings"]])
        print(k,info["triangles"],info["percentFrom7500"],"percent",info["worst"],
              "zero, duplicates, join",info["zero"],info["duplicates"],info["join"],
              "crossings",len(info["issues"]),info["issues"][:2],flush=True)
    sound.dump(V/("cast.json" if strict else "probe.json"),result)
    if strict:
        for k,info in result.items():
            assert not info["issues"] and not info["duplicates"] and not info["zero"]
            assert info["join"]<1e-9 and min(v[0] for v in info["worst"].values())>=0
            assert abs(info["percentFrom7500"])<5 # sanity check, not a target to hit
        print("PASS both dressed figures",len(frames),"frames")

if __name__=="__main__":
    play.data()
    if len(sys.argv)>1:
        audit([int(x) for x in sys.argv[1:]],False)
    else:
        audit(range(play.N))
