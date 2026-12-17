"""Paint the afterrain-art man's albedo maps in UV space (build/ar/tex).

All artwork comes from the afterrain experiment's `oil.png` (an imagegen sheet made for it, read
in place, never modified): the portrait (top left), the wavy locks (top right), the jacket front
(bottom left) and plain jacket cloth (bottom right).

  skin   The portrait is fitted to the head with a thin-plate spline through landmarks
         (ar_landmarks.py) and projected from the front onto every front-facing texel of the
         face and hair. Where the head turns away from the painting's view, it fades into
         skin, stubble and hair colours sampled from the portrait itself, with the locks
         painting wrapped over the hair mass.
  cloth  The open-collar shirt is reupholstered as the rust jacket: the plain cloth wrapped
         triplanar, the pockets, flaps, buttons, badge and placket cut from the jacket front
         and placed at life size, the collar in brown corduroy, stitching along every edge.
  knit   Navy rib for the turtleneck, coloured from the painted turtleneck.
  eyes   The MakeHuman eye map recoloured to the portrait's amber-brown irises.
"""
from pathlib import Path

import cv2
import numpy as np

import ar_character as AC
import ar_landmarks as L
import mh
import noise as N
import paint_char as PC
import uvgl

TEX = AC.AR / "tex"
OIL = Path("/workspace/test/afterrain/data/oil.png")
S = 2048
lin, srgb, smooth = PC.srgb_to_lin, PC.lin_to_srgb, PC.smooth

# Painted skin is a strong ochre; afterrain lifted green and blue the same way (art * (1.045, 1.176, 1.16)).
SKIN_FIX = np.array([1.0, 1.30, 1.70])
SKIN_SAT = 0.85


def oil():
    return cv2.imread(str(OIL))[..., ::-1].astype(np.float32) / 255


def crops():
    o = oil()
    return {"portrait": o[:627, :627], "locks": o[:619, 632:1249], "shell": o[627:1254, :627],
            "sleeve": o[633:1248, 634:1249]}


def sample(img, u, v, border=cv2.BORDER_REFLECT_101):
    """Bilinear lookup of img (H, W, C) at pixel coords u, v (any shape)."""
    return cv2.remap(img, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=border)


def blur(a, sigma):
    return cv2.GaussianBlur(a, (0, 0), sigma)


def lum(c):
    return c @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def raster_mesh(fv, ft, vt, values):
    fv3 = uvgl.quads_to_tris(fv)
    ft3 = uvgl.quads_to_tris(ft)
    return uvgl.raster(vt[ft3], values[fv3], S)


# --------------------------------------------------------------------------- skin
def subject_mask(n=627):
    """The head, hair and neck in the portrait (the plain canvas around them is left out)."""
    pts = np.array([(80, 0), (570, 0), (598, 70), (606, 170), (600, 260), (585, 330), (560, 395), (515, 430),
                    (495, 480), (490, 627), (160, 627), (150, 500), (130, 440), (95, 400), (70, 330), (45, 250),
                    (40, 150), (55, 60)], np.int32)
    m = np.zeros((n, n), np.float32)
    cv2.fillPoly(m, [pts], 1.0)
    return blur(m, 6)


def portrait_lin(por, delight=0.0):
    """The portrait in linear light. delight > 0 divides out part of its broad shading; the shot
    keeps all of it (delight 0): tested at 0, 0.5 and 1, the painting's own soft light reads best
    on top of the bake (study/afterrain/face_shading_test.png)."""
    p = lin(por) * SKIN_FIX
    L0 = lum(p)
    p = L0[..., None] + (p - L0[..., None]) * SKIN_SAT
    Lb = blur(L0, 22)
    face = Lb[200:520, 180:470]
    shade = np.clip(Lb / np.median(face), 0.25, 4.0) ** delight
    return p / shade[..., None]


