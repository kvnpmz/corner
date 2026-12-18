"""Inspection geometry. The live shader drives paint, unavailable in glTF."""
import sys
from pathlib import Path
import numpy as np
from readings import HERE,V,sound
import play
sys.path.append(str(HERE.parent/"kit"))
import glb
assert Path(glb.__file__).resolve()==HERE.parent/"kit/glb.py"

def export(k,f,dest):
    wr=glb.Writer()
    pose,batch=play.person(k,play.rows(f)[k],f)
    prims=[]
    for name,v in batch.pack().items():
        n=v[:,3:6].copy()
        n/=np.maximum(1e-10,np.linalg.norm(n,axis=-1,keepdims=True))
        n[np.linalg.norm(n,axis=1)<.8]=[0,1,0]
        mat=wr.material(name,[.68,.64,.56,1])
        prims.append(dict(P=v[:,:3],N=n,UV=v[:,6:8],IDX=np.arange(len(v)).reshape(-1,3),MAT=mat))
    wr.mesh(k,prims)
    wr.js["nodes"]=[dict(name=k,mesh=0)]
    wr.js["scenes"][0]["nodes"]=[0]
    for key in ("skins","animations","samplers","images","textures"):
        del wr.js[key]
    path=dest/f"{k}-{f:03}.glb"
    wr.save(path)
    read,_=glb.read(path)
    count=sum(read["accessors"][p["indices"]]["count"]//3 for p in read["meshes"][0]["primitives"])
    points=np.vstack([p["P"] for p in prims])
    return dict(name=path.name,sha256=sound.digest(path),triangles=count,
                bounds=[points.min(0).tolist(),points.max(0).tolist()])

if __name__=="__main__":
    play.setup(180,0)
    play.data()
    dest=V/"poses"
    dest.mkdir(exist_ok=True)
    models=[export(k,f,dest) for k,frames in [
        ("M",[0,138,320,495,710,751,879,1073,1112,1460,1515]),
        ("G",[215,939,1379]),("C",[81,420,873,1034,1164,1307,1458,1515,1545]),("F",[813,1222])]
        for f in frames]
    sound.dump(dest/"source.json",models)
    print("PASS export",len(models))
