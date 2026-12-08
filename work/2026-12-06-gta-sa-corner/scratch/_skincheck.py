"""_skincheck.py - skin carl.glb on the CPU with the file's own JOINTS_0, WEIGHTS_0,
inverseBindMatrices and Walk clip (the glTF spec's formula), and report how far the mesh
actually moves.  Also compares against the exporter's baked static pose (carl_Walk0.glb) so the
intended motion is known.
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kit"))
import glb


def trs(node):
    if "matrix" in node:
        return np.array(node["matrix"], np.float64).reshape(4, 4).T
    t = np.array(node.get("translation", [0, 0, 0]), np.float64)
    x, y, z, w = np.array(node.get("rotation", [0, 0, 0, 1]), np.float64)
    s = np.array(node.get("scale", [1, 1, 1]), np.float64)
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4)
    M[:3, :3] = R * s[None, :]
    M[:3, 3] = t
    return M


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
                     w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def sample_clip(js, b, clip_name, t):
    """node -> rotation quaternion at time t (LINEAR, hold outside)"""
    out = {}
    for an in js["animations"]:
        if an.get("name") != clip_name:
            continue
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            times = glb.accessor(js, b, s["input"]).astype(np.float64).ravel()
            vals = glb.accessor(js, b, s["output"]).astype(np.float64)
            if ch["target"]["path"] != "rotation":
                continue
            i = int(np.clip(np.searchsorted(times, t, "right") - 1, 0, len(times) - 1))
            j = min(i + 1, len(times) - 1)
            span = times[j] - times[i]
            u = 0.0 if span <= 0 else float(np.clip((t - times[i]) / span, 0, 1))
            q0, q1 = vals[i], vals[j]
            if np.dot(q0, q1) < 0:
                q1 = -q1
            q = q0 * (1 - u) + q1 * u
            out[ch["target"]["node"]] = q / np.linalg.norm(q)
    return out


def world_transforms(js, overrides=None):
    parent = {}
    for i, n in enumerate(js["nodes"]):
        for c in n.get("children", []):
            parent[c] = i
    W = {}
    order = []
    seen = set()

    def visit(i):
        if i in seen:
            return
        seen.add(i)
        if i in parent:
            visit(parent[i])
        order.append(i)

    for i in range(len(js["nodes"])):
        visit(i)
    for i in order:
        node = js["nodes"][i]
        local = trs(node)
        if overrides and i in overrides:
            node = dict(node)
            node["rotation"] = overrides[i].tolist()
            local = trs(node)
        W[i] = (W[parent[i]] @ local) if i in parent else local
    return W


def skin(js, b, clip, t):
    W = world_transforms(js, sample_clip(js, b, clip, t) if clip else None)
    sk = js["skins"][0]
    joints = sk["joints"]
    IBM = glb.accessor(js, b, sk["inverseBindMatrices"]).astype(np.float64)
    IBM = IBM.reshape(-1, 4, 4).transpose(0, 2, 1)
    JM = np.stack([W[j] @ IBM[k] for k, j in enumerate(joints)])
    out = []
    for prim in js["meshes"][0]["primitives"]:
        P = glb.accessor(js, b, prim["attributes"]["POSITION"]).astype(np.float64)
        Ji = glb.accessor(js, b, prim["attributes"]["JOINTS_0"]).astype(int)
        Wt = glb.accessor(js, b, prim["attributes"]["WEIGHTS_0"]).astype(np.float64)
        Ph = np.concatenate([P, np.ones((len(P), 1))], axis=1)
        acc = np.zeros_like(Ph)
        for s in range(4):
            for k in range(4):
                pass
        for s in range(Ji.shape[1]):
            w = Wt[:, s]
            m = w > 0
            if not m.any():
                continue
            acc[m] += w[m, None] * np.einsum("nij,nj->ni", JM[Ji[m, s]], Ph[m])
        out.append(acc[:, :3])
    return np.concatenate(out, 0)


def main():
    js, b = glb.read("media/cast/carl.glb")
    rest = skin(js, b, None, 0.0)
    print("rest-pose skin: %d verts, bbox %s .. %s"
          % (len(rest), np.round(rest.min(0), 3), np.round(rest.max(0), 3)))

    for clip, span in [("Walk", 1.2), ("Drive", 2.0), ("Reach", 4.0), ("Stand", 6.0), ("Idle", 3.0)]:
        best = 0.0
        best_t = 0.0
        mover = 0
        for t in np.linspace(0, span, 13):
            p = skin(js, b, clip, float(t))
            d = np.linalg.norm(p - rest, axis=1)
            if d.max() > best:
                best, best_t = d.max(), t
                mover = int((d > 0.005).sum())
        print("  clip %-6s max |rest - posed| = %6.1f mm at t=%.2fs ; verts moving >5 mm: %d / %d"
              % (clip, best * 1000, best_t, mover, len(rest)))

    # what the exporter baked for the same pose (carl_Walk0.glb) - that IS the intended motion
    js0, b0 = glb.read("media/cast/carl_Walk0.glb")
    P0 = []
    for prim in js0["meshes"][0]["primitives"]:
        P0.append(glb.accessor(js0, b0, prim["attributes"]["POSITION"]).astype(np.float64))
    baked = np.concatenate(P0, 0)
    print("\nbaked carl_Walk0.glb: %d verts" % len(baked))
    if len(baked) == len(rest):
        d = np.linalg.norm(baked - rest, axis=1)
        print("  vs rest skin: max %.1f mm, verts >5 mm: %d"
              % (d.max() * 1000, int((d > 0.005).sum())))
    skinned_walk0 = skin(js, b, "Walk", 0.0)
    if len(baked) == len(skinned_walk0):
        d = np.linalg.norm(baked - skinned_walk0, axis=1)
        print("  vs CPU skin at Walk t=0: max %.1f mm, mean %.1f mm" % (d.max() * 1000, d.mean() * 1000))


if __name__ == "__main__":
    main()
