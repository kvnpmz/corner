"""One-time fit using Sunbreak's MakeHuman body and V3's quadric reducer."""

import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "src"))
import body
import mh
import pose
from model import Mesh, data, norm, tri


def reduce(poses, f, corners, importance, goal):
    # 'corners' indexes the source UV or weave per corner. This also keeps
    # both sides of split charts intact at the back of the head and sleeves.
    n = poses.shape[1]
    source = np.arange(f.size).reshape(f.shape)
    chart = np.zeros(n, int)
    chart[f] = source
    uv = corners.reshape(f.size, -1)
    locked = np.zeros(n, bool)
    locked[f[(abs(uv[chart[f]] - corners) > 1e-7).any(axis=-1)]] = True
    pairs = np.stack([f, np.roll(f, -1, axis=1)], axis=2).reshape(-1, 2)
    edges, count = np.unique(np.sort(pairs, axis=1), axis=0, return_counts=True)
    locked[edges[count != 2]] = True

    # Sum squared distances to incident planes across expressions in mm.
    Q = np.zeros((len(poses), n, 4, 4))
    for k, p in enumerate(poses):
        a, b, c = p[f].transpose(1, 0, 2)
        normals = norm(np.cross(b - a, c - a))
        planes = np.c_[normals, -(normals * a).sum(1)]
        for vi in f.T:
            np.add.at(Q[k], vi, planes[:, :, None] * planes[:, None, :])
    xyz = np.pad(poses, ((0, 0), (0, 0), (0, 1)), constant_values=1)
    while len(f) > goal:
        edges = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
        src, dst = np.concatenate([edges, edges[:, ::-1]]).T
        valid = ~(locked[src] | locked[dst])
        src, dst = src[valid], dst[valid]
        target = xyz[:, dst]
        err = np.einsum("ali,alij,alj->al", target, Q[:, src], target).mean(0)
        err += 0.005 * ((poses[0, src] - poses[0, dst]) ** 2).sum(1)
        err *= importance[src]

        incident = [[] for _ in range(n)]
        for fi, (a, b, c) in enumerate(f):
            incident[a].append(fi)
            incident[b].append(fi)
            incident[c].append(fi)
        busy = np.zeros(n, bool)
        rep = np.arange(n)
        want = (len(f) - goal) // 2
        done = 0
        for k in np.argsort(err):
            i, j = src[k], dst[k]
            if busy[i] or busy[j]:
                continue
            left, right = f[incident[i]], f[incident[j]]
            if len(set(left.ravel()) & set(right.ravel())) != 4:
                continue
            stay = left[~(left == j).any(1)]
            if not len(stay):
                continue
            pair = stay[stay != i].reshape(-1, 2)
            a, b = poses[:, pair].transpose(2, 0, 1, 3)
            old = np.cross(b - a, poses[:, i, None] - a)
            new = np.cross(b - a, poses[:, j, None] - a)
            if np.any((norm(old) * norm(new)).sum(-1) < 0.5):
                continue
            busy[left] = busy[right] = True
            rep[i] = j
            done += 1
            if done == want:
                break
        if not done:
            raise RuntimeError(f"No valid edge collapses at {len(f)} triangles")
        ii = np.flatnonzero(rep != np.arange(n))
        Q[:, rep[ii]] += Q[:, ii]
        g = rep[f]
        source[g != f] = chart[g[g != f]]
        keep = (np.diff(np.sort(g, axis=1), axis=1) > 0).all(1)
        f, source = g[keep], source[keep]
    ids, local = np.unique(f, return_inverse=True)
    assert len(f) == goal
    print(f"{len(f)} triangles on {len(ids)} vertices", flush=True)
    return ids, local.reshape(-1, 3), source


def skeleton(b):
    h = np.load(data / "renzo.npz")
    err, vertex = cKDTree(b.unscaled).query(h["base"])
    assert err.max() < 1e-8
    mouth = {}
    for key in ("open", "pursing", "parling", "part-later"):
        path = "expression/units/caucasian/mouth-" + key
        mouth[key] = 0.1 * mh.morph(len(b.rest), {path: 1.0})[vertex]
    np.savez_compressed(
        data / "skeleton.npz",
        bones=b.order,
        names=b.names,
        parent=[b.bones[n]["parent"] or "" for n in b.order],
        heads=[b.head[n] for n in b.order],
        tails=[b.tail[n] for n in b.order],
        **mouth,
    )


