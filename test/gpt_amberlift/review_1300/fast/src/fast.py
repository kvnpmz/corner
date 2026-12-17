"""Cached templates and vectorized emit helpers for the optimized renderer."""

import numpy as np

from model import A, Mesh, O, X, Y, Z, col, lit, norm, np, pi, tri, uvquad


def cross_fast(a, b):
    """Explicit planar cross product; matches np.cross bit for bit."""
    out = np.empty(np.broadcast_shapes(a.shape, b.shape), np.float64)
    out[..., 0] = a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1]
    out[..., 1] = a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2]
    out[..., 2] = a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
    return out


def norm_fast(v):
    """Matches model.norm bit for bit without np.linalg.norm dispatch overhead."""
    return v / (np.sqrt(np.sum(v * v, axis=-1, keepdims=True)) + 1.0e-12)


def scatter_plan(f, nvert):
    """Precompute indices for accumulating per-face values onto vertices.

    Replicates the corner-major accumulation order of three np.add.at calls;
    the result differs only by ~1e-15 in float64 and matches bit for bit once
    stored as float32 vertices.
    """
    key = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    order = np.argsort(key, kind="stable")
    ks = key[order]
    starts = np.r_[0, np.nonzero(ks[1:] != ks[:-1])[0] + 1]
    uniq = ks[starts]
    src = order % len(f)
    full = len(uniq) == nvert and np.array_equal(uniq, np.arange(nvert))
    return src, starts, uniq, full


def scatter_plan_arrays(f, nvert):
    """Graph-fixed scatter plan for Mesh.mesh with fixed topology."""
    src, starts, uniq, full = scatter_plan(f, nvert)
    if full:
        return src, starts, uniq, None
    # Vertices with no faces must be zeroed; only the uncovered ones need filling.
    missing = np.setdiff1d(np.arange(nvert), uniq, assume_unique=True)
    return src, starts, uniq, missing


def apply_scatter(values, src, starts, uniq, nvert, missing=None):
    sums = np.add.reduceat(np.take(values, src, axis=0), starts, axis=0)
    if missing is None:
        return sums
    out = np.zeros((nvert, 3), np.float64)
    out[uniq] = sums
    return out


def align_fast(y, ref=Z):
    y = norm_fast(y)
    if abs(y @ ref) > 0.99:
        ref = X
    x = norm_fast(cross_fast(y, ref))
    return np.stack([x, y, cross_fast(x, y)], 1)


def split_template(v):
    """Split an (N, 12) float64 template into contiguous position, normal and rest arrays."""
    return (v[:, :3].copy(), v[:, 3:6].copy(), v[:, 6:].copy())


def capture(builder, compact=True):
    """Run a mesh builder once with float64 capture and return per-texture templates."""
    m = Mesh(compact=compact, capture=True)
    builder(m)
    packed = m.pack()
    return {k: split_template(v) for k, v in packed.items()}


def emit(m, tpl, R, t):
    """Append a rigidly transformed cached template to m's batches (float64 -> float32)."""
    RT = R.T
    for tex, (pos, nrm, rest) in tpl.items():
        out = np.empty((len(pos), 12), np.float32)
        out[:, :3] = pos @ RT + t
        out[:, 3:6] = nrm @ RT
        out[:, 6:] = rest
        m.batches[tex].append(out)


def emit_arrays(batches, tpl, R, t):
    RT = R.T
    for tex, (pos, nrm, rest) in tpl.items():
        out = np.empty((len(pos), 12), np.float32)
        out[:, :3] = pos @ RT + t
        out[:, 3:6] = nrm @ RT
        out[:, 6:] = rest
        batches[tex].append(out)


def combine(m, pos=O, rot=np.eye(3)):
    """Combined transform matching Mesh.at: local point p -> m.rot @ (rot @ p + pos) + m.pos."""
    return m.rot @ rot, m.pos + m.rot @ pos


class RingStatic:
    __slots__ = ("f", "uv", "rgb", "spec", "plan")

    def __init__(self, f, uv, rgb, spec, plan=None):
        self.f = f
        self.uv = uv
        self.rgb = rgb
        self.spec = spec
        self.plan = plan


def rings_static(b, n, c, tile=(1, 1), ofs=(0, 0), v=None, spec=0.0):
    """Precompute topology, uv, colour and scatter arrays for model.Mesh.rings."""
    idx = np.arange(b * n).reshape(b, n)
    i = idx[:-1].ravel()
    k = np.roll(idx[:-1], -1, axis=1).ravel()
    f4 = np.stack([i, k, k + n, i + n], 1)
    f = tri(f4)
    if v is None:
        v = np.linspace(0, 1, b)
    u = np.arange(n) / n
    a = np.stack(np.meshgrid(u, v), axis=2)
    uv = a[:-1].reshape(-1, 2)[:, None, :] + uvquad(1 / n, 1)[None, :, :] * np.stack(
        [np.ones(len(i)), np.repeat(np.diff(v), n)], axis=1
    )[:, None, :]
    uvt = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
    uvt = uvt * tile + ofs
    cc = col(c)
    if cc.ndim == 2 and len(cc) == b:
        cc = cc.repeat(n, axis=0)
    rgb = col(cc)
    if rgb.ndim == 2:
        rgb = rgb[f]
    plan = scatter_plan_arrays(f, b * n)
    return RingStatic(f, uvt, rgb, float(spec), plan)


def emit_rings_dynamic(m, p, st, soft, tex, compact=True):
    """Like Mesh.rings + Mesh.mesh for a dynamic ring grid, with precomputed topology/uv/rgb."""
    p8 = p.reshape(-1, 3)
    tri_pos = np.take(p8, st.f, axis=0)
    aa, bb, dd = tri_pos.transpose(1, 0, 2)
    cr = cross_fast(bb - aa, dd - aa)
    raw = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
    face = cr / (raw + 1.0e-12)
    src, starts, uniq, missing = st.plan
    nv = apply_scatter(face, src, starts, uniq, len(p8), missing)
    nv /= np.sqrt(np.sum(nv * nv, axis=1, keepdims=True)) + 1.0e-12
    fv = np.take(nv, st.f, axis=0)
    fv *= soft
    face *= 1.0 - soft
    n = fv
    n += face[:, None, :]
    RT = m.rot.T
    pos = np.take(p8 @ RT + m.pos, st.f, axis=0)
    nrm = (n.reshape(-1, 3) @ RT).reshape(n.shape)
    out = np.empty((len(st.f), 3, 12), np.float32)
    out[:, :, :3] = pos
    out[:, :, 3:6] = nrm
    out[:, :, 6:8] = st.uv
    out[:, :, 8:11] = st.rgb
    out[:, :, 11] = st.spec
    if compact:
        mask = raw[:, 0] > 1.0e-12
        if not mask.all():
            out = out[mask]
    m.batches[tex].append(out.reshape(-1, 12))