def paint_skin(delight=0.0):
    f = np.load(AC.CHAR / "fields.npz")
    art = crops()
    fv, ft, vt = f["fv"], f["ft"], f["vt"]
    pos = raster_mesh(fv, ft, vt, f["pos"])
    cov = pos[..., 3]
    p = pos[..., :3]
    q = raster_mesh(fv, ft, vt, f["shell"])[..., :3]
    nrm = raster_mesh(fv, ft, vt, f["nrm"])[..., :3]
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9
    fl = raster_mesh(fv, ft, vt, np.stack([f["hair"], f["beard"], f["lip"], f["hair_h"]], -1))
    hair_w, beard_w, lip_w, hair_h = (fl[..., i] for i in range(4))
    m = cov > 0

    def F(pp, octaves=3, seed=0):
        out = np.zeros(pp.shape[:-1], np.float32)
        out[m] = N.fbm3(pp[m], octaves, seed)
        return out

    def V(pp, seed=0):
        out = np.zeros(pp.shape[:-1], np.float32)
        out[m] = N.value3(pp[m], seed)
        return out

    por = art["portrait"]
    plin = portrait_lin(por, delight)
    # --- projection of the portrait (front-facing face and hair)
    head = m & (p[..., 1] > 6.4) & (np.abs(p[..., 0]) < 1.6)
    pm = L.PortraitMap(f["eye_l"], f["eye_r"])
    U = np.full((S, S), -999.0, np.float32)
    Vv = np.full((S, S), -999.0, np.float32)
    idx = np.nonzero(head)
    pts = q[idx]
    out = np.concatenate([pm(pts[i:i + 200000, 0], pts[i:i + 200000, 1]) for i in range(0, len(pts), 200000)])
    U[idx], Vv[idx] = out[:, 0], out[:, 1]
    proj = sample(plin, U, Vv)
    inside = (smooth(2, 10, U) * smooth(2, 10, 626 - U) * smooth(-30, 6, Vv) * smooth(2, 10, 626 - Vv))
    subj = sample(subject_mask(), U, Vv, cv2.BORDER_CONSTANT)
    nz = nrm[..., 2]
    w = smooth(0.10, 0.50, nz) * inside * subj * head
    # --- colours sampled from the painting for everything it cannot see
    skin_col = np.median(plin[290:340, 180:230].reshape(-1, 3), 0) * 0.55 + np.median(plin[290:340, 420:470].reshape(-1, 3), 0) * 0.45
    beard_col = np.median(plin[480:530, 250:400].reshape(-1, 3), 0)
    stub_col = np.percentile(plin[470:540, 230:420].reshape(-1, 3), 15, axis=0)
    hair_col = np.median(plin[10:80, 150:500].reshape(-1, 3), 0)
    # Skin detail (folds, knuckles, nails, ear rims) from the CC0 MakeHuman map, as relative value.
    mhs, _ = PC.load_rgb(PC.SKIN, S)
    ml = lum(lin(mhs))
    detail = np.clip(ml / (blur(ml, 10) + 1e-4), 0.55, 1.5) ** 0.7
    mott = F(p * 9.0, 3, seed=3)
    blotch = F(p * 30.0, 2, seed=4)
    # Away from the painting's view the skin keeps the painting's own local colour: the
    # projected colour, weighted and blurred far out across the UV islands, else the cheek tone.
    wb = blur(w * (1 - smooth(0.2, 0.6, hair_w)), 48)
    cb = blur(proj * (w * (1 - smooth(0.2, 0.6, hair_w)))[..., None], 48)
    near = cb / np.maximum(wb, 1e-4)[..., None]
    k = smooth(0.02, 0.15, wb)[..., None]
    local = skin_col * (1 - k) + near * k
    skin = local * detail[..., None] * ((0.90 + 0.20 * mott) * (0.88 + 0.24 * blotch))[..., None]
    # Stubble where the painting does not reach (under the jaw, the sides of the face).
    dots = smooth(0.45, 0.85, 0.6 * V(p * 140.0, seed=11) + 0.4 * V(p * 70.0, seed=12))
    bw = smooth(0.0, 1.0, beard_w)[..., None]
    skin = skin * (1 - bw * 0.55) + bw * 0.55 * (beard_col * (0.8 + 0.2 * mott[..., None]))
    skin = skin * (1 - bw * 0.30 * dots[..., None]) + bw * 0.30 * dots[..., None] * stub_col
    # --- hair: the locks painting wrapped over the mass from the crown, mirrored so it never seams.
    locks = lin(art["locks"])
    gain = hair_col / (np.median(locks.reshape(-1, 3), 0) + 1e-6) * 0.75
    locks = locks * gain
    ll = lum(locks)[..., None]
    locks = np.median(ll) * (ll / np.median(ll)) ** 0.75 * (locks / np.maximum(ll, 1e-6))
    c = np.array([0.0, float(f["eye_l"][1]) + 0.35, float(f["eye_l"][2]) - 0.80])
    d = q - c
    r = np.linalg.norm(d, axis=-1) + 1e-6
    az = np.arctan2(d[..., 0], d[..., 2])
    pol = np.arccos(np.clip(d[..., 1] / r, -1, 1))
    TILE = 1.05            # radians of head per painting: locks about 2.5 cm wide
    lu = (az / TILE) * 619
    lv = (pol / TILE) * 619 + 140
    hair = sample(locks, lu, lv, cv2.BORDER_REFLECT_101)
    tuft = F(q * 22.0, 2, seed=24)
    hair = hair * (0.85 + 0.30 * tuft)[..., None]
    edge = F(p * 14.0, 3, seed=31)
    hm = smooth(0.0, 0.08, hair_h + 0.05 * (edge - 0.5) + 0.02) * (hair_w > 0.001)
    hm = hm[..., None]
    base = skin * (1 - hm) + hair * hm
    col = base * (1 - w[..., None]) + proj * w[..., None]
    # Lash line where the lids really are, so the eye openings always read.
    rgb_l, alpha = PC.load_rgb(str(f["lash_tex"]))
    if alpha is None:
        alpha = 1 - rgb_l.mean(-1)
    src = np.concatenate([rgb_l * alpha[..., None], alpha[..., None]], -1)
    tr = uvgl.transfer(src, f["lash_texuv"], f["lash_skinuv"], S)
    a = np.clip(blur(tr[..., 3], 1.2) * 1.6, 0, 1)[..., None] * 0.65
    col = col * (1 - a) + np.array([0.020, 0.012, 0.008]) * a
    out = srgb(col)
    out = uvgl.dilate(out, cov, 6)
    PC.save(TEX / "skin_albedo.png", out)
    PC.save(TEX / "debug_skin_weight.png", np.stack([w, hm[..., 0], bw[..., 0]], -1))
    return out


