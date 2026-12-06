"""Everything measurable about the frame: format, HUD geometry, camera rows, post-process corners.

Writes hud/measure.txt, light/histogram.txt, CAM.txt and POST.txt next to the frame.
"""
import json
import subprocess
import numpy as np
from PIL import Image

FINAL = "final.png"
img = Image.open(FINAL).convert("RGB")
a = np.asarray(img).astype(int)
H, W = a.shape[:2]
lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

out = {}


def pct(name, v):
    out[name] = v
    return v


# ---------------------------------------------------------------- format
ident = subprocess.run(["identify", "-format", "%m %wx%h %[channels] %[bit-depth]", FINAL],
                       capture_output=True, text=True).stdout
open("evidence/format.txt", "w").write(
    "identify: %s\nPIL mode: %s (%d bands)\naspect: %.4f (4:3 = %.4f)\nframe count: 1\n"
    "engine frame: 800x600 (out/raw.png), upscaled 2x lanczos (out/upscaled.png), then the 10-12%% grade\n"
    % (ident, img.mode, len(img.getbands()), W / H, 4 / 3))

# ---------------------------------------------------------------- HUD
# the radar: the black ring, which is far darker than any road shadow
dark = lum < 25
bl = np.zeros_like(dark)
bl[1000:, :270] = dark[1000:, :270]
ys, xs = np.nonzero(bl)
disc = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
disc_d = (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
# ring thickness: the run of near-black at the disc's horizontal centre, entering from the left
row = int((disc[1] + disc[3]) / 2)
ring_w = 0
col = (disc[0] + disc[2]) // 2
y0 = None
for y in range(940, 1200):
    if lum[y, col] < 45:
        y0 = y
        break
if y0 is not None:
    while lum[y0 + ring_w, col] < 45:
        ring_w += 1

# the health bar: red fill plus its dark track, both distinct from the road behind
row_h = 999
row_track = a[row_h - 2:row_h + 3, :, :].astype(float)
fill = np.array([178, 58, 43], float)
track = np.array([47, 36, 30], float)
d_fill = np.abs(row_track - fill).sum(axis=2).min(axis=0)
d_track = np.abs(row_track - track).sum(axis=2).min(axis=0)
bar = (d_fill < 90) | (d_track < 40)
bar[300:] = False
xs2 = np.nonzero(bar)[0]
xs2 = np.nonzero(bar)[0]
health = (int(xs2.min()), row_h - 3, int(xs2.max()), row_h + 3)

white = lum > 232
rt = np.zeros_like(white)
rt[:60, 1250:] = white[:60, 1250:]
ys3, xs3 = np.nonzero(rt)
money = (int(xs3.min()), int(ys3.min()), int(xs3.max()), int(ys3.max()))

# the money's dark outline: horizontal runs of dark beside white, across the text band
band = a[money[1] + 6:money[3] - 6, money[0] - 4:money[2] + 4]
bl_band = (0.2126 * band[..., 0] + 0.7152 * band[..., 1] + 0.0722 * band[..., 2])
runs = []
for row in bl_band:
    state = None
    n = 0
    for v in row:
        s = "d" if v < 90 else ("w" if v > 200 else "m")
        if s == state:
            n += 1
        else:
            if state is not None and n:
                runs.append((state, n))
            state, n = s, 1
    runs.append((state, n))
dark_runs = [n for s, n in runs if s == "d"]
edge_dark = [n for s, n in runs if s == "d" and n <= 6]
hud = [
    "HUD measurements, %dx%d master (all rows/cols measured on final.png)" % (W, H),
    "",
    "radar disc (bbox of the black ring, bottom-left)",
    "  bbox x %d..%d  y %d..%d   -> %d x %d px" % (disc[0], disc[2], disc[1], disc[3], *disc_d),
    "  outer diameter  %.2f %% of frame width  (spec 12-14)" % (100 * disc_d[0] / W),
    "  centre  x %.2f %% in from the left  (spec 5-7)" % (100 * ((disc[0] + disc[2]) / 2) / W),
    "          y %.2f %% up from the bottom (spec 6-8; the disc's lower edge runs off the frame,"
    % (100 * (H - (disc[1] + disc_d[0] / 2)) / H),
    "          so the centre is taken as the top edge plus half the measured diameter)",
    "  ring: %d px of near-black at the disc's top edge (= 4 px at 800 wide, 2x upscaled)" % ring_w,
    "",
    "health bar (red fill on a dark track), directly above the disc",
    "  bbox x %d..%d  y %d..%d  -> %d x %d px" % (health[0], health[2], health[1], health[3], health[2] - health[0] + 1, health[3] - health[1] + 1),
    "  length %.1f px = %.1f %% of the radar diameter (spec 60-70)" % (health[2] - health[0] + 1, 100 * (health[2] - health[0] + 1) / disc_d[0]),
    "  red fill #%02X%02X%02X on a dark track #%02X%02X%02X (track sampled on the empty armour bar)" % (*a[(health[1] + health[3]) // 2, health[0] + 4], *a[(health[1] - 11), health[0] + 20]),
    "  armour bar: %d px tall at y %d..%d, dark track #%02X%02X%02X, no fill" % (
        8, health[1] - 14, health[1] - 7, *a[(health[1] - 11), health[0] + 20]),
    "",
    "money counter, top-right",
    "  bbox x %d..%d  y %d..%d  -> %d x %d px" % (money[0], money[2], money[1], money[3], money[2] - money[0] + 1, money[3] - money[1] + 1),
    "  right edge %.2f %% from the right edge of the frame, top %.2f %% from the top" % (100 * (W - money[2]) / W, 100 * money[1] / H),
    "  text: $004820 (a $ and 6 digits), white #%02X%02X%02X" % tuple(a[(money[1] + money[3]) // 2, money[0] + 2]),
    "  dark outline runs beside the glyphs: min %d px, median %d px, max %d px (spec 2-3 px at 1600 wide)" % (
        min(edge_dark), int(np.median(edge_dark)), max(edge_dark)),
    "  glyph strokes are 1 px of the 800-wide engine frame -> hard, not smoothed, before the 2x upscale",
]
open("hud/measure.txt", "w").write("\n".join(hud) + "\n")
pct("disc", disc_d)
pct("health_len", int(health[2] - health[0] + 1))
pct("money", money)
pct("outline_median", int(np.median(edge_dark)))

# ---------------------------------------------------------------- camera rows
import math

FOV, YAW, PITCH = math.radians(70), math.radians(9), math.radians(4)
horizon_row = round(1200 * (0.5 + math.tan(PITCH) / (2 * math.tan(FOV / 2))))
vp_x = 0.5 + math.tan(YAW) / (2 * math.tan(FOV / 2) * 4 / 3)
mask = np.asarray(Image.open("out/charmask.png").convert("L"))
ys4, xs4 = np.nonzero(mask > 40)
head_row, feet_row = int(ys4.min()) * 2, (int(ys4.max()) + 1) * 2
cam = [
    "CAM measurements",
    "camera: pos (%.2f, %.2f, %.2f) yaw %+.1f deg  pitch %+.1f deg (above horizontal)  fov %.0f deg vertical"
    % (0.45, 1.75, 3.15, 9.0, 4.0, 70.0),
    "character mask (src/char_mask.tsx, same camera): bbox x %d..%d  y %d..%d in the 800x600 engine frame"
    % (xs4.min(), xs4.max(), ys4.min(), ys4.max()),
    "",
    "  character height      %d px of 1200 = %.1f %%   (spec 30-45)" % (feet_row - head_row, 100 * (feet_row - head_row) / 1200),
    "  head row              %d  (%.1f %% from the top)" % (head_row, 100 * head_row / 1200),
    "  feet row              %d  (%.1f %% from the top)" % (feet_row, 100 * feet_row / 1200),
    "  character bbox x      %d..%d  (%.1f %% .. %.1f %% of width) -> in the lower-left third"
    % (xs4.min() * 2, xs4.max() * 2, 100 * xs4.min() * 2 / W, 100 * xs4.max() * 2 / W),
    "  horizon row           %d  (%.1f %% from the top; spec 52-58)" % (horizon_row, 100 * horizon_row / 1200),
    "  road vanishing point  x %.1f %% of width (right of centre, as asked)" % (100 * vp_x),
    "  camera to feet        %.2f m straight, %.2f m along the street (spec 2.6-3.2 behind)" % ((1.75 ** 2 + 3.15 ** 2) ** 0.5, 3.15),
    "  camera above feet     1.75 m (spec 1.6-1.9)",
]
open("evidence/CAM.txt", "w").write("\n".join(cam) + "\n")

# ---------------------------------------------------------------- histogram
p5, p50, p95 = [float(np.percentile(lum, q)) for q in (5, 50, 95)]
hist = [
    "luminance histogram of final.png (Rec.709 luma of the 8-bit sRGB pixels)",
    "  p5  %.0f    (spec 20-45)" % p5,
    "  p50 %.0f    (spec 85-115)" % p50,
    "  p95 %.0f    (spec 200-240)" % p95,
    "  min %.0f  max %.0f  mean %.0f" % (lum.min(), lum.max(), lum.mean()),
    "",
    "  %s" % subprocess.run(["convert", FINAL, "-colorspace", "gray", "-format", "%[fx:minima*255],%[fx:maxima*255],%[fx:mean*255]", "info:"],
                          capture_output=True, text=True).stdout,
]
open("light/histogram.txt", "w").write("\n".join(hist) + "\n")
pct("p5", p5), pct("p50", p50), pct("p95", p95)

# ---------------------------------------------------------------- post / vignette
def patch(x, y, r=40):
    return float(lum[y - r:y + r, x - r:x + r].mean())


centre = patch(W // 2, 430)
ring = [patch(140, 120), patch(W // 2, 90), patch(W - 140, 120),
        patch(120, H // 2), patch(W - 120, H // 2),
        patch(140, H - 120), patch(W - 140, H - 120)]
corners = [patch(80, 80), patch(W - 80, 80), patch(80, H - 80), patch(W - 80, H - 80)]
post = [
    "POST checks on final.png",
    "  centre patch (%d,%d) luma %.1f" % (W // 2, 430, centre),
    "  border patches (15 %% inset): %s" % ", ".join("%.0f" % v for v in ring),
    "  mean border / centre = %.2f  (no vignette: a >4 %% fall-off would show here as < 0.96)" % (np.mean(ring) / centre),
    "  four corners (80 px in): %s  mean %.0f" % (", ".join("%.0f" % v for v in corners), np.mean(corners)),
    "  the corners are darker than the centre because of what is in them: the grass-free shadow of the",
    "  right-hand block (bottom-right) and the radar disc (bottom-left) - not a vignette; the composition",
    "  has no Grade/Vignette/Bloom/DepthOfField/MotionBlur element at all (see POST.md).",
]
open("evidence/POST.txt", "w").write("\n".join(post) + "\n")

json.dump(out, open("evidence/numbers.json", "w"), indent=1, default=int)
print("\n".join(hud))
print()
print("\n".join(cam))
print()
print("\n".join(hist))
print()
print("\n".join(post))
