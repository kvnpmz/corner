"""Landmarks that fit the afterrain portrait (oil.png, top-left 627 x 627) onto the new head.

Each pair is (portrait px, head px). Head px are front-orthographic positions on the rest head,
in the portrait's own frame: eye centres at (240, 230) and (408, 230), so x = (X - 324) / s and
y = ye - (Y - 230) / s in MakeHuman decimetres, with s = 168 / eye distance. They were read
from zoomed, gridded crops of both (scratch/ar/front_ar.py). A thin-plate spline through them
maps any front-facing point of the head to the painting.
"""
import numpy as np
from scipy.interpolate import RBFInterpolator

PAIRS = [
    # eyes: outer corner, inner corner, upper lid, lower lid
    ((193, 237), (200, 237.5)), ((279, 240), (268, 238)), ((240, 222), (240, 226)), ((240, 244), (240, 250)),
    ((369, 237.5), (379, 237.5)), ((444, 235), (450, 235)), ((408, 222), (410, 225)), ((408, 243), (410, 250)),
    # brows
    ((296, 203), (292, 206)), ((235, 192), (235, 196)), ((166, 208), (172, 210)),
    ((352, 202), (357, 206)), ((410, 192), (412, 196)), ((474, 200), (472, 208)),
    # nose: bridge, tip, alae, subnasale
    ((324, 236), (324, 238)), ((326, 343), (325, 357)), ((279, 340), (282, 350)), ((374, 340), (365, 350)),
    ((326, 360), (325, 372)),
    # mouth: corners, centre, upper lip top, lower lip bottom
    ((250, 416), (252, 425)), ((402, 416), (397, 425)), ((326, 415), (325, 422)), ((326, 394), (325, 405)),
    ((326, 438), (325, 450)),
    # chin
    ((325, 552), (325, 538)), ((275, 545), (280, 530)), ((375, 545), (370, 530)),
    # face outline
    ((150, 255), (143, 255)), ((497, 255), (491, 255)), ((152, 350), (150, 350)), ((497, 350), (481, 350)),
    ((160, 450), (164, 450)), ((490, 450), (481, 450)), ((188, 500), (181, 500)), ((466, 500), (456, 500)),
    # ears
    ((122, 312), (118, 300)), ((528, 312), (525, 300)),
    # hairline and hair mass
    ((325, 85), (325, 82)), ((220, 105), (220, 100)), ((430, 100), (430, 98)), ((172, 150), (165, 160)),
    ((475, 145), (485, 160)), ((50, 200), (35, 200)), ((590, 200), (605, 200)), ((325, 0), (325, -60)),
    ((120, 40), (110, -10)), ((530, 40), (540, -10)),
    # far anchors keep the spline calm outside the face
    ((-200, 700), (-200, 700)), ((830, 700), (830, 700)), ((-200, -300), (-200, -400)), ((830, -300), (830, -400)),
]

EYE_L = (240.0, 230.0)
EYE_R = (408.0, 230.0)


class PortraitMap:
    """Head (x, y) in MakeHuman dm -> portrait pixel (u, v)."""

    def __init__(self, eye_l, eye_r, smoothing=2.0):
        self.s = 168.0 / (eye_l[0] - eye_r[0])
        self.ye = float(eye_l[1])
        P = np.array([p for p, _ in PAIRS], float)
        H = np.array([h for _, h in PAIRS], float)
        self.rbf = RBFInterpolator(H, P, kernel="thin_plate_spline", smoothing=smoothing)

    def head_px(self, x, y):
        return np.stack([324 + np.asarray(x) * self.s, 230 - (np.asarray(y) - self.ye) * self.s], -1)

    def __call__(self, x, y):
        q = self.head_px(x, y)
        shp = q.shape[:-1]
        return self.rbf(q.reshape(-1, 2)).reshape(*shp, 2)
