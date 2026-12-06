import sys
import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
y = int(sys.argv[2])
step = int(sys.argv[3]) if len(sys.argv) > 3 else 40
for x in range(step, img.shape[1] - step, step):
    c = img[y - 3:y + 3, x - 3:x + 3].reshape(-1, 3).mean(axis=0)
    print("x=%4d  #%02X%02X%02X  luma %3d" % (x, int(c[0]), int(c[1]), int(c[2]), int(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])))
