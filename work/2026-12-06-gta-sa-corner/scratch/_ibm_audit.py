"""_ibm_audit.py - read a cast glb and report, per joint, the inverseBindMatrix it ships and
the inverse of the joint's own rest-pose world transform, so the two can be compared."""
import sys, os, json
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kit"))
import glb


def trs(node):
    if "matrix" in node:
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
    t = np.array(node.get("translation", [0, 0, 0]), dtype=np.float64)
    r = np.array(node.get("rotation", [0, 0, 0, 1]), dtype=np.float64)  # x,y,z,w
    s = np.array(node.get("scale", [1, 1, 1]), dtype=np.float64)
    x, y, z, w = r
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])
    M = np.eye(4)
    M[:3, :3] = R * s[None, :]
    M[:3, 3] = t
    return M


def main(path):
    js, b = glb.read(path)
    print("== %s" % path)
    print("nodes %d meshes %d skins %d animations %d"
          % (len(js["nodes"]), len(js["meshes"]), len(js["skins"]), len(js["animations"])))
    parent = {}
    for i, n in enumerate(js["nodes"]):
        for c in n.get("children", []):
            parent[c] = i

    def world(i, over=None):
        M = np.eye(4)
        chain = []
        while True:
            chain.append(i)
            if i in parent:
                i = parent[i]
            else:
                break
        for k in reversed(chain):
            M = M @ trs(js["nodes"][k])
        return M

    for si, sk in enumerate(js["skins"]):
        joints = sk["joints"]
        acc = js["accessors"][sk["inverseBindMatrices"]]
        IBM = glb.accessor(js, b, sk["inverseBindMatrices"]).astype(np.float64)
        IBM = IBM.reshape(-1, 4, 4).transpose(0, 2, 1)  # column-major in file
        print("\n-- skin %d: %d joints, IBM accessor %d (%s, count %d), skeleton=%s"
              % (si, len(joints), sk["inverseBindMatrices"], js["meshes"][0]["name"],
                 acc["count"], sk.get("skeleton")))
        n_id = 0
        worst = 0.0
        worst_j = None
        for k, j in enumerate(joints):
            name = js["nodes"][j].get("name", "?")
            M = world(j)
            try:
                inv = np.linalg.inv(M)
            except np.linalg.LinAlgError:
                inv = np.full((4, 4), np.nan)
            d = float(np.abs(IBM[k] - inv).max())
            is_id = bool(np.allclose(IBM[k], np.eye(4), atol=1e-6))
            n_id += is_id
            if d > worst:
                worst, worst_j = d, name
            print("  [%2d] %-22s node %3d  id=%-5s |IBM - inv(rest)|max=%.3e  IBM trans=%s"
                  % (k, name, j, is_id, d, np.round(IBM[k][:3, 3], 3)))
        print("  identity IBMs: %d / %d ; worst mismatch %.3e on %s"
              % (n_id, len(joints), worst, worst_j))

        # rest-pose node translations for reference
        print("  joint rest translations:")
        for k, j in enumerate(joints):
            n = js["nodes"][j]
            print("    %-22s T=%s R=%s S=%s"
                  % (n.get("name", "?"), np.round(n.get("translation", [0, 0, 0]), 3),
                     np.round(n.get("rotation", [0, 0, 0, 1]), 3),
                     np.round(n.get("scale", [1, 1, 1]), 3)))

    for ai, an in enumerate(js["animations"]):
        paths = {}
        tmin, tmax = 1e9, -1e9
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            ta = js["accessors"][s["input"]]
            tmin = min(tmin, ta["min"][0])
            tmax = max(tmax, ta["max"][0])
            paths[ch["target"]["path"]] = paths.get(ch["target"]["path"], 0) + 1
        print("\n-- animation %d '%s': %d channels %s, t=%.3f..%.3f s"
              % (ai, an.get("name", ""), len(an["channels"]), paths, tmin, tmax))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
