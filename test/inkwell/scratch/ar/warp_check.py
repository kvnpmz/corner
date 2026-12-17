import sys
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2
import ar_landmarks as L
f = np.load('build/ar/char/fields.npz')
pm = L.PortraitMap(f['eye_l'], f['eye_r'])
por = cv2.imread('scratch/ar/portrait.png').astype(np.float32)
our = cv2.imread('scratch/ar/front_ar_clean.png')     # 2x portrait px
H = our.shape[0]
Y, X = np.mgrid[0:H, 0:H].astype(np.float32) / 2.0
x = (X - 324) / pm.s; y = pm.ye - (Y - 230) / pm.s
uv = pm(x, y).astype(np.float32)
warp = cv2.remap(por, uv[..., 0], uv[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(40, 40, 40))
edges = cv2.Canny(cv2.cvtColor(our, cv2.COLOR_BGR2GRAY), 40, 100)
chk = warp.copy(); chk[edges > 0] = (0, 255, 0)
out = np.concatenate([cv2.resize(warp, (627, 627)), cv2.resize(chk, (627, 627)), cv2.resize(((warp * 0.5 + our * 0.5)).astype(np.uint8), (627, 627))], 1)
cv2.imwrite('scratch/ar/warp_check.png', out)
cv2.imwrite('scratch/ar/warp_check_eyes.png', np.concatenate([chk[360:620, 300:1000], (warp * 0.5 + our * 0.5)[360:620, 300:1000]], 0))
cv2.imwrite('scratch/ar/warp_check_mouth.png', np.concatenate([chk[640:1120, 400:900], (warp * 0.5 + our * 0.5)[640:1120, 400:900]], 1))
