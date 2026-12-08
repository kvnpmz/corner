"""_staticpose.py - the oracle.  Skin carl.glb's mesh on the CPU with the glTF spec's own formula,
using the joint indices the exporter computed (fig.J, the fix), the file's own bind matrices and
the file's own Walk clip, and write each sample out as a static glb in the same materials and
texture.  Rendering those and comparing them with raea's own playback of the patched rig says
whether raea's clip player produces the same pose, not merely a moving picture.
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glb            # noqa: E402
import cast as castmod  # noqa: E402

OUT = os.path.join(HERE, "anim", "media", "oracle")
ACTOR = dict(name="carl", height=1.82, build="average", skin="dark",
             shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
KEYS = ("skin", "shirt", "trousers", "hair", "shoe")


def trs(node):
    M = np.eye(4)
    x, y, z, w = np.array(node.get("rotation", [0, 0, 0, 1]), np.float64)
    s = np.array(node.get("scale", [1, 1, 1]), np.float64)
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M[:3, :3] = R * s[None, :]
    M[:3, 3] = np.array(node.get("translation", [0, 0, 0]), np.float64)
    return M


def parents(js):
    p = {}
    for i, n in enumerate(js["nodes"]):
        for c in n.get("children", []):
            p[c] = i
    return p


def walk_worlds(js, b, clip, t):
    """world matrix of every node with the clip's rotation applied at time t"""
    rot = {}
    for an in js["animations"]:
        if an.get("name") != clip:
            continue
        for ch in an["channels"]:
            if ch["target"]["path"] != "rotation":
                continue
            s = an["samplers"][ch["sampler"]]
            ts = glb.accessor(js, b, s["input"]).astype(np.float64).ravel()
            vs = glb.accessor(js, b, s["output"]).astype(np.float64)
            i = int(np.clip(np.searchsorted(ts, t, "right") - 1, 0, len(ts) - 1))
            j = min(i + 1, len(ts) - 1)
            span = ts[j] - ts[i]
            u = 0.0 if span <= 0 else float(np.clip((t - ts[i]) / span, 0, 1))
            q0, q1 = vs[i], vs[j]
            if np.dot(q0, q1) < 0:
                q1 = -q1
            q = q0 * (1 - u) + q1 * u
            rot[ch["target"]["node"]] = q / np.linalg.norm(q)
    par = parents(js)
    W = {}

    def world(i):
        if i in W:
            return W[i]
        n = dict(js["nodes"][i])
        if i in rot:
            n["rotation"] = rot[i].tolist()
        M = trs(n)
        W[i] = (world(par[i]) @ M) if i in par else M
        return W[i]

    for i in range(len(js["nodes"])):
        world(i)
    return W


def cpu_skin(js, b, fig, clip, t, use_fig_joints=True):
    W = walk_worlds(js, b, clip, t)
    sk = js["skins"][0]
    joints = sk["joints"]
    IBM = glb.accessor(js, b, sk["inverseBindMatrices"]).astype(np.float64)
    IBM = IBM.reshape(-1, 4, 4).transpose(0, 2, 1)
    JM = np.stack([W[j] @ IBM[k] for k, j in enumerate(joints)])
    out = []
    for mi, key in enumerate(KEYS):
        sel = np.where(fig.FM == mi)[0]
        corn = fig.F[sel].reshape(-1)
        P = fig.V[corn]
        if use_fig_joints:
            # fig.W is bone-major (a column per bone); the joint a weight belongs to is that
            # column's index.  Taking fig.W's columns as slot indices is the exporter's bug.
            Wb = fig.W[corn]
            order = np.argsort(-Wb, axis=1)[:, :2]
            Ji = order.astype(np.int64)
            Wt = np.take_along_axis(Wb, order, 1).astype(np.float64)
            Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6)
        else:
            raise SystemExit("no")
        Ph = np.concatenate([P, np.ones((len(P), 1))], 1)
        acc = np.zeros_like(Ph)
        for s in range(2):
            m = Wt[:, s] > 0
            acc[m] += Wt[m, s, None] * np.einsum("nij,nj->ni", JM[Ji[m, s]], Ph[m])
        out.append(acc[:, :3])
    return out


def write_static(js_src, b_src, posed, path):
    """a static copy of carl.glb carrying the posed vertices, same materials and atlas"""
    js = json.loads(json.dumps(js_src))
    blob = bytearray(b_src)
    for mi, prim in enumerate(js["meshes"][0]["primitives"]):
        a_i = prim["attributes"]["POSITION"]
        a = js["accessors"][a_i]
        bv = js["bufferViews"][a["bufferView"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        P = np.ascontiguousarray(posed[mi], np.float32)
        blob[off:off + P.nbytes] = P.tobytes()
        a["min"] = [float(x) for x in P.min(0)]
        a["max"] = [float(x) for x in P.max(0)]
        for k in ("JOINTS_0", "WEIGHTS_0"):
            prim["attributes"].pop(k, None)
    js["skins"] = []
    keep = [0]
    js["nodes"] = [{"name": "carl_pose", "mesh": 0}]
    js["scenes"][0]["nodes"] = [0]
    js["animations"] = []
    js["buffers"] = [{"byteLength": len(blob)}]
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * ((-len(jb)) % 4)
    total = 12 + 8 + len(jb) + 8 + len(blob)
    open(path, "wb").write(b"glTF" + struct.pack("<II", 2, total)
                           + struct.pack("<I", len(jb)) + b"JSON" + jb
                           + struct.pack("<I", len(blob)) + b"BIN\x00" + bytes(blob))


def main():
    os.makedirs(OUT, exist_ok=True)
    js, b = glb.read(os.path.join(ROOT, "media", "cast", "carl.glb"))
    fig = castmod.Figure(**ACTOR)
    fig.build_rig()
    fig.assemble()
    # the clip is 1.2 s and the render is 30 fps, so 40 frames are 1.333 s: one loop plus a bit
    for f in (0, 9, 18, 27):
        t = f / 30.0
        posed = cpu_skin(js, b, fig, "Walk", t)
        p = os.path.join(OUT, "carl_walk_t%02d.glb" % f)
        write_static(js, b, posed, p)
        head = posed[0]
        print("t=%.3f s -> %s   foot y range %.4f..%.4f" % (t, os.path.basename(p),
                                                            head[:, 1].min(), head[:, 1].max()))


if __name__ == "__main__":
    main()
