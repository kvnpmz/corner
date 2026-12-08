
import json, struct, collections
def load(p):
    raw=open(p,'rb').read(); jlen=struct.unpack('<I',raw[12:16])[0]
    return json.loads(raw[20:20+jlen])
for p in ["media/cast/carl.glb","media/ctl/blue-soldier.glb"]:
    js=load(p); n=js["nodes"]
    par=collections.defaultdict(list)
    for i,nd in enumerate(n):
        for c in nd.get("children",[]): par[c].append(i)
    multi={c:ps for c,ps in par.items() if len(ps)>1}
    print(p)
    print("  nodes:",len(n),"  nodes with >1 parent:",len(multi))
    if multi: print("  e.g.:", {c:[n[x].get('name') for x in ps] for c,ps in list(multi.items())[:4]})
    print("  node0 children:",len(n[0].get("children") or []))
