"""Where does a shot move?  Stabilises each frame to the first (similarity fit),
then accumulates per-pixel temporal std of luma.  Writes a heatmap overlay.
usage: python motion_heatmap.py VIDEO OUT.jpg [start_s] [end_s]
"""
import sys
import cv2
import numpy as np

path, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
cap = cv2.VideoCapture(path)
fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    t = i / fps
    i += 1
    if t < t0 or t > t1:
        continue
    frames.append(f)
ref = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
H, W = ref.shape
pts0 = cv2.goodFeaturesToTrack(ref, 800, 0.01, 6)
acc = []
prev = ref
cum = np.eye(3)
for f in frames:
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    p = cv2.goodFeaturesToTrack(prev, 800, 0.01, 6)
    n, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None)
    M, _ = cv2.estimateAffinePartial2D(p[st[:, 0] == 1], n[st[:, 0] == 1], method=cv2.RANSAC)
    M3 = np.vstack([M, [0, 0, 1]]) if M is not None else np.eye(3)
    cum = M3 @ cum
    inv = np.linalg.inv(cum)[:2]
    stab = cv2.warpAffine(g, inv, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    acc.append(stab.astype(np.float32))
    prev = g
acc = np.stack(acc)
# high-pass in time: subtract slow mean (removes residual drift)
k = 9
pad = np.pad(acc, ((k, k), (0, 0), (0, 0)), mode="edge")
cs = np.cumsum(pad, axis=0)
slow = (cs[2 * k:] - cs[:-2 * k]) / (2 * k)
slow = slow[: len(acc)]
fast = acc - slow
std = fast.std(axis=0)
std = cv2.GaussianBlur(std, (0, 0), 3)
v = np.clip(std / max(np.percentile(std, 99.5), 1e-3), 0, 1)
heat = cv2.applyColorMap((v * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
base = cv2.cvtColor(cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
mix = cv2.addWeighted(base, 0.45, heat, 0.75, 0)
cv2.imwrite(out, np.hstack([frames[0], mix]))
print("p50/p90/p99 std", np.percentile(std, [50, 90, 99]).round(2))
