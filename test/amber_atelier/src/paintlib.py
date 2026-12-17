"""Gouache-on-low-poly texture helpers: value noise, brush dabs, chunky texels, painted outlines."""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter

def R(seed=0):
    return np.random.default_rng(seed)

def vnoise(h, w, cell, seed=0):
    cell = max(1.0, float(cell))
    gh, gw = int(np.ceil(h / cell)) + 2, int(np.ceil(w / cell)) + 2
    g = R(seed).normal(0, 1, (gh, gw)).astype(np.float32)
    big = cv2.resize(g, (int(gw * cell), int(gh * cell)), interpolation=cv2.INTER_CUBIC)
    oy = int(cell); ox = int(cell)
    return big[oy:oy + h, ox:ox + w]

def fbm(h, w, cell, seed=0, octaves=4, gain=0.5):
    a = np.zeros((h, w), np.float32)
    amp = 1.0; norm = 0.0
    for i in range(octaves):
        a += amp * vnoise(h, w, max(1.0, cell / (2 ** i)), seed + i * 17)
        norm += amp; amp *= gain
    return a / norm

def norm01(a, lo=2, hi=98):
    p0, p1 = np.percentile(a, [lo, hi])
    return np.clip((a - p0) / max(1e-6, p1 - p0), 0, 1)

def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def mix(a, b, t):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    t = np.asarray(t, np.float32)
    if t.ndim == 2 and (a.ndim == 3 or b.ndim == 3 or a.size == 3 or b.size == 3):
        t = t[..., None]
    return a * (1 - t) + b * t

def rgb(hexstr):
    hexstr = hexstr.lstrip('#')
    return np.array([int(hexstr[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

def chunks(a, block):
    """Downsample with area averaging and upsample nearest: visible painted texel blocks."""
    h, w = a.shape[:2]
    small = cv2.resize(a, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

def soften(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)

def dabs(img, n, seed, colors, box=None, radius=(4, 18), elong=(1.0, 2.6), alpha=(0.15, 0.5), angle=(0, 180),
         jitter=0.08, soft=False):
    """Scatter brush strokes (rotated ellipses) on a float RGB image in place."""
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box or (0, 0, w, h)
    r = R(seed)
    ov = img.copy() if soft else None
    for i in range(n):
        cx = r.uniform(x0, x1); cy = r.uniform(y0, y1)
        rad = r.uniform(*radius)
        ang = r.uniform(*angle)
        e = r.uniform(*elong)
        c = np.array(colors[r.integers(len(colors))], np.float32) + r.normal(0, jitter, 3)
        c = np.clip(c, 0, 1 + jitter)
        a = r.uniform(*alpha)
        axes = (int(max(1, rad * e)), int(max(1, rad)))
        mw, mh = axes[0] + 2, axes[1] + 2
        x0b, x1b = max(0, int(cx - mw)), min(w, int(cx + mw) + 1)
        y0b, y1b = max(0, int(cy - mh)), min(h, int(cy + mh) + 1)
        if x1b <= x0b or y1b <= y0b:
            continue
        mask = np.zeros((y1b - y0b, x1b - x0b), np.float32)
        cv2.ellipse(mask, (int(cx - x0b), int(cy - y0b)), axes, ang, 0, 360, float(a), -1, cv2.LINE_AA)
        if soft:
            mask = cv2.GaussianBlur(mask, (0, 0), max(0.8, rad * 0.35))
        sub = img[y0b:y1b, x0b:x1b]
        sub[:] = sub * (1 - mask[..., None]) + c * mask[..., None]
    return img

def strokes(img, pts_list, colors, width=3, alpha=0.8, closed=False):
    """Painted polyline strokes (outlines / cracks / grain)."""
    h, w = img.shape[:2]
    for i, pts in enumerate(pts_list):
        c = np.array(colors[i % len(colors)], np.float32)
        a = alpha[i % len(alpha)] if isinstance(alpha, (list, tuple, np.ndarray)) else alpha
        wi = width[i % len(width)] if isinstance(width, (list, tuple, np.ndarray)) else width
        m = np.zeros((h, w), np.float32)
        cv2.polylines(m, [np.int32(np.round(pts))], closed, float(a), int(max(1, wi)), cv2.LINE_AA)
        img[:] = img * (1 - m[..., None]) + c * m[..., None]
    return img

def to_img(a):
    return np.uint8(np.clip(a, 0, 1) * 255 + 0.5)

def grid(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return y, x

def radial(h, w, cx, cy, rx, ry=None, p=2.0):
    y, x = grid(h, w)
    ry = ry or rx
    return ((np.abs(x - cx) / rx) ** p + (np.abs(y - cy) / ry) ** p)

def gauss2(h, w, cx, cy, sx, sy=None, rot=0.0):
    y, x = grid(h, w)
    sy = sy or sx
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    dx = (x - cx) * c + (y - cy) * s
    dy = -(x - cx) * s + (y - cy) * c
    return np.exp(-((dx / sx) ** 2 + (dy / sy) ** 2))

def voronoi_cells(h, w, n, seed=0, metric='euclid', wrap=False):
    """Return label map and per-pixel distance to nearest seed (cheap cells for cobbles / tiles)."""
    r = R(seed)
    pts = r.uniform(0, 1, (n, 2)) * [w, h]
    y, x = grid(h, w)
    d1 = np.full((h, w), 1e9, np.float32); d2 = np.full((h, w), 1e9, np.float32)
    lab = np.zeros((h, w), np.int32)
    for i, (px, py) in enumerate(pts):
        dx = x - px; dy = y - py
        if wrap:
            dx = (dx + w / 2) % w - w / 2
            dy = (dy + h / 2) % h - h / 2
        d = np.sqrt(dx * dx + dy * dy)
        m1 = d < d1
        d2 = np.where(m1, d1, np.minimum(d2, d))
        lab[m1] = i
        d1 = np.where(m1, d, d1)
    return lab, d1, d2
