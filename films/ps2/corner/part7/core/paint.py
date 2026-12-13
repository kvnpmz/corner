from rig import *


def repaint(a, w):
    d = w == "D"
    g = w == "G"
    face = a.transpose(1, 0, 2)[:, ::-1]
    Y, X = np.mgrid[:1024, :1024]
    x = (X / 1024 - 0.272) * 1250 - 264
    y = (Y / 1024 - 0.7) * 1367
    r = abs(x)
    dest = face[:, :, :3]

    def blend(col, mask):
        f = np.clip(mask, 0, 1)[:, :, None]
        dest[:] = dest * (1 - f) + col * f

    def G(x):
        return np.exp(-x * x)

    brow = G(((y - 161) / 12) ** 3) * G(((r - 44) / 29) ** 4)
    base = face[np.clip(Y - 17, 0, 1023), X, :3] * 0.96
    if d:
        blend(base, brow * 0.98)
    else:
        brush = G(((y - 157) / 17) ** 3) * G(((r - 41) / 34) ** 6)
        blend(face[np.clip(Y - 26, 0, 1023), X, :3] * 0.94, brush * 0.992)

    u = (r - (18 if d else 12)) / (60 if d else 66)
    v = y - ((163 if d else 155) + u * 10 - (8 if d else 5) * np.sin(3.6 * u))
    mask = np.clip(np.minimum(u, 1 - u) * 19, 0, 1)
    blend(
        [41, 22, 17] if not g else [67, 41, 26],
        G((v / ((3.5 if d else 5.05) * np.clip(1.12 - u * 0.71, 0.15, 1.25))) ** 2) * mask * 0.91,
    )
    blend([55, 24, 26], 0.32 * G((r - 47) / 32) * G((y - 181) / 9))
    blend([164, 57, 34], (0.23 if d else 0.1) * G((r - 73) / 36) * G((y - 229) / 22))
    blend([138, 46, 40] if d else [146, 76, 59], (0.44 if d else 0.14) * G((r / 32) ** 2) * G((y - 286) / 12))
    if not d:
        shade = G((y - 316) / 36) * G((r - 48) / 62)
        blend([50, 37, 36], shade * (0.16 if g else 0.1))
    blend([188, 131, 97], (0.29 if d else 0.17) * G((r - 44) / 32) * G((y - 179) / 15))
    # cheek ridge, rubbed blush and reflected light at the lower lid
    if not d:
        blend([168, 75, 54], 0.153 * G((r - 62) / 27) * G((y - 221 - 0.16 * r) / 19))
        blend([240, 177, 122], (0.105 if g else 0.14) * G((r - 59) / 22) * G((y - 221 + 0.14 * r) / 7))
        blend([76, 38, 35], 0.148 * G((r - 45) / 22) * G((y - 202 - 0.09 * r) / 3))
        blend([244, 188, 131], 0.147 * G((r - 6) / 6) * G((y - 229) / 19))
    if d:
        dest[:] += np.array([5, 1, 0])
    return a


def eyes(w):
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    t = np.clip((r - 0.36) * 1.8, 0, 1)
    sclera = np.stack((217 - 70 * t, 145 - 86 * t, 128 - 74 * t), 2)
    ring = (
        0.82
        + 0.2 * np.sin(41 * a + 0.5 * np.cos(13 * a))
        + 0.14 * np.cos(97 * a)
        - 0.45 * np.clip((r - 0.295) / 0.044, 0, 1)
    )
    iris = np.array([102, 64, 34] if w != "D" else [78, 43, 28]) * ring[:, :, None]
    rgb = np.where((r < 0.35)[:, :, None], iris, sclera)
    rgb[r < 0.175] = [21, 11, 12]
    rgb[(x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.046**2] = [255, 224, 190]
    return Image.fromarray(rgb.astype("uint8"))
