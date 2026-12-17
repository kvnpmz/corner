"""Offline, expression-aware quadric edge reduction. Run after prepare.py."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "src"))
from model import data, ease, mix, norm, sat, tri
from paint import Image, aged, cv, noise, resize, rng


def reduce(h, goal):
    # Match the renderer's diagonal and preserve the original corner UVs along seams.
    f = tri(h["f"])
    uv = np.concatenate([h["uv"][:, [0, 1, 2]], h["uv"][:, [0, 2, 3]]])
    p = h["p"] * 1000.0
    n = len(p)
    tex = np.zeros((n, 2))
    tex[f] = uv
    seams = np.zeros(n, bool)
    seams[f[np.any(uv != tex[f], axis=-1)]] = True
    # Quadrics for open eyes, closed eyes and the final expression.
    poses = np.array([p, p + h["blink"] * 1000, p + h["smile"] * 590 + h["brow"] * 240])
    Q = np.zeros((3, n, 4, 4))
    for j, v in enumerate(poses):
        a, b, c = v[f].transpose(1, 0, 2)
        ns = norm(np.cross(b - a, c - a))
        plane = np.c_[ns, -(ns * a).sum(1)]
        for idx in f.T:
            np.add.at(Q[j], idx, plane[:, :, None] * plane[:, None, :])
    x, y, z = p.T
    importance = 1.0 + 4.0 * ((np.abs(y) < 14) & (z > 51)) + 2.0 * ((np.abs(y + 69) < 11) & (z > 77))
    importance[y > 37] = 0.18
    importance[y < -147] = 0.12
    xyz = np.concatenate([poses, np.ones((3, n, 1))], axis=2)
    while len(f) > goal:
        edges = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [0, 2]]]), axis=1)
        edges, counts = np.unique(edges, axis=0, return_counts=True)
        lock = seams.copy()
        lock[edges[counts != 2]] = True
        src, dst = np.concatenate([edges, edges[:, ::-1]]).T
        valid = ~(lock[src] | lock[dst])
        src, dst = src[valid], dst[valid]
        target = xyz[:, dst]
        err = np.einsum("ali,alij,alj->al", target, Q[:, src], target).mean(0)
        err += 0.006 * ((p[src] - p[dst]) ** 2).sum(1)
        err *= importance[src]
        incident = [[] for _ in range(n)]
        for fi, (a, b, c) in enumerate(f):
            incident[a].append(fi)
            incident[b].append(fi)
            incident[c].append(fi)
        # Collapse disjoint neighborhoods in batches. Disallow folds in any pose.
        busy = np.zeros(n, bool)
        rep = np.arange(n)
        want = (len(f) - goal) // 2
        done = 0
        for k in np.argsort(err):
            i, j = src[k], dst[k]
            if busy[i] or busy[j]:
                continue
            here = f[incident[i]]
            there = f[incident[j]]
            if len(set(here.ravel()) & set(there.ravel())) != 4:
                continue
            stay = here[~(here == j).any(1)]
            if not len(stay):
                continue
            pair = stay[stay != i].reshape(-1, 2)
            a, b = poses[:, pair].transpose(2, 0, 1, 3)
            old = np.cross(b - a, poses[:, i, None] - a)
            new = np.cross(b - a, poses[:, j, None] - a)
            if np.any((norm(old) * norm(new)).sum(-1) < 0.48):
                continue
            busy[here] = True
            busy[there] = True
            rep[i] = j
            done += 1
            if done == want:
                break
        if not done:
            raise RuntimeError("No admissible collapses")
        ii = np.flatnonzero(rep != np.arange(n))
        Q[:, rep[ii]] += Q[:, ii]
        g = rep[f]
        changed = f != g
        uv[changed] = tex[g[changed]]
        ok = (np.diff(np.sort(g, axis=1), axis=1) > 0).all(1)
        f = g[ok]
        uv = uv[ok]
    ids, local = np.unique(f, return_inverse=True)
    result = {k: h[k][ids] for k in ["p", "blink", "smile", "brow"]}
    result.update(f=local.reshape(-1, 3), uv=uv, eye=h["eye"])
    print(f"{len(f)} head triangles, {len(ids)} vertices")
    return result


def face():
    a = np.float32(Image.open(data / "skin.png")) / 255
    h = np.load(data / "head_input.npz")
    p = h["p"][h["f"]] * 1000
    uv = np.round((h["uv"] * [1, -1] + [0, 1]) * 768 - 0.5).astype("i")
    xyz = np.zeros((768, 768, 3), np.float32)
    for f, v in zip(uv, p):
        cv.fillConvexPoly(xyz, f, tuple(v.mean(0)))
    mask = np.any(xyz != 0, axis=2).astype("f")
    # Extend the jaw colour past the UV border before filtering down to game resolution.
    for j in range(4):
        blur = cv.blur(xyz, (3, 3)) / np.maximum(1e-6, cv.blur(mask, (3, 3)))[:, :, None]
        xyz[mask == 0] = blur[mask == 0]
        mask = cv.dilate(mask, np.ones((3, 3), "uint8"))
    x, y, z = cv.GaussianBlur(xyz, (5, 5), 0.9).transpose(2, 0, 1)
    x = abs(x)

    def spot(x0, y0, w, h):
        return np.exp(-(((x - x0) / w) ** 2) - ((y - y0) / h) ** 2) * ease((z - 30) / 30)

    t = noise(768, 290)
    s = noise(768, 768)
    a = (a - [0.81, 0.62, 0.53]) * 1.22 + [0.815, 0.565, 0.405]
    a *= 1 + (0.045 * t + 0.025 * s + 0.05 * noise(768, 95))[:, :, None]
    a *= 1 - 0.24 * spot(32, 1, 24, 12)[:, :, None] - 0.13 * spot(32, 9, 21, 5)[:, :, None]
    a *= 1 - 0.31 * spot(10, -49, 7, 3)[:, :, None] - 0.38 * spot(14, -71, 19, 2.5)[:, :, None]
    a *= 1 - 0.17 * spot(0, -82, 16, 5)[:, :, None]
    a *= 1 - (spot(42, -21, 24, 17) + spot(2, -39, 16, 12))[:, :, None] * [0, 0.14, 0.17]
    brow = (
        ease(
            (
                4.8
                + (x < 31) * 0.55
                - abs(y - 13 - 3.4 * np.sin((x - 15) * 0.081))
                - 0.0045 * (x - 26) ** 2
                + t * 0.43
            )
            / 2
        )
        * ease((x - 9) / 4)
        * ease((56 - x) / 7)
        * ease((z - 45) / 15)
    )
    side = ease((x - 55) / 9) * ease((z - 9) / 6) * ease((y + 62) / 14) * ease((38 - z + y * 0.45) / 6)
    jaw = (
        ease((-76 + np.clip((x - 23) * 0.92, 0, 37) - y + t * 3) / 12)
        * ease((z + 25) / 30)
        * ease((y + 144) / 22)
    )
    moust = (
        ease((8 - abs(y + 60 + np.maximum(0, x - 11) * 0.44) + s * 2) / 4)
        * ease((32 - x) / 6)
        * ease((z - 70) / 12)
    )
    beard = np.maximum.reduce([side, jaw, moust, spot(24, -76, 6, 12), spot(0, -83, 12, 10)])
    beard = np.maximum(beard, ease((y + 25) / 17) * ease((4 - z) / 12))
    dark = np.clip(0.74 + t * 0.13 + s * 0.11, 0.4, 1.1)[:, :, None] * [0.255, 0.176, 0.13]
    a = mix(a, dark, sat(np.maximum(brow, beard))[:, :, None])
    return resize(a, 424, inter=cv.INTER_AREA)


if __name__ == "__main__":
    h = dict(np.load(data / "head_input.npz"))
    small = reduce(h, 3468)
    np.savez_compressed(data / "head.npz", **small)
    aged(64)
    Image.fromarray(np.uint8(sat(face() * 0.5) * 255 + 0.5)).save(data / "face.png")
    (data / "paint_state.json").write_text(json.dumps(rng.bit_generator.state))
