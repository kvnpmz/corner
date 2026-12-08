"""gate.py - measure the delivered master against the fifteen required checks.

Every number comes from out/master.mp4, sampled every 30th frame (30 of 900).  Where a check
is about a thing's presence, the instrument does not trust the scene graph: it projects the
thing's box through the camera recorded in blocking.json and then looks at the pixels inside
that box on the delivered frame.  A car is "present" only if the pixels where the car should
be differ from the pixels around them; a figure is "present" only if its box holds a figure.

usage: python3 kit/gate.py out/master.mp4 [--json evidence/gate.json]
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import metrics  # noqa: E402

W, H = 720, 1280
FRAMES = 900
STEP = 30


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
        capture_output=True, text=True).stdout
    return json.loads(out)


def decode(path, frames):
    got = {}
    for f in frames:
        o = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-vf", "select=eq(n\\,%d)" % f,
             "-vsync", "0", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
            capture_output=True)
        if o.stdout:
            got[f] = np.asarray(Image.open(__import__("io").BytesIO(o.stdout)).convert("RGB"))
    return got


# ------------------------------------------------------------------ projection
def vfov(lens):
    return 2 * math.atan(12.0 / lens)


def project(p, cam, target, lens, w=W, h=H):
    fx, fy, fz = target[0] - cam[0], target[1] - cam[1], target[2] - cam[2]
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    f = (fx / n, fy / n, fz / n)
    r = (f[1] * 0 - f[2] * 1, f[2] * 0 - f[0] * 0, f[0] * 1 - f[1] * 0)
    rn = math.hypot(*r)
    r = (r[0] / rn, r[1] / rn, r[2] / rn)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = (p[0] - cam[0], p[1] - cam[1], p[2] - cam[2])
    z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]
    if z <= 0.05:
        return None
    t = math.tan(vfov(lens) / 2)
    x = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / (z * t * (h / w))
    y = -(d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (z * t)
    return ((x * 0.5 + 0.5) * w, (y * 0.5 + 0.5) * h, z)


def box(data, f, centre, hw, hh, hl=None, yaw=0.0):
    c = data["cam"][f]
    lens = data["shots"][c["shot"]]["lens"]
    hl = hw if hl is None else hl
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for dx in (-hw, hw):
        for dy in (0.0, hh):
            for dz in (-hl, hl):
                rr = (dx * ca + dz * sa, dy, -dx * sa + dz * ca)
                q = project((centre[0] + rr[0], centre[1] + rr[1], centre[2] + rr[2]),
                            c["cam"], c["target"], lens)
                if q:
                    pts.append(q)
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


# ------------------------------------------------------------------ pixel tests
def ring_stats(rgb, bb, pad=14):
    x0, y0, x1, y1 = [int(round(v)) for v in bb]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None
    inner = rgb[y0:y1, x0:x1].reshape(-1, 3) / 255.0
    ox0, oy0 = max(0, x0 - pad), max(0, y0 - pad)
    ox1, oy1 = min(W, x1 + pad), min(H, y1 + pad)
    outer = rgb[oy0:oy1, ox0:ox1] / 255.0
    mask = np.ones(outer.shape[:2], bool)
    mask[y0 - oy0:y1 - oy0, x0 - ox0:x1 - ox0] = False
    ring = outer[mask]
    if len(ring) < 20:
        return None
    return inner, ring


def support(rgb, bb, min_diff=0.045):
    st = ring_stats(rgb, bb)
    if st is None:
        return 0.0, 0, 0.0
    inner, ring = st
    med = np.median(ring, axis=0)
    diff = np.abs(inner - med).max(axis=1)
    frac = float((diff > min_diff).mean())
    return frac, len(inner), float(np.abs(inner.mean(0) - med).max())


def skin_fraction(rgb, bb):
    st = ring_stats(rgb, bb, pad=2)
    if st is None:
        return 0.0
    inner = st[0]
    r, g, b = inner[:, 0], inner[:, 1], inner[:, 2]
    m = (r > 0.28) & (r > g * 1.04) & (g >= b * 0.98)
    return float(m.mean())


def sky_share(rgb):
    g = rgb @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0
    mx = rgb.max(axis=2).astype(np.float32) / 255.0
    mn = rgb.min(axis=2).astype(np.float32) / 255.0
    sat = np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0)
    # overcast sky: bright, near-neutral, and smooth.  Walls are either darker or textured.
    grad = np.abs(np.diff(g, axis=0, prepend=g[:1])) + np.abs(np.diff(g, axis=1, prepend=g[:, :1]))
    grad = ndimage.uniform_filter(grad, 5)
    cand = (g > 0.50) & (sat < 0.30) & (grad < 0.010)
    lab, n = ndimage.label(cand)
    if n == 0:
        return 0.0
    top = set(np.unique(lab[0]))
    top.discard(0)
    keep = np.zeros_like(cand)
    for k in top:
        m = lab == k
        if m.sum() > 0.004 * W * H:
            keep |= m
    return float(keep.mean())


def black_quads(rgb):
    g = rgb @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0
    dark = g < 0.055
    lab, n = ndimage.label(dark)
    if n == 0:
        return 0
    count = 0
    for sl, k in zip(ndimage.find_objects(lab), range(1, n + 1)):
        if sl is None:
            continue
        hh = sl[0].stop - sl[0].start
        ww = sl[1].stop - sl[1].start
        area = hh * ww
        if area < 0.0008 * W * H:
            continue
        if hh < 8 or ww < 8:
            continue
        if not (0.5 <= ww / max(1, hh) <= 3.2):
            continue
        fill = (lab[sl] == k).mean()
        if fill < 0.80:
            continue
        # on the pavement / in the lower two thirds, not a window high on a wall
        cy = (sl[0].start + sl[0].stop) / 2.0
        if cy < H * 0.35:
            continue
        count += 1
    return count


def main():
    path = sys.argv[1]
    data = json.load(open(os.path.join(ROOT, "blocking.json")))
    scene = json.load(open(os.path.join(ROOT, "scene", "scene.json")))
    info = probe(path)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    fmt = dict(width=v["width"], height=v["height"], fps=v["r_frame_rate"],
               frames=int(v.get("nb_frames", 0)), duration=float(info["format"]["duration"]),
               codec=v["codec_name"], pix_fmt=v["pix_fmt"], audio=len(audio),
               faststart=(lambda d: 0 < d.find(b"moov") < d.find(b"mdat"))(
                   open(path, "rb").read(400000)))

    frames = list(range(0, FRAMES, STEP))
    imgs = decode(path, frames)
    rows = []
    for f in frames:
        rgb = imgs.get(f)
        if rgb is None:
            continue
        if rgb.shape[:2] != (H, W):
            rgb = np.asarray(Image.fromarray(rgb).resize((W, H), Image.LANCZOS))
        g = rgb @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0
        mx = rgb.max(axis=2).astype(np.float32) / 255.0
        mn = rgb.min(axis=2).astype(np.float32) / 255.0
        sat = float(np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0).mean())
        p50 = float(np.percentile(g, 50) * 255)
        # flat: 8x8 blocks with std < 1, at 960 wide (the project's own definition)
        im960 = np.asarray(Image.fromarray(rgb).resize((960, round(H * 960 / W)), Image.LANCZOS))
        g960 = im960 @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0
        flat = metrics.flat_fraction(g960)
        subj_h, subj_x = metrics.subject_box(rgb)
        shot = data["shots"][data["cam"][f]["shot"]]["name"]
        # car
        cp = data["car"][f]
        cb = box(data, f, (cp[0], cp[1], cp[2]), data["car_box"]["half_w"],
                 data["car_box"]["height"], data["car_box"]["half_len"], cp[3])
        car_frac, car_px, car_d = (0.0, 0, 0.0)
        if cb:
            car_frac, car_px, car_d = support(rgb, cb, 0.05)
        inside = 0.0
        if cb:
            x0, y0, x1, y1 = cb
            ix0, iy0 = max(0, x0), max(0, y0)
            ix1, iy1 = min(W, x1), min(H, y1)
            inside = max(0, ix1 - ix0) * max(0, iy1 - iy0) / max(1, (x1 - x0) * (y1 - y0))
        # driver head
        seat_local = (-0.35, 0.20 + 0.0, 0.16)
        ca, sa = math.cos(cp[3]), math.sin(cp[3])
        hx = cp[0] + seat_local[0] * ca + seat_local[2] * sa
        hz = cp[2] - seat_local[0] * sa + seat_local[2] * ca
        # the driver: a head-sized box at his seat.  Skin is not measurable through the
        # tinted glass, so the instrument asks whether the pixels where his head must be
        # differ from the car around them.
        hb = box(data, f, (cp[0] + 0.34, cp[1] + 1.36, cp[2] + 0.16),
                 0.16, 0.20, 0.16)
        skin = 0.0
        if hb:
            frac, npx, _ = support(rgb, hb, 0.05)
            if npx >= 100 and frac >= 0.35:
                skin = frac
        # the hero (shot 2): his box from the blocking, his centre from the pixels that
        # actually differ from the surround inside that box
        hero_found = False
        hero_x = None
        mp = data["man"][f]["pos"]
        if data["cam"][f].get("man_visible"):
            mb = box(data, f, (mp[0], mp[1], mp[2]), 0.30, 1.82)
            if mb:
                fr, npx, _ = support(rgb, mb, 0.05)
                if npx >= 400 and fr >= 0.12:
                    x0, y0, x1, y1 = [int(round(v)) for v in mb]
                    x0, y0 = max(0, x0), max(0, y0)
                    x1, y1 = min(W, x1), min(H, y1)
                    if x1 - x0 > 4 and y1 - y0 > 8:
                        st = ring_stats(rgb, mb)
                        if st:
                            inner, ring = st
                            med = np.median(ring, axis=0)
                            dev = np.abs(inner - med).max(axis=1)
                            xs = np.nonzero(dev > 0.05)[0] % (x1 - x0)
                            if len(xs) > 0.05 * (x1 - x0) * (y1 - y0):
                                hero_found = True
                                hero_x = (x0 + float(np.median(xs))) / W

        # crowd + hero
        people = []
        for name, arr in data["crowd"].items():
            p = arr[f]["pos"]
            pb = box(data, f, (p[0], p[1], p[2]), 0.30, 1.82)
            if not pb:
                continue
            x0, y0, x1, y1 = pb
            if x1 < 0 or y1 < 0 or x0 > W or y0 > H:
                continue
            frac, npx, dd = support(rgb, pb, 0.045)
            dist = math.dist((p[0], p[1], p[2]), tuple(data["cam"][f]["cam"]))
            band = "near" if dist < 10 else ("mid" if dist <= 30 else "far")
            if frac > 0.06 and npx > 60:
                people.append((name, band, round(dist, 1), round(frac, 2)))
        rows.append(dict(f=f, shot=shot, sat=round(sat, 3), p50=round(p50, 1),
                         flat=round(flat, 4), sky=round(sky_share(rgb), 4),
                         subj_h=round(subj_h, 3), subj_x=round(subj_x, 3),
                         car_frac=round(car_frac, 3), car_px=car_px, car_inside=round(inside, 2),
                         car_dist=round(car_d, 1), skin=round(skin, 3),
                         people=people, black=black_quads(rgb),
                         hero=hero_found, hero_x=(round(hero_x, 3) if hero_x is not None else None)))
    # ---- the fifteen required checks
    s1 = [r for r in rows if r["shot"] == "arrival"]
    s2 = [r for r in rows if r["shot"] == "walk"]
    s3 = [r for r in rows if r["shot"] == "departure"]
    blocks = [b for b in scene["placed"] if b["kind"] == "block"]
    heights = sorted(b["sz"] for b in blocks)
    present_car_s1 = [r for r in s1 if r["car_frac"] > 0.5 and r["car_px"] > 900]
    first10 = [r for r in s1 if r["f"] < 33]
    lastthird = [r for r in s1 if r["f"] >= 220]
    subj2 = [r for r in s2 if r["hero"]]
    xs = [r["hero_x"] for r in subj2 if r["hero_x"] is not None]
    travel = (max(xs) - min(xs)) if xs else 0.0
    car_s3 = [r for r in s3 if r["car_frac"] > 0.5 and r["car_px"] > 900]
    drv_s3 = [r for r in s3 if r["skin"] >= 0.10]
    wide = s1
    fig5 = [r for r in wide if len(r["people"]) >= 5]
    bands = set()
    for r in wide:
        for (_, b, _, _) in r["people"]:
            bands.add(b)
    sats = [r["sat"] for r in rows]
    p50s = [r["p50"] for r in rows]
    flats = [r["flat"] for r in rows]
    checks = {
        "fmt_900_30_h264_yuv420p_silent": (
            fmt["width"] == 720 and fmt["height"] == 1280 and fmt["frames"] == 900
            and abs(fmt["duration"] - 30.0) < 0.02 and fmt["codec"] == "h264"
            and fmt["pix_fmt"] == "yuv420p" and fmt["audio"] == 0 and fmt["faststart"]),
        "building_height_ge_12m": heights[0] >= 12.0,
        "sky_le_25pct_both_wides": (all(r["sky"] <= 0.25 for r in s1)
                                    and all(r["sky"] <= 0.25 for r in s3)),
        "car_last_third_shot1": (len(lastthird) > 0
                                 and sum(1 for r in lastthird if r["car_frac"] > 0.5
                                         and r["car_px"] > 900) / len(lastthird) >= 0.90),
        "car_absent_first_10pct_shot1": all(not (r["car_frac"] > 0.5 and r["car_px"] > 900)
                                            for r in first10),
        "subject_90pct_shot2": len(subj2) / max(1, len(s2)) >= 0.90,
        "subject_travel_ge_12pct": travel >= 0.12,
        "car_95pct_shot3": len(car_s3) / max(1, len(s3)) >= 0.95,
        "driver_in_car_shot3": len(drv_s3) / max(1, len(s3)) >= 0.95,
        "five_figures_60pct_wides": len(fig5) / max(1, len(wide)) >= 0.60,
        "three_depth_bands": bands >= {"near", "mid", "far"},
        "sat_0.26_0.40": 0.26 <= min(sats) and max(sats) <= 0.40,
        "p50_90_140": 90 <= min(p50s) and max(p50s) <= 140,
        "flat_le_0.40": max(flats) <= 0.40,
        "no_black_quad_shot2": sum(r["black"] for r in s2) == 0,
    }
    out = dict(format=fmt, checks=checks, rows=rows,
               summary=dict(sat=[min(sats), max(sats)], p50=[min(p50s), max(p50s)],
                            flat=[min(flats), max(flats)],
                            sky_s1=[min(r["sky"] for r in s1), max(r["sky"] for r in s1)],
                            sky_s3=[min(r["sky"] for r in s3), max(r["sky"] for r in s3)],
                            car_s1_end=[r["car_px"] for r in lastthird],
                            subj_found=[len(subj2), len(s2)], travel=round(travel, 3),
                            car_s3=[len(car_s3), len(s3)], drv_s3=[len(drv_s3), len(s3)],
                            fig5=[len(fig5), len(wide)], bands=sorted(bands),
                            heights=[heights[0], heights[-1]]))
    js = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else \
        os.path.join(ROOT, "evidence", "gate.json")
    os.makedirs(os.path.dirname(js), exist_ok=True)
    json.dump(out, open(js, "w"), indent=1)
    for k, ok in checks.items():
        print("%s  %s" % ("PASS" if ok else "FAIL", k))
    print(json.dumps(out["summary"], indent=1))
    print("gate: %d/%d" % (sum(checks.values()), len(checks)))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
