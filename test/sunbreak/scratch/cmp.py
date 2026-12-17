"""Side-by-side: Afterrain baseline vs current sunbreak stills."""
import sys, subprocess, os
import cv2 as cv, numpy as np
root = os.path.join(os.path.dirname(__file__), '..')
frames = [int(a) for a in sys.argv[2:]] or [37, 98]
close = os.getenv('CLOSE')
env = dict(os.environ)
subprocess.run(['sh', 'run', '720'] + [str(f) for f in frames], cwd=root, check=True, env=env, stdout=subprocess.DEVNULL)
tiles = []
for f in frames:
    base = cv.imread(f"{root}/study/afterrain_base/{'close' if close else 'deck'}/0_{f}.png")
    new = cv.imread(f"{root}/proof/{'c' if close else ''}0_{f}.png")
    tiles += [base, new]
s = np.hstack(tiles)
scale = float(os.getenv('SCALE', 0.5))
s = cv.resize(s, (int(s.shape[1]*scale), int(s.shape[0]*scale)), interpolation=cv.INTER_AREA)
cv.imwrite(sys.argv[1], s)
