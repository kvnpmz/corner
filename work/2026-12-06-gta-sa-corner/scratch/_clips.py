
import sys, os
sys.path.insert(0, "kit")
import glb, numpy as np
js, b = glb.read("media/cast/carl.glb")
for an in js["animations"]:
    print("==", an.get("name"))
    for ch in an["channels"]:
        s = an["samplers"][ch["sampler"]]
        out = glb.accessor(js, b, s["output"]).astype(float)
        inp = glb.accessor(js, b, s["input"]).astype(float).ravel()
        node = js["nodes"][ch["target"]["node"]].get("name")
        rng = out.max(axis=0) - out.min(axis=0)
        print("   %-12s t=%s n=%d  first=%s  last=%s  spread=%.4f" % (node, np.round(inp[:4],3), len(inp), np.round(out[0],3), np.round(out[-1],3), rng.max()))
