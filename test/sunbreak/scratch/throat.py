import sys; sys.path.insert(0, 'src')
import numpy as np, cv2 as cv
import body as bodymod, wardrobe as wardmod
B = bodymod.Body(); W = wardmod.Wardrobe(B)
Fh = W.parts[wardmod.HEAD]
vi = np.unique(Fh)
names = B.names
idx = B.index
print([n for n in names if 'neck' in n or n in ('head','jaw')])
hw = np.zeros(len(B.rest))
for n in names:
    if n == 'head' or n.startswith('jaw') or 'eye' in n or 'tongue' in n or 'levator' in n or 'oris' in n or 'temporalis' in n or 'risorius' in n or 'special' in n or 'ear' in n or 'orbicularis' in n:
        hw += B.W[:, idx[n]]
print('head-ish weight range on head verts', hw[vi].min(), hw[vi].max())
p = B.unscaled[vi] * 1000
# side view image: z horizontal, y vertical
img = np.full((500, 500, 3), 255, np.uint8)
for (x, y, z), h in zip(p, hw[vi]):
    if abs(x) > 25: continue
    u = int(250 + z * 2); v = int(150 - y * 2)
    if 0 <= u < 500 and 0 <= v < 500:
        img[v, u] = (int(255 * h), 0, int(255 * (1 - h)))
for yy in range(-160, 60, 20):
    cv.putText(img, str(yy), (5, int(150 - yy * 2)), 0, 0.35, (0, 0, 0), 1)
for zz in range(-100, 120, 20):
    cv.putText(img, str(zz), (int(250 + zz * 2), 495), 0, 0.3, (0, 0, 0), 1)
cv.imwrite('scratch/throat.png', img)