# --------------------------------------------------------------------------- cloth
ART_K = 0.0062          # dm per jacket-art pixel: a 13 cm pocket is 210 px in the painting
ART_V = (305.0, 212.0)  # the art's V bottom ...
OUR_V = (0.0, 5.95)     # ... sits at the bottom of the shirt's V opening (rest pose, dm)


def art_px(x, y):
    return ART_V[0] + (x - OUR_V[0]) / ART_K, ART_V[1] - (y - OUR_V[1]) / ART_K


def element_masks(n=627):
    """Pockets with flaps and buttons, the badge and the button placket, in jacket-art pixels."""
    m = np.zeros((n, n), np.float32)
    for poly in ([(10, 268), (232, 268), (232, 548), (10, 548)], [(392, 262), (618, 262), (618, 548), (392, 548)],
                 [(425, 205), (585, 205), (585, 262), (425, 262)], [(282, 212), (352, 212), (352, 627), (282, 627)]):
        cv2.fillPoly(m, [np.array(poly, np.int32)], 1.0)
    return blur(m, 3)


def triplanar(img, p, n, tile, ofs=(0.0, 0.0)):
    """Mirror-tiled planar lookups along the three axes, blended by the normal."""
    h, w = img.shape[:2]
    an = np.abs(n) ** 4
    an /= an.sum(-1, keepdims=True) + 1e-9
    out = 0
    for axis, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        u = (p[..., a] / tile + ofs[0]) * w
        v = (-p[..., b] / tile + ofs[1]) * h
        out = out + sample(img, u, v) * an[..., axis:axis + 1]
    return out


