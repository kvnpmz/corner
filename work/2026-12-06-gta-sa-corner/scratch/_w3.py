"""_w3.py - exact per-joint skin weight mass in carl.glb, and which joints any clip actually
animates, so 'how much of the body can move' is a number rather than an impression."""
import sys, os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kit"))
import glb

path = sys.argv[1] if len(sys.argv) > 1 else "media/cast/carl.glb"
js, b = glb.read(path)
sk = js["skins"][0]
joints = sk["joints"]
names = [js["nodes"][j].get("name") for j in joints]

mass = np.zeros(len(joints))
count = np.zeros(len(joints))
nz_mass = np.zeros(len(joints))
for prim in js["meshes"][0]["primitives"]:
    J = glb.accessor(js, b, prim["attributes"]["JOINTS_0"]).astype(np.int64)
    W = glb.accessor(js, b, prim["attributes"]["WEIGHTS_0"]).astype(np.float64)
    assert J.shape == W.shape and J.ndim == 2 and J.shape[1] == 4, (J.shape, W.shape)
    for s in range(4):
        j = J[:, s]
        w = W[:, s]
        nz = w > 0
        mass += np.bincount(j[nz], w[nz], minlength=len(joints))
        count += np.bincount(j[nz], minlength=len(joints))
        nz_mass += np.bincount(j[nz], np.ones(nz.sum()), minlength=len(joints))

print("%s: %d prims, %d verts, %d joints"
      % (path, len(js["meshes"][0]["primitives"]),
         sum(glb.accessor(js, b, p["attributes"]["POSITION"]).shape[0]
             for p in js["meshes"][0]["primitives"]), len(joints)))
print("  %-12s %10s %8s %8s" % ("joint", "weight", "slots", "verts"))
for k, nm in enumerate(names):
    print("  %-12s %10.1f %8.0f %8.0f" % (nm, mass[k], count[k], nz_mass[k]))
print("  %-12s %10.1f  (should equal the vertex count x 1 influence)" % ("TOTAL", mass.sum()))

anim_joints = set()
for an in js["animations"]:
    for ch in an["channels"]:
        anim_joints.add(ch["target"]["node"])
print("\njoints any clip animates, with their weight mass:")
for j in joints:
    if j in anim_joints:
        k = joints.index(j)
        print("  %-12s mass %8.1f  (%.2f%% of the body)"
              % (names[k], mass[k], 100 * mass[k] / mass.sum()))
print("\njoints NO clip animates, with weight mass:")
tot_silent = 0.0
for j in joints:
    if j not in anim_joints:
        k = joints.index(j)
        tot_silent += mass[k]
        print("  %-12s mass %8.1f  (%.2f%%)" % (names[k], mass[k], 100 * mass[k] / mass.sum()))
print("\nsilent mass: %.1f of %.1f = %.1f%% of the body can never move under any clip"
      % (tot_silent, mass.sum(), 100 * tot_silent / mass.sum()))
