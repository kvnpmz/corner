
import json, struct, numpy as np
def load(p):
    raw=open(p,'rb').read(); jlen=struct.unpack('<I',raw[12:16])[0]
    js=json.loads(raw[20:20+jlen]); off=20+jlen
    blen=struct.unpack('<I',raw[off:off+4])[0]
    return js, raw[off+8:off+8+blen]
js,b=load("media/ctl/blue-soldier.glb")
n=js["nodes"]
print("node0:", n[0]["name"], "children", len(n[0]["children"]))
print("node1:", {k:v for k,v in n[1].items() if k!='children'}, "nchildren", len(n[1].get("children") or []))
print("node2:", n[2]["name"], {k:v for k,v in n[2].items() if k!='children'})
print("node35..48:", [(i,n[i].get("name"),"mesh" in n[i],"skin" in n[i]) for i in range(35,49)])
print("skin0 joints[0:4]:", js["skins"][0]["joints"][:4])
print("skin0 IBM accessor:", js["accessors"][js["skins"][0]["inverseBindMatrices"]])
for an in js["animations"]:
    tg=sorted(set(ch["target"]["node"] for ch in an["channels"]))
    print(an["name"],"channels",len(an["channels"]),"nodes",tg[:6])
    s=an["samplers"][0]; print("  sampler0",{k:v for k,v in s.items()})
