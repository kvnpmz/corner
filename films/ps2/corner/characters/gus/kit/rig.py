"""rig.py - pose the MakeHuman base mesh with its own default skeleton and weights (CC0).

Rotations are given per bone as Euler degrees (x, y, z) in the rest pose's world axes
(x the character's left, y up, z forward) and are inherited down the chain, so a bone's
rotation turns everything below it about its own head joint. Skinning is linear blend.
"""
import json
import os

import numpy as np

RIG = "/workspace/tools/makehuman/makehuman/data/rigs"


def rot(deg):
    ax, ay, az = np.radians(deg)
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


class Rig:
    def __init__(self, v):
        skel = json.load(open(os.path.join(RIG, "default.mhskel")))
        joints = {k: v[idx].mean(0) for k, idx in skel["joints"].items()}
        self.bones = skel["bones"]
        self.head = {b: joints[d["head"]] for b, d in self.bones.items()}
        self.tail = {b: joints[d["tail"]] for b, d in self.bones.items()}
        order, seen = [], set()

        def visit(b):
            if b in seen:
                return
            p = self.bones[b]["parent"]
            if p:
                visit(p)
            seen.add(b)
            order.append(b)

        for b in self.bones:
            visit(b)
        self.order = order
        w = json.load(open(os.path.join(RIG, "default_weights.mhw")))["weights"]
        self.weights = {b: np.array(pairs) for b, pairs in w.items()}

    def pose(self, v, angles, skin=True):
        rw, hp = {}, {}
        for b in self.order:
            p = self.bones[b]["parent"]
            local = rot(angles.get(b, (0, 0, 0)))
            if p:
                rw[b] = rw[p] @ local
                hp[b] = hp[p] + rw[p] @ (self.head[b] - self.head[p])
            else:
                rw[b] = local
                hp[b] = self.head[b]
        self.rw, self.hp = rw, hp
        if not skin:
            return None
        out = np.zeros_like(v)
        total = np.zeros(len(v))
        for b, pairs in self.weights.items():
            if b not in rw or not len(pairs):
                continue
            idx = pairs[:, 0].astype(int)
            wt = pairs[:, 1]
            out[idx] += wt[:, None] * ((v[idx] - self.head[b]) @ rw[b].T + hp[b])
            total[idx] += wt
        moved = total > 1e-6
        out[moved] /= total[moved][:, None]
        out[~moved] = v[~moved]
        self.rw, self.hp = rw, hp
        return out

    def bone_tip(self, b):
        """Posed tail of a bone (after pose())."""
        return self.hp[b] + self.rw[b] @ (self.tail[b] - self.head[b])
