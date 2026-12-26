"""What Gus reads: the fuel card printout with its red ring, the punched loyalty card, and the radio's dial."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BOLD = "engine/fonts/Inter-Bold.ttf"
W, H = .226, .272                 # the sheet in his hands, metres
CARD = (.124, .078)


def font(size, path=BOLD):
    return ImageFont.truetype(path, size)


def worn(im, seed, amount=.035):
    """Paper grain and a faint wash, so that nothing looks like a screenshot."""
    rng = np.random.default_rng(seed)
    a = np.asarray(im, float)
    h, w = a.shape[:2]
    fine = rng.normal(0, 1, (h // 3 + 1, w // 3 + 1)).repeat(3, 0).repeat(3, 1)[:h, :w]
    wide = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype("f"))
                      .resize((w, h), Image.BICUBIC))
    return np.uint8(np.clip(a * (1 + amount * fine + 1.1 * amount * wide)[:, :, None], 0, 255))


def printout():
    w, h = 768, 924
    im = Image.new("RGB", (w, h), "#f8f1de")
    d = ImageDraw.Draw(im)
    top, step, rows = 138, 80, 7
    for i in range(0, rows, 2):                              # green-bar paper
        d.rectangle((48, top + i * step, w - 48, top + (i + 1) * step), fill="#cbdfbb")
    for x in (24, w - 24):                                   # feed holes
        for y in range(24, h, 55):
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill="#8f8775")
        d.line((x + (23 if x < 100 else -23), 0, x + (23 if x < 100 else -23), h), fill="#b9ae95", width=2)
    d.rectangle((48, 22, w - 48, 122), fill="#20384c")
    d.text((66, 74), "FUEL CARD", font=font(68), fill="#fbf2dc", anchor="lm")
    d.text((w - 66, 74), "MARV", font=font(68), fill="#f7bd52", anchor="rm")
    for i in range(rows):
        y = top + (i + .5) * step
        d.text((62, y), "CAR WASH", font=font(59), fill="#232c33", anchor="lm")
        d.text((w - 60, y), "DELUXE", font=font(63), fill="#232c33", anchor="rm")
    y = top + rows * step + 108
    d.line((56, y - 92, w - 56, y - 92), fill="#28323a", width=6)
    d.text((62, y + 4), "TOTAL", font=font(92), fill="#28323a", anchor="lm")
    d.text((w - 128, y + 2), "41", font=font(140), fill="#b3261c", anchor="rm")
    for k in range(3):                                       # a red pen, round and round
        d.ellipse((w - 342 + k * 6, y - 88 - k * 4, w - 70 - k * 5, y + 90 + k * 3), outline="#c22a1e", width=10)
    return worn(im, 411)


def loyalty():
    w, h = 700, 440
    im = Image.new("RGB", (w, h), "#f2c64b")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, w - 12, h - 12), 26, outline="#fff3cf", width=8)
    d.rectangle((12, 40, w - 12, 146), fill="#c8447c")
    d.text((w / 2, 93), "10TH WASH FREE", font=font(72), fill="#fff3d8", anchor="mm")
    for i in range(10):
        x, y = 92 + (i % 5) * 129, 222 + (i // 5) * 122
        if i < 9:
            d.ellipse((x - 47, y - 47, x + 47, y + 47), fill="#fbe6a6", outline="#c8447c", width=6)
            d.ellipse((x - 27, y - 27, x + 27, y + 27), fill="#2a1a22")
        else:
            d.ellipse((x - 56, y - 50, x + 56, y + 50), fill="#c8447c")
            d.text((x, y + 1), "FREE", font=font(39), fill="#fff3d8", anchor="mm")
    return worn(im, 412, .025)


def dial(name, level, lit):
    w, h = 500, 156
    im = Image.new("RGB", (w, h), "#1b1420" if not lit else "#3a1230")
    d = ImageDraw.Draw(im)
    d.text((w / 2, 50), name, font=font(60), fill="#ff9d4d" if not lit else "#ffd1ea", anchor="mm")
    for i in range(12):
        on = i < level
        c = ("#ff9d4d" if not lit else "#ff6fb5") if on else "#4a3238"
        d.rectangle((34 + i * 36, 128 - 3 * i, 34 + i * 36 + 25, 142), fill=c)
    return np.asarray(im)


def board():
    w, h = 580, 560
    im = Image.new("RGB", (w, h), "#1d4a66")
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, w - 12, h - 12), outline="#f4e2b8", width=8)
    d.text((w - 38, 58), "MINUTES", font=font(56), fill="#f4e2b8", anchor="rm")
    for y, name, t, c in ((190, "BASIC", "4", "#dfe9e2"), (418, "DELUXE", "8", "#ffd357")):
        d.text((34, y), name, font=font(94), fill=c, anchor="lm")
        d.text((w - 34, y), t, font=font(188), fill=c, anchor="rm")
    d.line((34, 306, w - 34, 306), fill="#f4e2b8", width=6)
    return worn(im, 413, .05)


def sign():
    w, h = 1024, 200
    im = Image.new("RGB", (w, h), "#b8336b")
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 10, h - 10), outline="#ffe3a8", width=10)
    d.text((w / 2, h / 2 + 2), "CAR WASH", font=font(158), fill="#fff0cc", anchor="mm")
    return worn(im, 414, .05)


def name():
    im = Image.new("RGB", (320, 128), "#f7efd9")
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 313, 121), outline="#b3261c", width=7)
    d.text((160, 66), "TERRY", font=font(88), fill="#8f1f18", anchor="mm")
    return worn(im, 415, .02)


def textures(scope):
    scope.plain("printout", printout())
    scope.plain("loyalty", loyalty())
    scope.plain("dial0", dial("NEON DRIVE", 3, False))
    scope.plain("dial1", dial("SKYLINE", 12, True))
    scope.plain("board", board())
    scope.plain("washsign", sign())
    scope.plain("name", name())


def sheet(m, *, curl=.35, tail=1.0, sway=0.0):
    """The page in its own axes: x to the reader's right, y up the page, z toward the reader.

    The earlier pages stay joined to its top edge and hang down behind it.
    """
    n = 9
    v = np.linspace(-.5, .5, n)
    y = v * H
    z = -curl * .16 * (v ** 2) * 4 * .25 + .012 * np.sin(v * 5.0)
    for a in range(n - 1):
        for s0, s1 in ((-.5, 0.), (0., .5)):
            bow = .012 * curl
            p = [[s0 * W, y[a], z[a] - bow * abs(s0) * 2], [s1 * W, y[a], z[a] - bow * abs(s1) * 2],
                 [s1 * W, y[a + 1], z[a + 1] - bow * abs(s1) * 2], [s0 * W, y[a + 1], z[a + 1] - bow * abs(s0) * 2]]
            u0, u1, w0, w1 = s0 + .5, s1 + .5, v[a] + .5, v[a + 1] + .5
            m.quad(p, "ffffff", "printout", spec=33, uv=[[u0, w0], [u1, w0], [u1, w1], [u0, w1]])
            q = np.array(p)[::-1] - [0, 0, .0012]
            m.quad(q, "efe5cb", "cloth", spec=34, uv=np.array([[u0, w1], [u1, w1], [u1, w0], [u0, w0]]) * 1.3)
    # Fanfold: over the top edge, close behind the page, then free below it.
    back = [(y[-1] + .003, z[-1] - .003)] + [(y[k], z[k] - .008 - .003 * (k % 2)) for k in range(n - 1, -1, -1)]
    ye, ze = back[-1]
    fall = H * .62 * tail
    path = [(y[-1], z[-1])] + back + [(ye - fall * k / 4, ze - .020 * (k % 2) - .012 * k * np.sin(.9 + .4 * np.sin(sway)))
                                      for k in range(1, 5) if tail > .02]
    for k, ((ya, za), (yb, zb)) in enumerate(zip(path, path[1:])):
        c = "e9e0c4" if k % 2 else "d3e1c2"
        for s in (1, -1):
            m.quad([[s * W / 2, ya, za], [-s * W / 2, ya, za], [-s * W / 2, yb, zb], [s * W / 2, yb, zb]], c, "cloth",
                   spec=34, uv=[[0, ya * 4], [1, ya * 4], [1, yb * 4], [0, yb * 4]])


def card(m):
    """The loyalty card standing in the dash vent, facing back (-Z)."""
    w, h = CARD
    m.quad([[w / 2, 0, -.001], [-w / 2, 0, -.001], [-w / 2, h, -.001], [w / 2, h, -.001]], "ffffff", "loyalty",
           spec=33, uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
    m.box([0, h / 2, .0006], [w, h, .002], "caa23a", "grain", 4, 34)
