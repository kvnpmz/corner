
import sys, numpy as np
sys.path.insert(0, "kit")
import glb
js, b = glb.read("media/cast/carl.glb")
print("skin json:", {k:v for k,v in js["skins"][0].items() if k!="joints"})
a = js["accessors"][js["skins"][0]["inverseBindMatrices"]]
print("IBM accessor:", a)
bv = js["bufferViews"][a["bufferView"]]
print("IBM bufferView:", bv)
raw = glb.accessor(js, b, js["skins"][0]["inverseBindMatrices"]).astype(np.float64).reshape(-1,16)
for k in range(len(raw)):
    nm = js["nodes"][js["skins"][0]["joints"][k]].get("name")
    print("  %-12s raw16=%s" % (nm, np.round(raw[k],4).tolist()))
    break
print("...")
for k in [1,3,9]:
    nm = js["nodes"][js["skins"][0]["joints"][k]].get("name")
    print("  %-12s raw16=%s" % (nm, np.round(raw[k],4).tolist()))
