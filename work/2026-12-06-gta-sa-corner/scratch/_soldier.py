
import json, struct, sys
def load(p):
    raw=open(p,'rb').read(); jlen=struct.unpack('<I',raw[12:16])[0]
    return json.loads(raw[20:20+jlen])
js=load("media/ctl/blue-soldier.glb")
print("nodes 0..4:")
for i in range(5):
    n=js["nodes"][i]
    print(" ",i,{k:v for k,v in n.items() if k!='children'},"children:",(n.get("children") or [])[:6])
print("skins[0]:", {k:(v if k!='joints' else v[:5]) for k,v in js["skins"][0].items()})
print("skin count", len(js["skins"]))
for an in js["animations"]:
    tg=set(ch["target"]["node"] for ch in an["channels"])
    print(an["name"], "channels",len(an["channels"]), "target nodes", sorted(tg)[:8], "...")
    # durations
    import numpy as np
    d=[]
    for ch in an["channels"]:
        s=an["samplers"][ch["sampler"]]
        a=js["accessors"][s["input"]]
        d.append(a.get("max",[None])[0])
    print("   max t:", max(x for x in d if x is not None))
print("generator:", js["asset"])
