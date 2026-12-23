"""Advisory screen-space motion. No rig/channel assumptions or acceptance thresholds."""
from contextlib import closing

from .errors import FailError


def _frames(path, count):
    import cv2
    cv2.setNumThreads(1)
    stream = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    try:
        for i in range(count):
            ok, image = stream.read()
            if not ok:
                raise FailError(f'cannot decode frame {i} of {path}')
            height, width = image.shape[:2]
            grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            yield cv2.resize(grey, (270, round(height*270/width)), interpolation=cv2.INTER_AREA)
    finally:
        stream.release()


def _shot(frames, name, first, end, fps):
    """Measure reversals at fixed image locations. Reset velocity at every cut."""
    import cv2
    import numpy as np
    prev = next(frames)
    y, x = np.mgrid[8:prev.shape[0]:16, 8:prev.shape[1]:16]
    grid = np.column_stack((x.ravel(), y.ravel())).astype('f')
    if not grid.size:
        raise FailError('frame too short for motion analysis')
    recent, speeds = [], []
    window = max(3, round(fps/2))
    peak, frame, location = 0, first, None
    last = np.zeros_like(grid)
    for f in range(first+1, end):
        image = next(frames)
        dest, status, error = cv2.calcOpticalFlowPyrLK(
            prev, image, grid, None, winSize=(15, 15), maxLevel=1, minEigThreshold=.001)
        velocity = (dest-grid)*(720/270)
        velocity[(status[:,0] == 0) | (error[:,0] > 20)] = 0
        speed = np.linalg.norm(velocity, axis=1)
        prior = np.linalg.norm(last, axis=1)
        speeds.append(float(np.percentile(speed, 90)))
        # Require a substantial change of direction and displacement on both sides.
        flips = ((velocity*last).sum(axis=1) < -.6*speed*prior) & (np.minimum(speed, prior) >= 2)
        recent.append(flips)
        if len(recent) > window:
            recent.pop(0)
        counts = np.sum(recent, axis=0)
        # A single flickering edge or lost track must not stand for a figure.
        score = int(np.percentile(counts, 95, method='lower'))
        if score > peak:
            point = int(counts.argmax())
            peak, frame = score, f-1
            location = (grid[point]*720/270).round().astype(int).tolist()
        prev, last = image, velocity
    return dict(shot=name, start=first, end=end, mean_p90_px=round(sum(speeds)/max(1,len(speeds)), 2),
                peak_reversals=peak, window_frames=window, peak_frame=frame, xy=location,
                inspect=peak >= max(4, round(.4*window)))


def scan(path, shots, first, end, fps=30):
    """Decode a clip starting at absolute frame first. Shot bounds are also absolute."""
    if type(fps) not in (int, float) or not 1 <= fps <= 240:
        raise FailError('invalid shot clock for motion analysis')
    results = []
    with closing(_frames(path, end-first)) as frames:
        for shot in shots:
            a, b = max(first, shot['start']), min(end, shot['end'])
            if a < b:
                results.append(_shot(frames, shot['id'], a, b, fps))
    return results


def describe(row):
    return (f"{row['shot']} • mean p90 {row['mean_p90_px']} px/frame • "
            f"p95 {row['peak_reversals']} reversals/{row['window_frames']}f near {row['peak_frame']}"
            + (f" at {row['xy']} • inspect" if row['inspect'] else ''))
