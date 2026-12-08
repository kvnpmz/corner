
import sys, collections, json, struct
def load(p):
    raw=open(p,'rb').read(); jlen=struct.unpack('<I',raw[12:16])[0]
    return json.loads(raw[20:20+jlen])
import glob
for p in sorted(glob.glob("media/cast/*.glb")):
    js=load(p)
    if not js.get("skins"): 
        print("%-30s no skin (%d anims)" % (p.split('/')[-1], len(js.get("animations",[]))))
        continue
    n=js["nodes"]; par=collections.defaultdict(list)
    for i,nd in enumerate(n):
        for c in nd.get("children",[]): par[c].append(i)
    multi=[c for c,pp in par.items() if len(pp)>1]
    print("%-30s joints %2d  double-parented %2d  scene roots %s" % (p.split('/')[-1], len(js["skins"][0]["joints"]), len(multi), js["scenes"][0]["nodes"]))