def hands(b, goal):
    # Keep one ring of wrist inside the cuff. Preserve every finger chain,
    # balancing the reduction over the relaxed and folded shapes.
    xf = []
    for t in (0, 2.54, 4.1):
        R, P, _, _ = pose.solve(b, pose.performance(t))
        xf.append(b.skin(R, P)[0])
    allposes = np.stack([b.rest, *xf]) * 1000
    out = {}
    for side, s in (("L", 1), ("R", -1)):
        wr, el = b.head["wrist." + side], b.head["lowerarm01." + side]
        along = (b.rest - wr) @ norm(wr - el)
        mask = (along > -0.035) & (s * b.rest[:, 0] > 0.32)
        f = tri(b.faces[mask[b.faces].all(1)])
        vertices, idx = np.unique(f, return_inverse=True)
        f = idx.reshape(-1, 3)
        tone = 1 - 0.18 * np.clip((along[vertices] - 0.085) / 0.09, 0, 1)
        _, palm = pose.hand_frame(b, side, s)
        tone *= 1 - 0.17 * np.clip(body.normals(b.rest, b.faces)[vertices] @ palm, 0, 1)
        ids, faces, _ = reduce(
            allposes[:, vertices],
            f,
            np.zeros((*f.shape, 2)),
            np.where(along[vertices] > 0.084, 1.8, 1.0),
            goal,
        )
        sel = vertices[ids]
        out[side + "xyz"] = b.rest[sel]
        out[side + "weight"] = b.W[sel]
        out[side + "faces"] = faces
        out[side + "color"] = tone[ids]
        out[side + "uv"] = (
            np.stack([b.rest[sel] @ norm(np.cross(palm, norm(wr - el))), along[sel]], 1) * 6
        )
        if side == "L":
            bone = "finger4-1.L"
            a, z = b.head[bone], b.tail[bone]
            axis = norm(z - a)
            c = (a + z) / 2
            verts = b.rest[b.W[:, b.index[bone]] > 0.45]
            q = verts[abs((verts - c) @ axis) < 0.009]
            mid = q.mean(0)
            out["ring"] = mid - ((mid - c) @ axis) * axis - a
    np.savez_compressed(data / "hands.npz", **out)


def wardrobe():
    # Sample V3's original shell and hair. Reapply the same retained
    # vertex and corner indices to the posed control mesh in V4.
    import importlib.util

    src = here.parent / "v3/src"

    def original(name):
        spec = importlib.util.spec_from_file_location("original_" + name, src / (name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    old = original("actor")
    old.jacket = original("jacket")
    old.jacket.pattern = dict(np.load(here.parent / "v3/data/coat.npz"))

    class Capture(Mesh):
        def mesh(self, p, f, uv, c, tex="grain", soft=0, spec=0, n=None):
            if tex == "shell":
                self.xyz = p * 1000
                self.weave = c
            if tex == "locks" and not hasattr(self, "hair"):
                self.hair = (p * 1000, tri(f), uv)

    samples = []
    for frame in (0, 58, 98, 124, 179):
        cap = Capture()
        old.draw(cap, frame / 30)
        samples.append(cap.xyz)
    p, f, uv = cap.hair
    corners = uv[f]
    f[f >= 217] = 217
    valid = (np.diff(np.sort(f, axis=1), axis=1) > 0).all(1)
    wt = np.where(p[:, 2] > 0, 3.0, 0.6)
    ids, faces, src = reduce(p[None], f[valid], corners[valid], wt, 250)
    np.savez_compressed(
        data / "hair.npz", ids=ids, faces=faces, uv=corners[valid].reshape(-1, 2)[src]
    )
    d = old.jacket.pattern
    _, y, z = samples[0].T
    weight = np.where((y > -115) & (z > -10), 8.0, 1.0)
    weight[(z < -35)] *= 0.12
    ids, faces, src = reduce(np.stack(samples), d["faces"], cap.weave, weight, 1348)
    np.savez_compressed(
        data / "coat.npz", ids=d["ids"][ids], faces=faces, weave=d["weave"].ravel()[src]
    )


if __name__ == "__main__":
    b = body.Body()
    skeleton(b)
    hands(b, 310)
    wardrobe()
