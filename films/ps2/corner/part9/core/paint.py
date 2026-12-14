from rig import *


def repaint(a, w, repair=True):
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
    if not d and repair:
        # In the unwrapped atlas, only the positive-X corner of the mouth
        # reaches the baked-in fold at column 523. Borrow the cheek grain.
        feather = G(((X - 521) / 12.3) ** 4) * G(((Y - 932) / 13.5) ** 3)
        blend(face[Y, np.minimum(X + 22, 1023), :3] * 0.989, feather * 0.996)
    if d:
        dest[:] += np.array([5, 1, 0])
    return a


IRIS = {"M": (132, 100, 62), "G": (126, 180, 222), "D": (100, 156, 94)}


IRIS.update(
    E=(106, 80, 63),
    I=(83, 133, 121),
    O=(78, 56, 44),
    R=(139, 112, 67),
    X=(105, 138, 132),
    B=(98, 63, 39),
    S=(135, 167, 100),
    P=(106, 145, 186),
    C=(89, 60, 37),
    J=(109, 76, 48),
    V=(127, 149, 174),
    L=(119, 82, 51),
    K=(143, 108, 64),
    N=(95, 71, 48),
    A=(93, 129, 154),
    F=(122, 90, 51),
)


def saturated_eye():
    """Upper colour reference, used only to calculate the midpoint."""
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    # Deepen the outer corners and upper lid. Keep the curved globe bright at the iris.
    t = np.clip((r - 0.37) * 1.68, 0, 1)
    v = np.clip(0.51 - y, 0, 1)
    branch = np.exp(-((np.sin(12 * a + 1.1 * np.sin(9 * r + 2 * a) + 0.4 * np.sin(29 * r)) / 0.095) ** 2)) * t
    sclera = np.stack((255 - 51 * t * t - 12 * v - 39 * branch, 32 - 19 * t - 9 * v, 40 - 19 * t - 8 * v), 2)
    # Dark limbal ring, ruby radial fibres and a near-black pupil anchor the eyeline.
    ring = (
        0.80
        + 0.17 * np.sin(41 * a + 0.5 * np.cos(13 * a))
        + 0.11 * np.cos(97 * a)
        - 0.55 * np.clip((r - 0.29) / 0.046, 0, 1)
        + 0.24 * y
    )
    iris = np.array([138, 13, 19]) * np.maximum(ring, 0.12)[:, :, None]
    rgb = np.where((r < 0.35)[:, :, None], iris, sclera)
    rgb[r < 0.193] = [17, 5, 9]
    rgb[(x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2] = [255, 244, 220]
    rgb[(x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2] = [255, 136, 99]
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))


def iris(w):
    """Normal iris colour for one character, shaded only by the radial fibre ring."""
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    ring = (
        0.80
        + 0.17 * np.sin(41 * a + 0.5 * np.cos(13 * a))
        + 0.11 * np.cos(97 * a)
        - 0.55 * np.clip((r - 0.29) / 0.046, 0, 1)
        + 0.24 * y
    )
    return np.array(IRIS[w], dtype=np.float32) * np.maximum(ring, 0.12)[:, :, None]


def control_texture():
    from pathlib import Path
    from runpy import run_path

    control = run_path(str(Path(__file__).resolve().parents[1] / "control" / "paint.py"))
    return np.asarray(control["eyes"]("M"), dtype=np.float32)


def midpoint_texture():
    """Preserve the original 50:50 reference from Part 8."""
    return np.rint((control_texture() + np.asarray(saturated_eye())) * 0.5).astype(np.uint8)


# Move the sclera 28% of the way from the original midpoint back to Part 7.
SCLERA_RETURN = 0.28


def eyes(w):
    # The sclera is shared by the whole cast; the iris is that character's own normal colour.
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    catch = ((x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2) | ((x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2)
    shell = (r >= 0.193) & (r < 0.35) & ~catch
    base = control_texture()
    mid = (base + np.asarray(saturated_eye())) * 0.5
    sclera = r >= 0.35
    mid[sclera] += SCLERA_RETURN * (base[sclera] - mid[sclera])
    rgb = np.rint(mid)
    rgb[shell] = iris(w)[shell]
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
