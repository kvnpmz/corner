"""Close render of the draped hand with the real pipeline at a custom camera."""
import sys, os
sys.path.insert(0, 'src')
import numpy as np, cv2 as cv
import deck
f = int(sys.argv[2]) if len(sys.argv) > 2 else 37
orig = deck.camera
def cam(t):
    e, a, fov = orig(t)[:3]
    return (np.array([-0.06, 0.40, 1.00]), np.array([-0.13, 0.09, 0.10]), 26.0)
deck.camera = cam
import render
frame = render.build(int(os.getenv('W', '720')))
im = frame(f)
cv.imwrite(sys.argv[1], im[:, :, ::-1])
