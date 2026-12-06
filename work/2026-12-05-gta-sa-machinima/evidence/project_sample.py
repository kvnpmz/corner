"""project_sample.py - project named world points through a shot's camera, sample the
render where they land, and (with --solve) print the albedo each set material needs so its
surface comes out on a palette tone.

The renderer is linear in albedo, so a single measurement per material is enough:

    albedo_new = albedo_old * (tone_pre_linear / measured_pre_linear)

where tone_pre_linear is the target tone with the 12 % #FFB877 grade undone (src/grade.py
--pre), and measured_pre_linear is the sampled pixel with the same grade undone.

usage:
  python3 evidence/project_sample.py --shot 0 --img out/f164.png
  python3 evidence/project_sample.py --shot 0 --img out/f164.png --solve
"""
import argparse, json, subprocess, sys
import numpy as np
from PIL import Image

sys.path.insert(0, "evidence")
from solve_grade import pre_hex, srgb_to_lin  # noqa: E402

# the shots, mirrored from src/scene.ts (raea frame: x right, y up, +z toward viewer)
SHOTS = [
    dict(cam=(-3.25, 1.60, -70.60), target=(-3.05, 1.16, -88.00), lens=24, w=540, h=960),
    dict(cam=(-2.70, 1.45, -82.70), target=(-3.35, 0.98, -79.10), lens=35, w=540, h=960),
    dict(cam=(-3.00, 1.65, -86.40), target=(-2.85, 1.02, -70.00), lens=24, w=540, h=960),
]

# current albedos, linear, exactly as set.forma has them (sRGB values there, so this is
# srgb_to_lin of the forma tuple)
FORMA_ALBEDO = {
    "asphalt":    (0.096, 0.107, 0.103),
    "pavement":   (0.320, 0.315, 0.288),
    "kerb":       (0.430, 0.416, 0.384),
    "stucco":     (0.620, 0.593, 0.524),
    "stucco2":    (0.556, 0.523, 0.457),
    "foliage":    (0.154, 0.344, 0.040),
    "carpaint":   (0.286, 0.116, 0.086),
    "roadpaint":  (0.717, 0.702, 0.640),
    "skin":       (0.624, 0.345, 0.184),
    "shirt":      (0.800, 0.782, 0.741),
    "denim":      (0.239, 0.325, 0.459),
}

TARGETS = {
    "asphalt":   "#46423C",
    "pavement":  "#9C8B74",
    "kerb":      "#B3A18A",
    "stucco":    "#DFC29B",
    "stucco_sh": "#8C6A4E",
    "foliage":   "#4E6A33",
    "carpaint":  "#7C3024",
    "roadpaint": "#D8C6A4",
    "skin":      "#9C6642",
    "shirt":     "#DCD3C1",
    "denim":     "#3F5675",
}

# sample points in raea world space, chosen on surfaces that face the camera and are not
# occluded: (name, target_material, x, y, z)
POINTS = {
    0: [
        # the road ladder: three points on the carriageway that read as road in frame 164
        ("road mid  (screen 300,620)",  "asphalt",   -0.65, 0.004, -81.0),
        ("road near (screen 300,870)",  "asphalt",   -2.55, 0.004, -73.6),
        ("road far  (screen 330,530)",  "asphalt",    0.55, 0.004, -92.0),
        ("pavement, near left",         "pavement",  -4.95, 0.165, -74.5),
        ("left facade, street face",    "stucco",    -6.55, 2.60,  -86.0),
        ("right facade, street face",   "stucco",     6.55, 2.60,  -78.0),
    ],
    1: [
        ("road at the door",            "asphalt",   -1.60, 0.004, -79.0),
        ("car flank (near side)",       "carpaint",  -3.19, 0.70,  -78.0),
        ("left pavement by the car",    "pavement",  -4.95, 0.165, -77.5),
        ("left facade, street face",    "stucco",    -6.55, 2.60,  -80.0),
    ],
    2: [
        ("road down-street",            "asphalt",   -1.60, 0.004, -80.0),
        ("left pavement, 10 m",         "pavement",  -4.95, 0.165, -80.0),
        ("left facade, street face",    "stucco",    -6.55, 2.60,  -82.0),
        ("right facade far",            "stucco",     6.55, 2.60,  -70.0),
    ],
}


def basis(shot):
    cam = np.array(shot["cam"], float)
    f = np.array(shot["target"], float) - cam
    f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    fl = (shot["h"] * 0.5) / np.tan(np.arctan(12.0 / shot["lens"]))
    return cam, f, r, u, fl


def project(shot, p):
    cam, f, r, u, fl = basis(shot)
    d = np.array(p, float) - cam
    z = d @ f
    if z <= 0.05:
        return None, z
    x = shot["w"] * 0.5 + fl * (d @ r) / z
    y = shot["h"] * 0.5 - fl * (d @ u) / z
    return (x, y), z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", type=int, default=0)
    ap.add_argument("--img", required=True)
    ap.add_argument("--solve", action="store_true")
    a = ap.parse_args()
    shot = SHOTS[a.shot]
    img = np.asarray(Image.open(a.img).convert("RGB")).astype(float)
    H, W = img.shape[:2]
    rows, solved = [], {}
    for name, mat, x, y, z in POINTS[a.shot]:
        (sx, sy), depth = project(shot, (x, y, z))
        if sx is None or not (0 <= sx < W and 0 <= sy < H):
            rows.append(f"  {name:30s} OFF FRAME ({sx}, {sy})")
            continue
        s = 3
        c = img[int(sy) - s:int(sy) + s + 1, int(sx) - s:int(sx) + s + 1].reshape(-1, 3).mean(0)
        measured_pre = srgb_to_lin(c)
        tgt = "#" + pre_hex(TARGETS[mat]).lstrip("#")
        target_pre = srgb_to_lin(np.array([int(tgt[i:i + 2], 16) for i in (1, 3, 5)], float))
        y_meas = 0.2126 * measured_pre[0] + 0.7152 * measured_pre[1] + 0.0722 * measured_pre[2]
        y_targ = 0.2126 * target_pre[0] + 0.7152 * target_pre[1] + 0.0722 * target_pre[2]
        rows.append(f"  {name:30s} ({int(sx):3d},{int(sy):3d}) d={depth:5.1f}m  "
                    f"#{int(round(c[0])):02X}{int(round(c[1])):02X}{int(round(c[2])):02X}"
                    f"  Ypre {y_meas:.4f} vs target {y_targ:.4f}"
                    f"  ratio {y_targ/max(y_meas,1e-5):.3f}")
        solved.setdefault(mat, []).append((y_targ, y_meas, c, target_pre))
    print(f"shot {a.shot}  {a.img}  {W}x{H}")
    print("\n".join(rows))
    if a.solve:
        print("\nsolved albedos (forma sRGB tuples; paste into set.forma):")
        for mat, samples in solved.items():
            ratios = [t / max(m, 1e-5) for t, m, _, _ in samples]
            ratio = float(np.median(ratios))
            cur = np.array(FORMA_ALBEDO[mat], float)
            newlin = np.clip(srgb_to_lin(cur * 255.0) * ratio, 0, 1)
            new_srgb = np.where(newlin <= 0.0031308, newlin * 12.92,
                                1.055 * newlin ** (1 / 2.4) - 0.055)
            tup = tuple(round(float(v), 3) for v in new_srgb)
            print(f"  a_{mat:9s} = {tup}   (ratio {ratio:.3f}, n={len(samples)})")


if __name__ == "__main__":
    main()