def paint_cloth():
    art = crops()
    d = np.load(AC.CHAR / "rest.npz")
    pos = d["cloth_hi.pos"] / 0.1
    P = np.stack([pos[:, 0], pos[:, 2], -pos[:, 1]], -1)          # dm, MakeHuman axes
    faces, fuv = d["cloth_hi.faces"], d["cloth_hi.uv"]
    tri = uvgl.quads_to_tris(faces)
    tuv = uvgl.quads_to_tris(np.arange(len(faces) * 4).reshape(-1, 4))
    uvt = fuv.reshape(-1, 2)[tuv]
    rp = uvgl.raster(uvt, P[tri], S)
    cov = rp[..., 3]
    p = rp[..., :3]
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    fn = np.cross(b - a, c - a)
    vn = np.zeros_like(P)
    for k in range(3):
        np.add.at(vn, tri[:, k], fn)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9
    n = uvgl.raster(uvt, vn[tri], S)[..., :3]
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    # Islands: collar (small, at the neck), shirt, jeans.
    isl = PC.uv_islands(faces, fuv)
    ids = np.zeros(len(faces), np.float32)
    for rid in np.unique(isl):
        mm = isl == rid
        cy = P[faces[mm]].mean((0, 1))[1]
        ids[mm] = 2 if (cy > 6.4 and mm.sum() < 120) else (1 if cy > 2.4 else 0)
    tid = np.r_[np.arange(len(faces)), np.arange(len(faces))]
    idr = uvgl.raster(uvt, np.repeat(ids[tid][:, None, None], 3, 1).astype(np.float32), S)[..., 0]
    shirt = (idr > 0.5) & (idr < 1.5) & (cov > 0)
    collar = (idr > 1.5) & (cov > 0)
    jeans = (idr < 0.5) & (cov > 0)
    m = cov > 0

    def F(pp, octaves=3, seed=0):
        out = np.zeros(pp.shape[:-1], np.float32)
        out[m] = N.fbm3(pp[m], octaves, seed)
        return out

    sleeve = lin(art["sleeve"])
    shell = lin(art["shell"])
    fabric = triplanar(sleeve, p, n, 2.4, (0.13, 0.27))
    # Match the plain cloth to the jacket front's body colour.
    body_ref = np.median(shell[380:600, 330:400].reshape(-1, 3), 0)
    fabric = fabric * (body_ref / (np.median(sleeve.reshape(-1, 3), 0) + 1e-6))
    fabric = fabric * (0.92 + 0.16 * F(p * 3.0, 3, seed=7))[..., None]
    col = fabric.copy()
    # Front elements at life size, on the front panels only.
    u, v = art_px(p[..., 0], p[..., 1])
    front = smooth(0.25, 0.55, n[..., 2]) * shirt
    em = sample(element_masks(), u, v, cv2.BORDER_CONSTANT) * front
    el = sample(shell, u, v, cv2.BORDER_REFLECT_101)
    col = col * (1 - em[..., None]) + el * em[..., None]
    # Corduroy collar: brown with wales across the collar.
    cord = np.median(shell[40:130, 120:200].reshape(-1, 3), 0)
    th = np.arctan2(p[..., 0], p[..., 2] + 0.2)
    wale = 0.5 + 0.5 * np.sin(th * 160 + 3.0 * F(p * 6.0, 2, seed=9))
    cor = cord * (0.78 + 0.30 * wale + 0.10 * F(p * 8.0, 2, seed=10))[..., None]
    col = np.where(collar[..., None], cor, col)
    # Stitching: a dark seam and lighter stitches a few mm inside every garment edge.
    edge = cv2.distanceTransform((cov > 0).astype(np.uint8), cv2.DIST_L2, 5)
    seam = smooth(1.0, 3.0, edge) * (1 - smooth(5.0, 8.0, edge))
    stitch = smooth(9.0, 10.5, edge) * (1 - smooth(11.5, 13.0, edge))
    dash = (np.sin((p[..., 0] + p[..., 1] + p[..., 2]) * 70) > 0.1).astype(np.float32)
    shirt_or_collar = (shirt | collar).astype(np.float32)
    col = col * (1 - 0.35 * seam * shirt_or_collar)[..., None]
    col = col * (1 + 0.45 * stitch * dash * shirt_or_collar)[..., None]
    # The painting's rust is lit by a soft studio light; in the kitchen's low sun it glows and
    # outshines the face, so the jacket is held a little darker and calmer than the painting.
    L0 = lum(col)[..., None]
    calm = (L0 + (col - L0) * 0.88) * 0.80
    col = np.where((shirt | collar)[..., None], calm, col)
    # Trousers: dark brown-grey, never in shot (under the table).
    jl = np.array([0.030, 0.026, 0.024]) * (0.85 + 0.3 * F(p * 4.0, 3, seed=12))[..., None]
    col = np.where(jeans[..., None], jl, col)
    out = srgb(col)
    out = uvgl.dilate(out, cov, 8)
    PC.save(TEX / "cloth_albedo.png", out)
    return out


