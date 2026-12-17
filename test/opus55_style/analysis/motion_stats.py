"""Per-clip motion fingerprint: cuts, camera motion (similarity fit on tracked
features), residual subject motion, and per-shot camera trajectories.

usage: python motion_stats.py VIDEO [VIDEO ...]
"""
import sys
import json
import cv2
import numpy as np


def analyse(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    prev = None
    rows = []
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(frame, (360, 640)), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            diff = float(np.mean(cv2.absdiff(g, prev)))
            pts = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8)
            dx = dy = rot = 0.0
            scale = 1.0
            resid = 0.0
            n = 0
            if pts is not None and len(pts) > 20:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None)
                good0 = pts[st[:, 0] == 1]
                good1 = nxt[st[:, 0] == 1]
                n = len(good0)
                if n > 20:
                    M, inl = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC,
                                                         ransacReprojThreshold=1.5)
                    if M is not None:
                        scale = float(np.hypot(M[0, 0], M[1, 0]))
                        rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                        dx, dy = float(M[0, 2]), float(M[1, 2])
                        pred = cv2.transform(good0.reshape(-1, 1, 2), M).reshape(-1, 2)
                        err = np.linalg.norm(pred - good1.reshape(-1, 2), axis=1)
                        resid = float(np.percentile(err, 90))
            rows.append(dict(i=i, t=i / fps, diff=diff, dx=dx, dy=dy, scale=scale,
                             rot=rot, resid90=resid, n=n))
        prev = g
        i += 1
    cap.release()
    # cuts: diff spike relative to local median
    diffs = np.array([r["diff"] for r in rows])
    med = np.median(diffs) if len(diffs) else 0
    cuts = [r["t"] for r in rows if r["diff"] > max(12.0, 6 * med)]
    return fps, rows, cuts


def summarise(path):
    fps, rows, cuts = analyse(path)
    cut_set = set(round(c, 3) for c in cuts)
    keep = [r for r in rows if round(r["t"], 3) not in cut_set]
    # scale to 720-wide pixels (analysis at 360 wide)
    dxs = np.array([r["dx"] * 2 for r in keep])
    dys = np.array([r["dy"] * 2 for r in keep])
    sc = np.array([r["scale"] for r in keep])
    rs = np.array([r["resid90"] * 2 for r in keep])
    out = {
        "file": path.split("/")[-1],
        "fps": fps,
        "frames": len(rows) + 1,
        "cuts_s": [round(c, 2) for c in cuts],
        "shot_count": len(cuts) + 1,
        "mean_shot_len_s": round((len(rows) + 1) / fps / (len(cuts) + 1), 2),
        "cam_pan_px_per_frame_median": round(float(np.median(np.hypot(dxs, dys))), 3),
        "cam_pan_px_per_frame_p90": round(float(np.percentile(np.hypot(dxs, dys), 90)), 3),
        "cam_zoom_pct_per_s_median": round(float(np.median((sc - 1) * 100 * fps)), 3),
        "subject_resid_px_p90_median": round(float(np.median(rs)), 3),
        "mean_frame_diff": round(float(np.mean([r["diff"] for r in keep])), 3),
    }
    # per-shot trajectory (cumulative)
    bounds = [0.0] + cuts + [1e9]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        seg = [r for r in keep if a <= r["t"] < b]
        if len(seg) < 3:
            continue
        cx = float(np.sum([r["dx"] * 2 for r in seg]))
        cy = float(np.sum([r["dy"] * 2 for r in seg]))
        cz = float(np.prod([r["scale"] for r in seg]))
        jitter = float(np.std(np.diff([r["dx"] * 2 for r in seg]))) if len(seg) > 3 else 0
        shots.append(dict(start=round(a, 2), dur=round(seg[-1]["t"] - seg[0]["t"], 2),
                          total_dx_px=round(cx, 1), total_dy_px=round(cy, 1),
                          total_zoom=round(cz, 4), dx_jitter=round(jitter, 3),
                          resid_med=round(float(np.median([r["resid90"] * 2 for r in seg])), 2)))
    out["shots"] = shots
    return out


if __name__ == "__main__":
    res = [summarise(p) for p in sys.argv[1:]]
    print(json.dumps(res, indent=1))
