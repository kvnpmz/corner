"""Painted images used by the set: prints, a picture, the clock, the radio grille and the street outside."""
from pathlib import Path

import cv2
import numpy as np

import noise as N

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "tex"


def save(name, rgb):
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / name), np.uint8(np.clip(rgb, 0, 1)[..., ::-1] * 255 + 0.5))


def grid(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return yy / h, xx / w


def newspaper():
    h, w = 512, 384
    img = np.ones((h, w, 3), np.float32) * np.array([0.84, 0.81, 0.73])
    rng = np.random.default_rng(4)
    cv2.rectangle(img, (18, 16), (w - 18, 58), (0.16, 0.15, 0.14), -1)
    cv2.rectangle(img, (18, 74), (w // 2 - 6, 200), (0.42, 0.40, 0.37), -1)
    cv2.rectangle(img, (30, 90), (w // 2 - 20, 180), (0.30, 0.29, 0.27), -1)
    cols = [(18, w // 2 - 6, 210), (w // 2 + 6, w - 18, 74), (18, w // 2 - 6, 74)]
    for x0, x1, y0 in cols[:2]:
        y = y0
        while y < h - 20:
            ln = rng.integers(int((x1 - x0) * 0.6), x1 - x0)
            cv2.line(img, (x0, y), (x0 + ln, y), (0.35, 0.34, 0.32), 2)
            y += 9 if rng.random() > 0.1 else 18
    cv2.line(img, (w // 2, 70), (w // 2, h - 20), (0.5, 0.48, 0.45), 1)
    yy, xx = grid(h, w)
    img *= (0.94 + 0.08 * N.fbm2(xx * 6, yy * 8, 3, seed=2))[..., None]
    save("newspaper.png", img)


def picture():
    h, w = 256, 320
    yy, xx = grid(h, w)
    sky = np.array([0.80, 0.70, 0.52]) * (1 - yy[..., None]) + np.array([0.55, 0.62, 0.66]) * yy[..., None]
    img = sky.copy()
    hill = 0.55 + 0.08 * np.sin(xx * 7 + 1) + 0.05 * np.sin(xx * 17)
    img = np.where((yy > hill)[..., None], np.array([0.30, 0.38, 0.22]) * (0.85 + 0.2 * (1 - yy))[..., None], img)
    sea = yy > 0.74
    img = np.where(sea[..., None], np.array([0.25, 0.38, 0.45]) * (0.9 + 0.1 * np.sin(yy * 120))[..., None], img)
    cv2.circle(img, (int(w * 0.72), int(h * 0.30)), 18, (0.95, 0.85, 0.6), -1)
    pts = np.array([[int(w * 0.30), int(h * 0.76)], [int(w * 0.40), int(h * 0.76)], [int(w * 0.35), int(h * 0.55)]])
    cv2.fillPoly(img, [pts], (0.92, 0.88, 0.80))
    img *= (0.9 + 0.15 * N.fbm2(xx * 20, yy * 20, 3, seed=9))[..., None]
    save("picture.png", img)


def calendar():
    h, w = 384, 256
    img = np.ones((h, w, 3), np.float32) * np.array([0.88, 0.86, 0.80])
    cv2.rectangle(img, (0, 0), (w, 150), (0.50, 0.58, 0.62), -1)
    cv2.rectangle(img, (20, 30), (w - 20, 140), (0.62, 0.48, 0.32), -1)
    cv2.rectangle(img, (0, 155), (w, 185), (0.62, 0.16, 0.14), -1)
    for r in range(5):
        for c in range(7):
            x = 16 + c * 33
            y = 205 + r * 34
            col = (0.62, 0.16, 0.14) if c == 6 else (0.25, 0.24, 0.22)
            cv2.rectangle(img, (x, y), (x + 14, y + 12), col, -1)
    save("calendar.png", img)


def clock():
    s = 256
    img = np.ones((s, s, 3), np.float32) * np.array([0.90, 0.86, 0.76])
    c = s // 2
    for i in range(12):
        a = i * np.pi / 6
        r0, r1 = (s * 0.36, s * 0.45) if i % 3 == 0 else (s * 0.40, s * 0.45)
        p0 = (int(c + r0 * np.sin(a)), int(c - r0 * np.cos(a)))
        p1 = (int(c + r1 * np.sin(a)), int(c - r1 * np.cos(a)))
        cv2.line(img, p0, p1, (0.15, 0.13, 0.12), 5 if i % 3 == 0 else 3)
    for a, r, t in ((np.radians(155), s * 0.25, 7), (np.radians(60), s * 0.36, 4)):
        cv2.line(img, (c, c), (int(c + r * np.sin(a)), int(c - r * np.cos(a))), (0.12, 0.10, 0.10), t)
    cv2.circle(img, (c, c), 8, (0.3, 0.1, 0.08), -1)
    save("clock.png", img)


def grille():
    h, w = 128, 192
    yy, xx = grid(h, w)
    weave = 0.5 + 0.25 * np.sin(xx * w * 1.6) * np.sin(yy * h * 1.6)
    img = np.array([0.62, 0.50, 0.34]) * (0.8 + 0.3 * weave)[..., None]
    for x in range(12, w, 22):
        cv2.rectangle(img, (x, 6), (x + 6, h - 6), (0.30, 0.18, 0.09), -1)
    save("grille.png", img)


def street():
    """The view outside: houses across the street in low sun, pale sky, a plane tree."""
    h, w = 900, 1100
    yy, xx = grid(h, w)
    sky = (np.array([0.98, 0.86, 0.62]) * (yy[..., None] * 1.6).clip(0, 1)
           + np.array([0.62, 0.74, 0.86]) * (1 - (yy[..., None] * 1.6).clip(0, 1)))
    img = sky.copy()
    rng = np.random.default_rng(7)
    x = 0
    roof = []
    while x < w:
        bw = int(rng.integers(160, 280))
        top = int(h * rng.uniform(0.22, 0.38))
        col = np.array([[0.78, 0.52, 0.34], [0.86, 0.72, 0.52], [0.70, 0.42, 0.30], [0.82, 0.66, 0.50]][rng.integers(4)])
        lit = col * 1.08
        cv2.rectangle(img, (x, top), (x + bw, h), tuple(float(c) for c in lit), -1)
        cv2.rectangle(img, (x, top - 18), (x + bw, top), tuple(float(c) for c in col * 0.55), -1)
        for wy in range(top + 40, h - 60, 110):
            for wx in range(x + 28, x + bw - 50, 70):
                cv2.rectangle(img, (wx, wy), (wx + 34, wy + 58), (0.22, 0.20, 0.22), -1)
                cv2.rectangle(img, (wx + 2, wy + 2), (wx + 32, wy + 12), (0.95, 0.85, 0.65), -1)
                cv2.rectangle(img, (wx - 4, wy + 58), (wx + 38, wy + 64), tuple(float(c) for c in col * 0.7), -1)
        # Long shadow from the left neighbour.
        sh = np.zeros((h, w), np.float32)
        cv2.rectangle(sh, (x, top), (x + int(bw * 0.18), h), 1.0, -1)
        img = img * (1 - 0.25 * sh[..., None])
        x += bw + int(rng.integers(0, 12))
    # Tree: a blobby crown and trunk on the right.
    crown = np.zeros((h, w), np.float32)
    for _ in range(40):
        cx, cy = int(rng.normal(w * 0.78, 90)), int(rng.normal(h * 0.36, 70))
        cv2.circle(crown, (cx, cy), int(rng.integers(40, 90)), 1.0, -1)
    crown = cv2.GaussianBlur(crown, (0, 0), 6)
    leaf = N.fbm2(xx * 30, yy * 30, 3, seed=3)
    crown_col = np.array([0.30, 0.40, 0.16]) * (0.7 + 0.6 * leaf)[..., None]
    crown_col += np.array([0.25, 0.18, 0.02]) * np.clip((0.5 - xx) * 0.0 + leaf - 0.5, 0, 1)[..., None]
    img = img * (1 - crown[..., None]) + crown_col * crown[..., None]
    cv2.rectangle(img, (int(w * 0.77), int(h * 0.48)), (int(w * 0.80), h), (0.25, 0.20, 0.16), -1)
    # Street level and a parked car in shade.
    cv2.rectangle(img, (0, int(h * 0.86)), (w, h), (0.38, 0.34, 0.30), -1)
    cv2.rectangle(img, (int(w * 0.18), int(h * 0.80)), (int(w * 0.42), int(h * 0.90)), (0.40, 0.18, 0.15), -1)
    haze = 0.18 * (1 - yy[..., None])
    img = img * (1 - haze) + np.array([0.98, 0.88, 0.70]) * haze
    img *= (0.95 + 0.1 * N.fbm2(xx * 12, yy * 12, 3, seed=5))[..., None]
    save("street.png", img)


if __name__ == "__main__":
    newspaper()
    picture()
    calendar()
    clock()
    grille()
    street()
    print("ok")