# --------------------------------------------------------------------------- knit
def paint_knit(size=512):
    # The painted turtleneck is a near-black charcoal; afterrain's render of it reads navy.
    navy = lin(np.array([44, 48, 70]) / 255.0)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    u = xx / size
    v = 1 - yy / size
    ribs = 0.5 + 0.5 * np.sin(u * 2 * np.pi * 64)
    heather = N.fbm2(u * 40, v * 12, 3, seed=5)
    speck = N.value2(u * 300, v * 300, seed=6)
    t = v * 1.06
    fold = 1 - 0.30 * np.exp(-((t - 0.60) / 0.05) ** 2)
    val = (0.70 + 0.38 * ribs + 0.16 * (heather - 0.5) + 0.10 * (speck - 0.5)) * fold
    col = navy * val[..., None]
    PC.save(TEX / "knit_albedo.png", srgb(col))


# --------------------------------------------------------------------------- eyes
def paint_eyes():
    """Two painted eyes on the MakeHuman eye layout: warm sclera, amber-brown iris with a dark
    rim and a modest pupil, the portrait's colours."""
    eye, _ = PC.load_rgb(mh.ASSETS / "eyes/materials/brown_eye.png")
    h, w = eye.shape[:2]
    e = lin(eye)
    hsv = cv2.cvtColor(np.uint8(eye * 255), cv2.COLOR_RGB2HSV)
    iris_m = ((hsv[..., 1] > 60) | (hsv[..., 2] < 60)).astype(np.uint8)
    iris_m = cv2.morphologyEx(iris_m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, cents = cv2.connectedComponentsWithStats(iris_m)
    big = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > h * w * 0.02]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sclera = lin(np.array([165, 132, 108]) / 255.0)
    out = np.broadcast_to(sclera, e.shape).copy()
    out = out * (0.92 + 0.08 * N.fbm2(xx / 40, yy / 40, 3, seed=3))[..., None]
    iris = lin(np.array([112, 68, 34]) / 255.0)
    rim = lin(np.array([48, 28, 16]) / 255.0)
    pupil = lin(np.array([16, 10, 8]) / 255.0)
    for i in big:
        cx, cy = cents[i]
        R = np.sqrt(stats[i, cv2.CC_STAT_AREA] / np.pi)
        r = np.hypot(xx - cx, yy - cy) / R
        ang = np.arctan2(yy - cy, xx - cx)
        streak = 0.85 + 0.3 * N.fbm2(ang * 6, r * 3, 2, seed=7)
        col = iris * streak[..., None] * (0.8 + 0.4 * smooth(0.35, 0.9, 1 - r))[..., None]
        col = col * (1 - smooth(0.78, 0.98, r))[..., None] + rim * smooth(0.78, 0.98, r)[..., None]
        col = np.where((r < 0.36)[..., None], pupil, col)
        a = (1 - smooth(1.0, 1.08, r))[..., None]
        out = out * (1 - a) + col * a
    PC.save(TEX / "eye_albedo.png", srgb(out))


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["skin", "cloth", "knit", "eyes"]
    for w in which:
        {"skin": paint_skin, "cloth": paint_cloth, "knit": paint_knit, "eyes": paint_eyes}[w]()
        print("painted", w, flush=True)
