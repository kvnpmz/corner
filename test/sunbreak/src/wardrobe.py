"""How each region of the base mesh is dressed.

Labels come from the rest pose (Afterrain head space, unscaled metres):
  0 hidden (legs, under the deck), 1 head skin, 2 under the turtleneck,
  3 jacket body, 4 sleeve, 5 hand.
The jacket is the body surface pushed out and shrink-wrapped in the rest pose,
so it inherits the anatomical shoulder slope and moves with the skinning. Its
front carries Afterrain's painted panel, projected straight on as Afterrain
did. The turtleneck is a low-poly ribbed tube skinned to the nearest body
vertices; the collar's stand rides that tube and its leaf rides the posed
jacket surface. The face shader gets a signed distance from the jawline so
the head can continue into a real neck.
"""

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra

from body import SCALE, normals
from model import ease

HIDDEN, HEAD, NECK, JACKET, SLEEVE, HAND = range(6)
# Front art placement (rest pose, unscaled metres): the panel's top row and
# its height. The V's bottom and the badge sit about 5 cm under the knit.
ART_TOP = -0.172
ART_H = 0.24


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip((p - a) @ ab / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


def neck_top(z):
    """Upper edge of the turtleneck: under the chin in front, higher at the nape."""
    return -0.144 - 0.40 * (z - 0.03)


def neckline(z):
    """Where the turtleneck enters the jacket; the jacket front rides up
    over the notch of the collarbones."""
    return -0.226 - 0.40 * (z - 0.03) + 0.018 * np.clip(z / 0.06, 0, 1)


def neck_axis(y):
    """Centre of the neck in the rest pose (x = 0)."""
    return -0.046 + 0.45 * np.clip(y + 0.18, 0, 0.06)


def edges(F, n, pos):
    i = np.concatenate([F[:, k] for k in range(4)])
    j = np.concatenate([F[:, (k + 1) % 4] for k in range(4)])
    w = np.linalg.norm(pos[i] - pos[j], axis=1) + 1e-9
    G = sparse.coo_matrix((w, (i, j)), shape=(n, n)).tocsr()
    return G.maximum(G.T)


class Wardrobe:
    def __init__(self, B):
        self.B = B
        U = B.unscaled
        x, y, z = U.T
        W = B.W

        def weight(*prefix):
            cols = [i for b, i in B.index.items() if b.startswith(prefix)]
            return W[:, cols].sum(1)

        legs = weight("upperleg", "lowerleg", "foot", "toe")
        hand = weight("wrist", "finger", "metacarpal")
        h = B.head
        self.axes = {}
        label = np.full(len(U), JACKET)
        for s, side in [(1, "L"), (-1, "R")]:
            sh = h[f"upperarm01.{side}"] / SCALE
            el = h[f"lowerarm01.{side}"] / SCALE
            wr = h[f"wrist.{side}"] / SCALE
            n = np.array([0.94 * s, -0.34, 0.0])
            dist = np.minimum(seg_dist(U, sh, el), seg_dist(U, el, wr))
            out = ((U - (sh + [-0.012 * s, 0, 0])) @ n > 0) & (x * s > 0.06) & (dist < 0.085)
            label[out] = SLEEVE
            f = (wr - el) / np.linalg.norm(wr - el)
            along = (U - el) @ f / np.linalg.norm(wr - el)
            label[(along > 0.93) & (x * s > 0.1)] = HAND
            self.axes[side] = (sh, el, wr, along)
        label[(hand > 0.5)] = HAND
        r = np.hypot(x, (z - neck_axis(y)) * 1.08)
        self.neck_r = r
        label[(r < 0.125) & (y > neckline(z)) & (y < -0.06)] = NECK
        # Skin continues a little under the turtleneck's lip so no gap shows.
        label[(y > neck_top(z) - 0.022) & (r < 0.2)] = HEAD
        label[y > -0.06] = HEAD
        label[legs > 0.5] = HIDDEN
        label[y < -1.05] = HIDDEN
        body = np.zeros(len(U), bool)
        body[B.used] = True
        label[~body] = HIDDEN
        self.vlabel = label
        F = B.faces
        fl = label[F]
        counts = np.stack([(fl == k).sum(1) for k in range(6)], 1)
        prio = np.array([0, 1, 2, 4, 3, 1.5])
        self.flabel = np.argmax(counts * 10 + prio, 1)
        self.parts = {k: F[self.flabel == k] for k in range(6)}
        self.sleeve_mask = np.zeros(len(U), bool)
        self.sleeve_mask[np.unique(self.parts[SLEEVE])] = True
        # The cuff stays with the forearm: hand weights on sleeve vertices
        # move to the forearm's twist bone so the wrist bend cannot pull
        # spikes out of the sleeve edge.
        self.sleeve_idx = np.flatnonzero(self.sleeve_mask)
        Wc = B.W[self.sleeve_idx].copy()
        for side in "LR":
            cols = [i for b, i in B.index.items() if b.endswith("." + side) and b.startswith(("wrist", "finger", "metacarpal"))]
            moved = Wc[:, cols].sum(1)
            Wc[:, cols] = 0
            Wc[:, B.index["lowerarm02." + side]] += moved
        self.sleeve_W = Wc
        self._throat(U)
        self._hand(U)
        self._jacket(U)
        self._uv(U)
        self._turtleneck(U)
        self._collar(U)

    def _throat(self, U):
        """Signed surface distance (mm) from the jawline: negative on the face,
        positive down the neck. The face shader keeps its jaw and beard
        shading above zero and paints a cast shadow just below it."""
        B = self.B
        x, y, z = U.T
        head = np.flatnonzero(self.vlabel == HEAD)
        cols = [B.index[b] for b in ("neck01", "neck02", "neck03")]
        nw = B.W[:, cols].sum(1)
        neck = (self.neck_r < 0.074) & (y < -0.095) & (nw > 0.15)
        sub = np.zeros(len(U), bool)
        sub[head] = True
        F = B.faces[np.all(sub[B.faces], 1)]
        G = edges(F, len(U), U)
        inside = head[neck[head]]
        outside = head[~neck[head]]
        d_in = dijkstra(G, indices=outside, min_only=True)
        d_out = dijkstra(G, indices=inside, min_only=True)
        s = np.where(neck, d_in, -d_out)
        s[~np.isfinite(s)] = -0.05
        self.jaw_s = np.clip(s * 1000, -50, 80)

    def _hand(self, U):
        """Painted tones for the hands (Afterrain shaded its fingers by hand:
        darker toward the tips and on the palm side) and a gold band fitted
        to the left ring finger."""
        B = self.B
        n = normals(B.rest, B.faces)
        tone = np.ones(len(U))
        for s, side in [(1, "L"), (-1, "R")]:
            wr = B.head[f"wrist.{side}"]
            mid = B.head[f"finger3-1.{side}"]
            fwd = (mid - wr) / np.linalg.norm(mid - wr)
            across = B.head[f"finger5-1.{side}"] - B.head[f"finger2-1.{side}"]
            palm = -s * np.cross(across, fwd)
            palm -= (palm @ fwd) * fwd
            palm /= np.linalg.norm(palm)
            seg = np.zeros(len(U))
            for j, val in [(1, 0.97), (2, 0.90), (3, 0.80)]:
                cols = [B.index[f"finger{k}-{j}.{side}"] for k in range(1, 6)]
                seg += B.W[:, cols].sum(1) * val
            meta = 1 - sum(B.W[:, [B.index[f"finger{k}-{j}.{side}"] for k in range(1, 6)]].sum(1) for j in (1, 2, 3))
            seg += np.clip(meta, 0, 1) * 1.0
            under = np.clip(n @ palm, 0, 1)
            t = seg * (0.80 + 0.20 * (1 - under)) * 0.93
            # The right hand is tucked under the left forearm, in its shadow.
            if side == "R":
                t = t * 0.62
            sel = (U[:, 0] * s) > 0.3
            tone[sel] = t[sel]
        self.hand_tone = tone
        b = "finger4-1.L"
        h, t = B.head[b], B.tail[b]
        ax = (t - h) / np.linalg.norm(t - h)
        c = h + 0.5 * (t - h)
        rel = B.rest - c
        along = rel @ ax
        sel = (np.abs(along) < 0.0035) & (B.W[:, B.index[b]] > 0.6) & (np.linalg.norm(rel, axis=1) < 0.025)
        q = B.rest[sel]
        cen = q.mean(0)
        cen -= ((cen - c) @ ax) * ax
        r = np.linalg.norm((q - cen) - np.outer((q - cen) @ ax, ax), axis=1)
        self.ring = dict(bone=b, centre=cen, axis=ax, r=float(r.mean() + 0.0014))

    def _jacket(self, U):
        """Offsets in the rest pose: fabric thickness then a shrink-wrap."""
        B = self.B
        rest = B.rest
        n = normals(rest, B.faces)
        lab = self.vlabel
        x, y, z = U.T
        d = np.zeros(len(U))
        coat = (lab == JACKET) | (lab == SLEEVE)
        near = ease((neckline(z) - y + 0.004) / 0.03)
        d[lab == JACKET] = (0.010 + 0.006 * near)[lab == JACKET]
        d[lab == SLEEVE] = 0.021
        for side in "LR":
            along = self.axes[side][3]
            cuff = ease((0.95 - along) / 0.12)
            sel = (lab == SLEEVE) & (along > 0.5)
            d[sel] = 0.005 + 0.016 * cuff[sel]
        target = rest + n * d[:, None]
        # Relaxing toward the neighbours fills hollows (sternum, spine, under
        # the pecs); the thickness floor keeps the fabric off the skin.
        F = B.faces
        A = edges(F, len(U), U)
        A.data[:] = 1
        deg = np.asarray(A.sum(1)).ravel()
        deg[deg == 0] = 1
        L = sparse.diags(1 / deg) @ A
        m = coat.astype(float)[:, None]
        p = target.copy()
        for _ in range(60):
            p = p + 0.5 * m * (L @ p - p)
            depth = ((p - rest) * n).sum(1)
            low = coat & (depth < d)
            p[low] += n[low] * (d[low] - depth[low])[:, None]
        self.offset = (p - rest) * coat[:, None]
        # Hand vertices on the cuff's last ring share the cuff thickness so
        # the sleeve ends in a clean edge instead of folding onto the skin.
        cuff = np.unique(F[self.flabel == SLEEVE])
        cuff = cuff[lab[cuff] == HAND]
        self.offset[cuff] = n[cuff] * 0.005

    def _uv(self, U):
        """Painted layouts: jacket front art, sleeve fabric, knit and skin."""
        B = self.B
        x, y, z = U.T
        lab = self.vlabel
        coat = np.flatnonzero((lab == JACKET) | (lab == SLEEVE))
        sub = np.zeros(len(U), bool)
        sub[coat] = True
        F = B.faces[np.all(sub[B.faces], 1)]
        G = edges(F, len(U), U)
        # Surface distance down from the neckline: the collar lays its leaf
        # by it.
        top = coat[(np.abs(y[coat] - neckline(z[coat])) < 0.010) & (self.neck_r[coat] < 0.135)]
        dn = dijkstra(G, indices=top, min_only=True)
        dn[~np.isfinite(dn)] = 1
        self.dn = dn
        # Afterrain's layout: the painted front panel is projected straight
        # on (u from the angle round the trunk, v from height), so pockets,
        # badge and placket read undistorted from the cameras. Faces beyond
        # the panel (shoulder tops, sides, back) take plain corduroy with a
        # seam, as a real yoke and side seams would.
        a = np.arctan2(x / 0.17, (z + 0.032) / 0.11)
        self.jacket_a = a
        self.jacket_u = 0.5 + 0.493 * np.sin(np.clip(1.27 * a, -np.pi / 2, np.pi / 2))
        self.jacket_v = 1.0 - (ART_TOP - y) / ART_H
        F = B.faces
        fj = self.flabel == JACKET
        ca = np.abs(np.angle(np.exp(1j * a[F]).mean(1)))
        cv_ = self.jacket_v[F].mean(1)
        self.front_face = fj & (ca < np.radians(71)) & (cv_ < 0.985)
        # Painted form, after Afterrain's shell tones: bright over the upper
        # chest, falling away down the body and round the sides, with a soft
        # shadow under the knit.
        d = np.clip(-0.205 - y, 0, None)
        g = np.interp(d, [0, 0.05, 0.12, 0.17, 0.24, 0.27, 0.37, 0.63], [1.03, 1.08, 1.0, 0.94, 0.72, 0.60, 0.46, 0.36])
        side = np.sin(np.clip(a, -np.pi / 2, np.pi / 2)) ** 2 + (np.abs(a) > np.pi / 2) * (1 - np.sin(a) ** 2)
        knit = np.exp(-((d - 0.03) / 0.04) ** 2) * np.exp(-((a / 0.55) ** 2))
        self.jacket_tone = g * (1 - 0.20 * side) * (1 - 0.12 * knit)
        nr = normals(B.rest + self.offset, B.faces)
        self.sleeve_tone = np.ones(len(U))
        for s_ in (1, -1):
            inner = np.clip(nr @ np.array([-s_, 0.0, 0.0]), -1, 1)
            t = 1 - 0.098 * (1 + inner)
            sel = x * s_ > 0
            self.sleeve_tone[sel] = t[sel]
        self.yoke_uv = np.stack([a * 0.15 / 0.26, y / 0.26], 1)
        self.yoke_wrap = 2 * np.pi * 0.15 / 0.26
        self.sleeve_uv = np.zeros((len(U), 2))
        for s, side in [(1, "L"), (-1, "R")]:
            sh, el, wr, along = self.axes[side]
            up = (el - sh) / np.linalg.norm(el - sh)
            lo = (wr - el) / np.linalg.norm(wr - el)
            L1 = np.linalg.norm(el - sh)
            L2 = np.linalg.norm(wr - el)
            t1 = (U - sh) @ up / L1
            t2 = (U - el) @ lo / L2
            on_upper = t2 < 0
            ax = np.where(on_upper[:, None], up, lo)
            org = np.where(on_upper[:, None], sh, el)
            q = U - org
            q = q - (q * ax).sum(1, keepdims=True) * ax
            ref = np.cross(up, lo)
            ref /= np.linalg.norm(ref)
            fwd = np.cross(ax, ref)
            ang = np.arctan2(q @ ref * s, (q * fwd).sum(1))
            sel = x * s > 0
            v = np.where(on_upper, 0.907 - 0.44 * np.clip(t1, 0, 1), 0.467 - 0.459 * np.clip(t2, 0, 1))
            self.sleeve_uv[sel, 0] = (ang[sel] / (2 * np.pi)) % 1.0
            self.sleeve_uv[sel, 1] = v[sel]
        self.skin_uv = np.stack([x * 7 + z * 5, y * 7], 1)

    def _turtleneck(self, U):
        """A low-poly knit tube fitted around the neck skin, folded at the top."""
        B = self.B
        x, y, z = U.T
        lab = self.vlabel
        skin = np.flatnonzero(((lab == NECK) | (lab == HEAD)) & (self.neck_r < 0.085) & (y < -0.06))
        q = U[skin]
        qa = np.arctan2(q[:, 0], q[:, 2] - neck_axis(q[:, 1]))
        qr = np.hypot(q[:, 0], q[:, 2] - neck_axis(q[:, 1]))
        N, K = 16, 7
        th = np.arange(N) * 2 * np.pi / N
        s = np.array([0.0, 0.16, 0.38, 0.6, 0.8, 0.93, 1.0])
        grow = np.array([0.004, 0.006, 0.008, 0.009, 0.012, 0.010, 0.002])
        lift = np.array([0, 0, 0, 0, 0, 0.002, -0.005])
        pts = np.zeros((K, N, 3))
        self.tn_r = np.zeros((K, N))
        self.tn_y = np.zeros((K, N))
        self.tn_th = th
        for j, a in enumerate(th):
            zz = neck_axis(-0.19) + 0.06 * np.cos(a)
            lo, hi = neckline(zz) - 0.014, neck_top(zz)
            for k in range(K):
                yy = lo + (hi - lo) * s[k] + lift[k]
                da = np.abs(np.angle(np.exp(1j * (qa - a))))
                win = (np.abs(q[:, 1] - max(yy, neckline(zz) + 0.004)) < 0.012) & (da < 0.4)
                r = np.percentile(qr[win], 72) if win.sum() > 2 else 0.06
                c = neck_axis(yy)
                pts[k, j] = [np.sin(a) * (r + grow[k]), yy, c + np.cos(a) * (r + grow[k])]
                self.tn_r[k, j] = r + grow[k]
                self.tn_y[k, j] = yy
        self.tn_rest_unscaled = pts.reshape(-1, 3)
        rest = self.tn_rest_unscaled * SCALE
        idx = np.arange(K * N).reshape(K, N)
        a0 = idx[:-1]
        a1 = np.roll(idx[:-1], -1, 1)
        self.tn_faces = np.stack([a0, a1, a1 + N, a0 + N], -1).reshape(-1, 4)
        u = np.tile(th / (2 * np.pi), K)
        v = np.repeat(s, N)
        self.tn_uv = np.stack([u * 3.0, v * 0.9], 1)
        self.tn_shade = np.repeat([0.74, 0.84, 0.93, 1.0, 1.06, 0.98, 0.6], N)
        pool = np.flatnonzero((self.neck_r < 0.12) & (y > -0.32) & (y < -0.05))
        self.tn_rest = rest
        self.tn_W = B.attach(rest, pool, k=6)

    def _collar(self, U):
        """Corduroy collar. A stand rises round the knit at the back and the
        leaf folds over it onto the jacket, open at the front where the
        points frame the V. Stand rows ride the turtleneck; leaf rows are
        stored as weights over jacket vertices so they follow the posed
        jacket surface exactly and never sink into it."""
        B = self.B
        x, y, z = U.T
        jacket = np.flatnonzero(self.vlabel == JACKET)
        surf = (B.rest + self.offset)[jacket] / SCALE
        phi = np.arctan2(x[jacket], z[jacket] - neck_axis(y[jacket]))
        dn = self.dn[jacket]
        gap = 0.40
        n_a = 45
        th = np.linspace(gap, 2 * np.pi - gap, n_a)

        def tube(a, k):
            rr = np.interp(a, np.r_[self.tn_th, 2 * np.pi], np.r_[self.tn_r[k], self.tn_r[k, 0]])
            yy = np.interp(a, np.r_[self.tn_th, 2 * np.pi], np.r_[self.tn_y[k], self.tn_y[k, 0]])
            return rr, yy

        def jacket_weights(a, dist):
            da = np.abs(np.angle(np.exp(1j * (phi - a))))
            w = np.exp(-((da / 0.07) ** 2) - ((dn - dist) / 0.006) ** 2)
            return w / w.sum()

        stand_rows = []
        leaf_w = []
        leaf_lift = []
        fr = np.array([0.0, 0.30, 0.62, 0.88, 1.0])
        lifts = np.array([0.011, 0.009, 0.0075, 0.0065, 0.006])
        for a in th:
            front = np.cos(a)
            side = abs(np.sin(a))
            r0, y0 = tube(a, 1)
            r1, y1 = tube(a, 3)
            base = np.array([np.sin(a) * (r0 + 0.002), y0, neck_axis(y0) + front * (r0 + 0.002)])
            stand = 0.009 + 0.013 * (1 - front) / 2
            yf = y0 + stand
            rf = r1 + 0.008
            fold = np.array([np.sin(a) * rf, yf, neck_axis(yf) + front * rf])
            stand_rows.append([base, fold])
            # Leaf width: narrow at the back, wider over the shoulders and
            # long points down the chest beside the V.
            tip = np.exp(-((np.angle(np.exp(1j * a)) / 0.62) ** 2))
            fall = 0.027 + 0.007 * side + 0.013 * tip
            aim = a - np.sign(np.sin(a)) * 0.30 * tip
            for f, lift in zip(fr, lifts):
                aa = a + (aim - a) * f
                leaf_w.append(jacket_weights(aa, 0.005 + (fall - 0.005) * f))
                leaf_lift.append(lift)
        stand = np.array(stand_rows).transpose(1, 0, 2)
        n_s = stand.shape[0]
        n_l = len(fr)
        self.col_stand_rest = stand.reshape(-1, 3) * SCALE
        pool = np.flatnonzero((self.neck_r < 0.16) & (y > -0.36) & (y < -0.1))
        self.col_stand_W = B.attach(self.col_stand_rest, pool, k=6)
        lw = np.array(leaf_w).reshape(n_a, n_l, -1).transpose(1, 0, 2).reshape(n_a * n_l, -1)
        self.col_leaf_idx = jacket
        self.col_leaf_W = lw
        self.col_leaf_lift = np.array(leaf_lift).reshape(n_a, n_l).T.reshape(-1)
        n_r = n_s + n_l
        idx = np.arange(n_r * n_a).reshape(n_r, n_a)
        a0 = idx[:-1, :-1]
        self.col_faces = np.stack([a0, a0 + 1, a0 + 1 + n_a, a0 + n_a], -1).reshape(-1, 4)
        u = np.tile(np.linspace(0, 1, n_a) * 7.0, n_r)
        v = np.repeat(np.r_[0.0, 0.22, 0.34 + 0.66 * fr], n_a)
        self.col_uv = np.stack([u, v], 1)
        self.col_shade = np.repeat([0.50, 1.02, 1.14, 1.06, 1.0, 0.96, 0.94], n_a)
        self.col_n = (n_s, n_l, n_a)


def corner_uv(per_vertex, faces, wrap=None):
    """Per-corner UVs, unwrapping a periodic u so faces never span the seam."""
    uv = per_vertex[faces].copy()
    if wrap:
        u = uv[:, :, 0]
        u0 = u[:, :1]
        u[:] = u0 + ((u - u0 + wrap / 2) % wrap) - wrap / 2
    return uv
