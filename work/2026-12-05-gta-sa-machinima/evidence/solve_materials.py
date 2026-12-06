"""solve_materials.py - per-channel albedo solve for set.forma, from a measured render.

The engine frame is linear in albedo per channel, so one measurement per material gives
the correction exactly:

    albedo_new[ch] = albedo_old[ch] * (target_pre_linear[ch] / measured_linear[ch])

where target_pre_linear is the palette tone with the 12 % #FFB877 grade undone (the
unlit sky cards already carry their pre-grade value, so a lit surface must too), and
measured_linear is the rendered pixel in the RAW (pre-grade) engine frame.

The correction is per channel, not per luminance, because the key is #FFC07A: a neutral
tone under an orange key needs a cool albedo to come back neutral, and a luminance-only
solve would leave the road orange (measured #4A3823 against #46423C, R-B +39 vs +10).

usage:
  python3 evidence/solve_materials.py --img out/f164_raw.png --shot 0 [--write]
"""
import argparse, re, sys
import numpy as np
from PIL import Image

sys.path.insert(0, "evidence")
from solve_grade import pre_hex, srgb_to_lin, lin_to_srgb  # noqa: E402

# material -> (palette target as it must appear in the finished 720x1280 master,
#               world sample point on the surface, shot index)
SOLVE = [
    ("a_asphalt",  "#46423C", (-0.65, 0.004, -81.0), 0),
    ("a_pave",     "#9C8B74", (-4.95, 0.165, -74.6), 0),
    ("a_kerb",     "#B3A18A", (-3.95, 0.090, -76.5), 0),
    ("a_stucco",   "#DFC29B", (-6.55, 2.60, -86.0), 0),
    ("a_stucco2",  "#8C6A4E", (6.55, 2.60, -78.0), 0),
    ("a_foliage",  "#4E6A33", (-4.20, 4.40, -83.0), 0),
    ("a_line",     "#D8C6A4", (0.00, 0.012, -79.0), 0),
    ("a_paint_c",  "#7C3024", (-2.30, 1.05, -75.80), 1),
    ("a_paint_c",  "#7C3024", (-2.30, 1.05, -75.80), 1),
]

SHOT_CAM = {
    0: ((-3.25, 1.60, -70.60), (-3.05, 1.16, -88.00), 24),
    1: ((-1.30, 1.45, -71.60), (-3.05, 1.22, -77.30), 35),
    2: ((-3.00, 1.65, -86.40), (-2.85, 1.02, -70.00), 24),
}
W, H = 540, 960


def basis(shot_idx):
    cam = np.array(SHOT_CAM[shot_idx][0], float)
    f = np.array(SHOT_CAM[shot_idx][1], float) - cam
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    fl = (H * 0.5) / np.tan(np.arctan(12.0 / SHOT_CAM[shot_idx][2]))
    return cam, f, r, u, fl


def project(shot_idx, p):
    cam, f, r, u, fl = basis(shot_idx)
    d = np.array(p, float) - cam
    z = d @ f
    if z <= 0.1:
        return None
    return (W * 0.5 + fl * (d @ r) / z, H * 0.5 - fl * (d @ u) / z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--img", required=True)
    ap.add_argument("--shot", type=int, default=0)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    img = np.asarray(Image.open(a.img).convert("RGB")).astype(float)

    src = open("set.forma").read()
    changes = []
    print(f"{a.img}  (raw, pre-grade)")
    print("  material      target  pre-tgt    measured   ->    new albedo (forma sRGB)")
    for name, target, world, shot in SOLVE:
        if shot != a.shot:
            continue
        sx = project(a.shot, world)
        if sx is None or not (0 <= sx[0] < W and 0 <= sx[1] < H):
            print(f"  {name:12s} OFF FRAME at {world}")
            continue
        x, y = int(sx[0]), int(sx[1])
        c = img[y - 3:y + 4, x - 3:x + 4].reshape(-1, 3).mean(0)
        meas_lin = srgb_to_lin(c)
        tgt_hex = pre_hex(target)
        tgt_lin = srgb_to_lin(np.array([int(tgt_hex[i:i + 2], 16) for i in (1, 3, 5)], float))
        m = re.search(rf"^{name}\s*=\s*\(([\d.]+),\s*([\d.]+),\s*([\d.]+)\)", src, re.M)
        if not m:
            print(f"  {name:12s} NOT IN set.forma")
            continue
        old = np.array([float(m.group(i)) for i in (1, 2, 3)])
        old_lin = srgb_to_lin(old * 255.0)
        ratio = tgt_lin / np.maximum(meas_lin, 1e-4)
        new_lin = np.clip(old_lin * ratio, 1e-4, 1.0)
        new = lin_to_srgb(new_lin)
        tup = "(" + ", ".join(f"{v:.3f}" for v in new) + ")"
        changes.append((name, tup))
        print(f"  {name:12s} {target}  {tgt_hex}  #{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}"
              f"  ({x},{y})  ->  {tup}   ratio {ratio.round(2).tolist()}")
    if a.write and changes:
        for name, tup in changes:
            src = re.sub(rf"^{name}\s*=\s*\([\d.]+,\s*[\d.]+,\s*[\d.]+\)", f"{name} = {tup}", src, flags=re.M)
        open("set.forma", "w").write(src)
        print(f"\nwrote {len(changes)} albedos into set.forma")


if __name__ == "__main__":
    main()
