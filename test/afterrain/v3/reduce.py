"""Bake fixed face and coat topology from the adjacent Stella V2 source.

Adapted from Cedar Pass low7500/simplify.py. Only needed to change topology.
"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "v2" / "src"))
import actor
import tailoring
from model import Mesh, norm, tri


class Pose(Mesh):
    def mesh(self, p, f, uv, c, tex="grain", soft=0, spec=0, n=None):
        if tex == "head":
            self.head = p[:len(actor.head["base"])] * 1000
        if tex == "shell":
            self.coat = p * 1000
            self.faces = f
            self.weave = c
            self.blend = spec


def sample(frame):
    pose = Pose()
    actor.draw(pose, frame / 30)
    return pose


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


def portrait(samples):
    d = actor.head
    mask = tailoring.trim()
    f = tri(d["faces"][mask])
    corners = d["uv"][mask]
    uv = np.concatenate([corners[:, [0, 1, 2]], corners[:, [0, 2, 3]]])
    x, y, z = (1000 * d["base"]).T
    # Prioritize the mouth and eyelids. Most of the scalp lies under hair.
    weight = np.ones(len(x))
    weight[(y > 42) | (z < -12)] = 0.04
    weight[abs(x) > 69] = 0.36
    weight[(abs(y) < 10) & (z > 55)] = 5
    weight[(abs(y + 69) < 10) & (z > 79)] = 3
    ids, faces, src = reduce(np.array([s.head for s in samples]), f, uv, weight, 3256)
    result = {k: d[k][ids] for k in ("base", "smile", "close", "brow", "inner", "squint")}
    edge = np.searchsorted(ids, tailoring.EDGE)
    assert np.array_equal(ids[edge], tailoring.EDGE)
    np.savez_compressed(here / "data/renzo.npz", **result, eye=d["eye"], edge=edge,
                        faces=faces, uv=uv.reshape(-1, 2)[src])


def coat(samples):
    s = samples[0]
    f = s.faces.copy()
    # Eliminate subdivision midpoints at the opening to share the exact
    # 42 edges of the knit. Each midpoint belongs to one boundary edge.
    n = tailoring.N
    rim = np.arange(n)
    mid = f[4 * rim + 2, 1]
    assert np.allclose(s.coat[mid], (s.coat[rim] + s.coat[np.roll(rim, -1)]) / 2)
    rep = np.arange(len(s.coat))
    rep[mid] = rim
    g = rep[f]
    keep = (np.diff(np.sort(g, axis=1), axis=1) > 0).all(1)
    # Copy the appropriate chart at either end of each original edge.
    slots = np.arange(f.size).reshape(f.shape)
    for i, j in zip(mid, rim):
        candidates = slots[f == j]
        weave_u = s.weave.reshape(-1, 3)[candidates, 0]
        slots[f == i] = candidates[np.argmin(abs(s.weave[f == i, 0, None] - weave_u), axis=1)]
    slots = slots[keep]
    corners = s.weave.reshape(-1, 3)[slots]
    x, y, z = s.coat.T
    weight = np.ones(len(x))
    weight[(z < -15) | (y < -240)] = 0.065
    weight[(y > -130) & (z > 35)] = 2.8
    weight[(s.blend > 7.01) & (s.blend < 7.39)] *= 2
    ids, faces, src = reduce(np.array([t.coat for t in samples]), g[keep], corners, weight, 1658)
    np.savez_compressed(here / "data/coat.npz", ids=ids, faces=faces, weave=slots.ravel()[src])


if __name__ == "__main__":
    poses = [sample(f) for f in (0, 50, 62, 84, 106, 124, 179)]
    portrait(poses)
    coat(poses)
