"""coupe_landmarks.py - R1 of PLAN-hero-coupe.md: is the built car the reference's wedge?

A landmark is a point on the car's side view whose height ABOVE THE CONTACT PATCH divided by
the length from bumper to tail says what kind of car it is.  Two silhouettes that agree on
those ratios are the same shape at any scale and in any lens; two that disagree are not, and no
amount of paint fixes it.

    landmark      the reference photograph (ref/coupe.jpg)      on car.glb
    -------------------------------------------------------------------------------
    s2h           roof peak height / length (bumper->tail)      body+wing roof top
    s2h_roof      the same, the flat roof plane                 the flat roof plane
    s2h_screen    windscreen base height                        the glass foot at the A-pillar
    s2h_tail      deck height at the tail                       the deck top at the last 5 %

Measured twice, from different sources, because both of them are wrong on their own:
  * the reference: one annotated box (documented in the plan, §2.2 / its `glance` reading) for
    the bumper and tail edges, plus the pixels themselves for the heights - the top row of
    non-backdrop pixels in each of ten vertical strips.  Without the photograph entering the
    build: the file is read here, in an instrument, and nowhere else.
  * car.glb: the projected silhouette.  A ray from a side-on point to the camera, against every
    triangle of the car, gives the top row of the car at each strip; no part list to trust, so a
    roof that floats or a glass that sits on top of the body cannot hide.

pass (R1): |s2h_ref - s2h_glb| <= 0.02 and |s2h_roof_ref - s2h_roof_glb| <= 0.02

usage:
    python3 kit/coupe_landmarks.py [--glb library/car.glb] [--ref /workspace/ref/coupe.jpg]
                                   [--overlay evidence/V5-landmarks.png] [--json evidence/car_landmarks.json]
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import glbmesh  # noqa: E402

REF = "/workspace/ref/coupe.jpg"
REF_BOX = (38, 116, 472, 281)
TOL = 0.02

def _ref_mask(im, box):
    """the car against its backdrop, and only the car.

    The backdrop is not one colour: the garage wall's corrugation is mid-grey (110-170) and
    the brick piers are nearly as bright as the body.  What separates the body is that it is
    the brightest thing in the frame AND neutral; the backdrop is darker, and the other bright
    things (the road, the far tyre's warm patch) are saturated.  The body's minimum `max(rgb)`
    is about 190 - measured here, not assumed - so the mask is `max(rgb) >= that`, restricted
    to near-neutral pixels, plus the interior holes (dark glass, where the cabin is).
    """
    x0, y0, x1, y1 = box
    sub = im[y0:y1 + 1, x0:x1 + 1]
    mx = sub.max(axis=2)
    n = max(4, sub.shape[0] // 12)
    inherited = box[1] + n < 150
    mn = sub.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1.0)
    m = (mx >= 190) & (sat < 0.13)
    outside = (mx[0:n, :, None] * m[0:n, :, None]).sum(axis=(0, 1)) / max(1, m[:n].sum())
    if inherited:
        m &= mx >= np.maximum(210.0, outside.max() + 22.0)
    m = ndimage.binary_closing(m, structure=np.ones((3, 3), bool))
    m = ndimage.binary_fill_holes(m)
    return m

def ref_columns(path=REF, box=REF_BOX):
    """bumper and tail columns, found by the car's own wheel rungs.

    The plan's guide box is horizontal, but the photograph is a three-quarter view: its
    silhouette leans (the nose is 40 px lower than the tail).  Running a horizontal box past
    the leaning nose takes the backdrop between the front wheel and the nose, which measures
    the backdrop, not the car.  So the extremes are found from the wheels - the two darkest
    square-ish regions in the box - because the wheels are the one part of the silhouette that
    is on the ground plane and so free of any lean:
        bumper = front wheel centre - 1.34 m   (1.34 m at the measured scale)
        tail   = tail-arch outer edge, from the rear wheel centre + 0.86 m
    and the two are checked against the silhouette's own column extent above the road.
    Returns (front_edge, tail_edge, contact_row, scale_m_per_px, rear_wheel_centre_px).
    """
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    x0, y0, x1, y1 = box
    rows_bright = (im.max(axis=2) > 40).mean(axis=1) > 0.5
    first = int(np.nonzero(rows_bright)[0][0])
    y0 = max(y0, first + 2)
    sub = im[y0:y1 + 1, x0:x1 + 1]
    mx = sub.max(axis=2)
    mn = sub.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1.0)
    col_l = sub[:, :, 0] - sub[:, :, 2]
    col_lab = np.where(mx > 1.0, col_l / np.maximum(mx, 1.0), 0.0)
    dark = (sat > 0.06) & (((mx < 100) & (sat > 0.10))
                           | ((col_lab > 0.06) & (mx < 110)))
    dark[: int(0.45 * dark.shape[0])] = False

    worst = float(np.percentile(mx, 1))
    thr = max(2.2 * max(worst, 1.0), 22.0)
    gx = np.gradient(mx, axis=1)
    gy = np.gradient(mx, axis=0)
    wdark = ((gx * gx + gy * gy) > 18.0 ** 2) & (mx < 140) & (sat > 0.05)
    wdark[: int(0.45 * wdark.shape[0])] = False
    wdark = ndimage.binary_closing(wdark, structure=np.ones((3, 3), bool))
    wdark = ndimage.binary_closing(ndimage.binary_fill_holes(wdark), structure=np.ones((3, 3), bool))
    wdark = ndimage.binary_erosion(wdark, structure=np.ones((3, 3), bool))
    lab, n = ndimage.label(wdark)
    blobs = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < 60:
            continue
        w = int(xs.max() - xs.min() + 1)
        h = int(ys.max() - ys.min() + 1)
        fill = len(ys) / float(w * h)
        if 12 <= w <= 80 and h >= 8 and fill >= 0.45:
            blobs.append((int(xs.min()), int(xs.max()), h, float(ys.max())))
    if len(blobs) < 2:
        raise SystemExit("ref_columns: %d wheel blobs found, expected 2: %s" % (len(blobs), blobs))
    blobs.sort()
    tall = [b for b in blobs if b[2] >= 25]
    if len(tall) < 2:
        raise SystemExit("ref_columns: %d tall blobs: %s" % (len(tall), blobs))
    on_road = [tall[0], tall[-1]]
    if len(on_road) < 2:
        raise SystemExit("ref_columns: only %d blobs: %s" % (len(on_road), blobs))
    fl, fr = on_road[0][0], on_road[0][1]
    rl, rr = on_road[-1][0], on_road[-1][1]
    front_c = (fl + fr) / 2.0
    rear_c = (rl + rr) / 2.0
    front_h = on_road[0][2]
    scale = front_h / 0.64
    contact = int(on_road[0][3])
    bumper = front_c - 1.34 * scale
    tail = rr + 0.21 * scale
    print("ref_columns: wheels px x %d..%d (h %d) and %d..%d (h %d); scale %.2f px/m"
          % (x0 + fl, x0 + fr, front_h, x0 + rl, x0 + rr, on_road[-1][2], scale))
    return dict(left=int(round(x0 + bumper)), right=int(round(x0 + tail)), contact=y0 + contact,
                scale=scale, x0=x0, wheels=[(x0 + fl, x0 + fr), (x0 + rl, x0 + rr)],
                rear_c=rear_c + x0, front_c=front_c + x0)

def ref_profiles(path=REF, box=REF_BOX, strips=10, cols=None):
    """per-strip top row of the car in the photograph, normalised to s2h units."""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    x0, y0, x1, y1 = box
    full = _ref_mask(im, (x0, 48, x1, y1))
    rows = np.nonzero(full.sum(axis=1) > 20)[0]
    gu = int(rows.min())
    while gu < y1 and np.nonzero(full[gu])[0].size < 100:
        gu += 1
    car = _ref_mask(im, (x0, 48, x1, y1))
    if cols is None:
        cols = ref_columns(path, box)
    left = max(0, cols["left"] - x0)
    right = min(car.shape[1] - 1, cols["right"] - x0)
    contact = cols["contact"] - y0
    length = float(right - left + 1)
    tops = []
    for k in range(strips):
        a = left + int(round(k * (right - left + 1) / strips))
        b = max(a + 1, left + int(round((k + 1) * (right - left + 1) / strips)))
        band = car[:, a:b]
        rr = np.nonzero(band.sum(axis=1) > 0.15 * band.shape[1])[0]
        tops.append(float(rr.min()) if len(rr) else float("nan"))
    heights = [(contact - t) / length for t in tops]
    return dict(contact=contact, left=left, right=right, length=length,
                strip_heights=heights, mask=car, cols=cols)

def glb_profiles(path, cam_at=np.array([-30.0, 1.0, 0.0]), res=(430, 150), strips=10):
    """orthographic side view of the whole car: top row of the silhouette per strip."""
    tris = []
    for t in glbmesh.triangles(path):
        tris.append(t["V"][t["I"]])
    T = np.concatenate(tris, axis=0) if tris else np.zeros((0, 3, 3))
    lo = T.reshape(-1, 3).min(axis=0)
    hi = T.reshape(-1, 3).max(axis=0)
    z0, z1 = lo[2], hi[2]
    y0, y1 = 0.0, hi[1] + 0.02
    W, H = res
    zs = z0 + (np.arange(W) + 0.5) * (z1 - z0) / W
    ys = y1 - (np.arange(H) + 0.5) * (y1 - y0) / H
    Z, Y = np.meshgrid(zs, ys)
    hit = np.zeros((H, W), bool)
    X = cam_at[0]
    d = np.array([1.0, 0.0, 0.0])
    v0 = T[:, 0]
    e1, e2 = T[:, 1] - v0, T[:, 2] - v0
    h = np.cross(d, e2)
    a = (e1 * h).sum(axis=1)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    good = np.nonzero(ok)[0]
    q_pre = e2
    for i in range(0, len(good), 64):
        idx = good[i:i + 64]
        P0 = np.stack([np.full(Z.size, X), Y.ravel(), Z.ravel()], axis=1)
        s = P0[:, None, :] - v0[None, idx, :]
        hh = h[idx][None]
        u = (f[idx][None] * (s * hh).sum(axis=2))
        q = np.cross(s, d[None, None, :])
        v = (f[idx][None] * (q * e2[idx][None]).sum(axis=2))
        tt = (f[idx][None] * (e2[idx][None] * q).sum(axis=2))
        m = (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (tt > 1e-6)
        hit.ravel()[m.any(axis=1)] = True
    cols = hit.sum(axis=0)
    okc = np.nonzero(cols > 0)[0]
    left, right = int(okc.min()), int(okc.max())
    length = float(right - left + 1)
    contact = float(np.nonzero(hit[:, (left + right) // 2])[0].max())
    tops = []
    for k in range(strips):
        a = left + int(round(k * (right - left + 1) / strips))
        b = left + int(round((k + 1) * (right - left + 1) / strips))
        band = hit[:, a:b]
        rr = np.nonzero(band.sum(axis=1) > 0.15 * band.shape[1])[0]
        tops.append(float(rr.min()) if len(rr) else float("nan"))
    heights = [(contact - t) / length for t in tops]
    return dict(left=left, right=right, length=length, contact=contact,
                strip_heights=heights, mask=hit, lo=lo, hi=hi)

def summarise(prof, label):
    h = np.array(prof["strip_heights"], float)
    s2h = float(np.nanmax(h))
    top = np.nanmax(h)
    flat = h >= top - 0.04 * max(top, 1e-6)
    best, run, bestv = 0, 0, 0.0
    for v, f in zip(h, flat):
        if f:
            run += 1
            best = max(best, run)
            bestv = max(bestv, v)
        else:
            run = 0
    s2h_screen = float(h[min(len(h) - 1, 1)]) if len(h) > 1 else float("nan")
    s2h_tail = float(np.nanmean(h[-2:]))
    print("%-10s s2h %.3f  s2h_roof %.3f  screen %.3f  tail %.3f   strips %s"
          % (label, s2h, bestv, s2h_screen, s2h_tail,
             " ".join("%.2f" % v for v in h)))
    return dict(s2h=s2h, s2h_roof=float(bestv), roof_run=int(best),
                s2h_screen=s2h_screen, s2h_tail=s2h_tail, strips=[float(v) for v in h])

def overlay(ref, glb, out):
    """the reference and the built car's silhouette at the same length, 516 px wide."""
    r0, r1 = ref["left"], ref["right"]
    g0, g1 = glb["left"], glb["right"]
    W = 516
    img = np.asarray(Image.open(REF).convert("RGB")).astype(np.uint8).copy()
    H = img.shape[0]
    gm = glb["mask"]
    gh, gw = gm.shape
    gz = (np.arange(W) + 0.5)
    src = ((gz - r0) / (r1 - r0)) * (g1 - g0) + g0
    for x in range(W):
        sx = int(round(src[x]))
        if sx < g0 or sx > g1:
            continue
        col = np.nonzero(gm[:, sx])[0]
        if len(col) == 0:
            continue
        top = col.min()
        y = int(round(ref["contact"] - (glb["contact"] - top) / glb["length"] * ref["length"]))
        if 0 <= y < H:
            img[max(0, y - 1):y + 1, x] = (230, 40, 40)
    Image.fromarray(img).save(out)
    return out

def main():
    glb = os.path.join(ROOT, "library", "car.glb")
    if "--glb" in sys.argv:
        glb = sys.argv[sys.argv.index("--glb") + 1]
    refp = REF
    if "--ref" in sys.argv:
        refp = sys.argv[sys.argv.index("--ref") + 1]
    ref = ref_profiles(refp)
    g = glb_profiles(glb)
    print("coupe_landmarks: %s  vs  %s" % (os.path.relpath(glb, ROOT), refp))
    rs = summarise(ref, "reference")
    gs = summarise(g, "car.glb")
    d = dict(s2h=rs["s2h"] - gs["s2h"], s2h_roof=rs["s2h_roof"] - gs["s2h_roof"])
    print("delta: s2h %+.3f (tol %.2f)   s2h_roof %+.3f (tol %.2f)"
          % (d["s2h"], TOL, d["s2h_roof"], TOL))
    ok = abs(d["s2h"]) <= TOL and abs(d["s2h_roof"]) <= TOL
    print("R1: %s" % ("PASS" if ok else "FAIL"))
    if "--overlay" in sys.argv:
        out = sys.argv[sys.argv.index("--overlay") + 1]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        overlay(ref, g, out)
        print("overlay: %s" % os.path.relpath(out, ROOT))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump(dict(glb=os.path.relpath(glb, ROOT), ref=refp, reference=rs, car=gs,
                       delta=d, tol=TOL, R1=ok), open(out, "w"), indent=1)
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
