"""Sunbird Drive-In. Metric, +Z down the lane, X toward the counter."""

from coupe import *
from motion import *
from PIL import ImageEnhance

red = [0.88, 0.193, 0.115]
buff = [1, 0.82, 0.52]
green = [0.058, 0.31, 0.267]
steel = [0.692, 0.65, 0.57]
black = [0.112, 0.103, 0.102]
cream = [1, 0.939, 0.8]


def font(n, serif=False):
    return ImageFont.truetype(
        "/usr/share/fonts/TTF/DejaVu" + ("Serif" if serif else "SansCondensed") + "-Bold.ttf", n
    )


def burger(b, P, double=True, wrapped=True, openby=1):
    a = np.linspace(-pi, pi, 17)

    def rings(rows, texture, seed=0):
        q = []
        colors = []
        for y, r, c in rows:
            radius = r * (1 + 0.026 * np.sin(a * 5 + seed) + 0.015 * np.cos(3 * a + seed))
            q.append(
                np.stack(
                    [
                        radius * np.sin(a),
                        y + (0.0013 + seed * 0.00023) * np.sin(3 * a + seed),
                        radius * np.cos(a),
                    ],
                    1,
                )
            )
            colors.append(np.tile(c, (len(a), 1)))
        b.grid(A(q) + P, A(colors), texture)

    def heel(y):
        rings(
            [
                (y, 0, [0.51, 0.26, 0.09]),
                (y + 0.001, 0.051, [0.75, 0.31, 0.08]),
                (y + 0.005, 0.06, [1.2, 0.56, 0.17]),
                (y + 0.018, 0.061, [1.24, 0.74, 0.35]),
                (y + 0.022, 0.057, [1.1, 0.65, 0.28]),
                (y + 0.023, 0.049, [1.18, 0.77, 0.42]),
                (y + 0.023, 0, [0.83, 0.4, 0.092]),
            ],
            "toast",
        )

    heel(-0.049)
    for i in range(1 + int(double)):
        y = -0.023 + i * 0.024
        rings(
            [
                (y - 0.003, 0, black),
                (y - 0.003, 0.061, [0.34, 0.13, 0.061]),
                (y + 0.004, 0.065, [0.66, 0.284, 0.122]),
                (y + 0.013, 0.064, [0.496, 0.188, 0.088]),
                (y + 0.017, 0.059, [0.29, 0.101, 0.04]),
                (y + 0.018, 0, black),
            ],
            "sear",
            3 + i,
        )
        u = a + 0.22 + i
        l = 0.058 / np.maximum(abs(np.sin(u)), abs(np.cos(u)))
        v = np.maximum(l - 0.062, 0)
        rows = []
        for r, h in [
            (l - v * 0.62, y + 0.015 - v),
            (l - 0.7 * v, y + 0.019 - v),
            (0.055, y + 0.021 + 0.0 * v),
            (0, y + 0.021 + 0.0 * v),
        ]:
            rows.append(np.stack([r * np.sin(a), h + 0.002 * np.sin(5 * u), r * np.cos(a)], 1))
        b.grid(A(rows) + P, [1.32, 0.69, 0.052], "toast", 25)
    for i in range(7):
        t = i * 2 * pi / 7
        ball(
            b,
            P + [0.047 * sin(t), y + 0.024, 0.047 * cos(t)],
            [0.019, 0.006, 0.02],
            [0.59, 0.65, 0.134],
            "sear",
            res=8,
            R=rot(7, i * 51, 9),
        )
    if double:
        heel(0.031)
    else:
        rings(
            [
                (0.006, 0.046, [0.703, 0.33, 0.092]),
                (0.009, 0.062, [1.21, 0.791, 0.432]),
                (0.021, 0.063, [1.32, 0.696, 0.241]),
                (0.033, 0.055, [1.27, 0.534, 0.144]),
                (0.041, 0.039, [1.14, 0.478, 0.128]),
                (0.045, 0, [0.942, 0.36, 0.093]),
            ],
            "toast",
        )
        for i in range(21):
            r = 0.049 * np.sqrt(i / 21)
            t = i * 2.4
            ball(
                b,
                P + [r * sin(t), 0.046 - 0.011 * (r / 0.05) ** 2, r * cos(t)],
                [0.0018, 0.0013, 0.0034],
                cream,
                res=4,
                R=rot(0, 97 * i),
            )
    if not wrapped:
        return
    a = np.linspace(-pi, pi, 29)
    rows = []
    for y, r in [
        (-0.052, 0),
        (-0.052, 0.054),
        (-0.045, 0.072),
        (-0.021, 0.074),
        (0.01, 0.079),
        (0.021, 0.083),
        (0.028, 0.082),
    ]:
        rr = r * (1 + np.sin(11 * a + y * 75) * 0.043)
        wave = max(0, (y + 0.04) / 0.068)
        h = (
            y
            + (0.01 * np.cos(5 * a) + 0.006 * np.sin(11 * a) - openby * 0.052 * (0.6 - 0.4 * np.cos(a)))
            * wave
        )
        rows.append(np.stack([np.sin(a) * rr, h, np.cos(a) * rr], 1))
    b.grid(A(rows) + P, [1.17, 1.15, 1.03], "doublePaper")


def paper_art():
    rng = np.random.default_rng(312)

    def noise(im, n=0.05):
        a = A(im.convert("RGB")) * rng.normal(1, n, (im.height, im.width, 1))
        return Image.fromarray(np.uint8(np.clip(a, 0, 255)))

    for name, k in [("toast", 0.134), ("sear", 0.302), ("kraft", 0.052)]:
        register(name, noise(Image.new("RGB", (192, 96), "#e9e6e4"), k))
    im = Image.new("RGB", (512, 256), "#ffeac7")
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(22):
        x, y = rng.integers(0, [512, 256])
        d.ellipse((x, y, x + 57, y + 49), (148, 74, 17, 33))
    for x in range(11):
        for y in range(5):
            d.rectangle((x * 50, y * 50, x * 50 + 24, y * 50 + 24), fill=(211, 57, 21, 162))
    stock = noise(im)
    register("paper", stock)
    sign("special", "DOUBLE", "#a62714", "#fff4af", "S P E C I A L")
    sign("logo", "SUNBIRD", "#aa311a", "#ffdf8b", "D R I V E - I N    •    1 9 6 2")

    for t, label, width, height, mid in [
        ("singlePaper", "logo", 370, 54, 221),
        ("doublePaper", "special", 300, 67, 224),
    ]:
        paper = stock.resize((2048, 512), Image.Resampling.BICUBIC)
        tex = textures[label]
        ink = Image.frombytes("RGBA", tex.size, tex.read()).convert("RGB")
        ink = ink.resize((width, height), Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        for x in (0, 1024, 2048):
            paper.paste(ink, (x - width // 2, mid - height // 2))
        register(t, paper)


def sack(b, P, t):
    base = A([[-1, -1], [0, -1], [1, -1], [0.82, 0], [1, 1], [0, 1], [-1, 1], [-0.82, 0], [-1, -1]])
    rings = []
    for i, (y, w, d) in enumerate(
        [
            (-0.129, 0.082, 0.059),
            (-0.115, 0.086, 0.063),
            (-0.035, 0.086, 0.061),
            (0.014, 0.087, 0.062),
            (0.053, 0.084, 0.059),
            (0.093, 0.081, 0.038),
            (0.108, 0.082, 0.013),
            (0.122, 0.082, 0.014),
            (0.119, 0.081, 0.018),
            (0.101, 0.082, 0.018),
        ]
    ):
        x, z = base.T
        stress = ease(t, -182, -174) - ease(t, -126, -114)
        rings.append(
            np.stack(
                [
                    w * x,
                    y + 0.003 * np.cos(6 * x + i * z) + 0.009 * stress * x * max(0, y / 0.122),
                    d * z + 0.002 * np.sin(4 * x + 3 * i),
                ],
                1,
            )
        )
    b.grid(A(rings) + P, [1.1, 0.769, 0.468], "kraft")
    box(b, P + [0, -0.125, 0], [0.081, 0.003, 0.058], buff, "kraft")
    for s in [-1, 1]:
        panel(b, P + [0, -0.002, 0.064 * s], 0.073, 0.029, rot(0, 90 - 90 * s), "logo", m=10)
        for y in [-0.09, -0.081]:
            box(b, P + [0, y, 0.063 * s], [0.083, 0.002, 0.001], red)
    for i in range(2):
        box(b, P + [0, -0.089 + i * 0.067, 0], [0.069, 0.032, 0.054], cream, "paper")


def fingers(b, paths, c, axis=None):
    for j, q in enumerate(paths):
        r = 0.0102 if j < 4 else 0.0145
        tube(b, q, np.linspace(1.12, 0.78, len(q)) * r, c, "hide", res=6, axis=axis)
        ball(b, q[-1], r * 0.82, c, res=7)


def grip(b, P, s, c, width=0.082, d=0.061, loose=0, below=0):
    def tr(x, y, z):
        return P + [s * x, y, z]

    p = tr(width + 0.021, -0.006, -0.014)
    w = tr(width + 0.036, -0.041, -0.049)
    ball(b, p, [0.025, 0.047, 0.045], c, "hide", res=7)
    tube(b, [w, p], [0.027, 0.031], c, "hide", res=7)
    paths = []
    for i in range(4):
        y = 0.029 - 0.019 * i
        paths.append(
            [
                tr(width + 0.021, y, 0.001),
                tr(width + 0.014, y, d - 0.014),
                tr(width + 0.006 + loose * 0.015, y, d + 0.006),
                tr(width - 0.014, y, d + 0.01 + loose * 0.023),
                tr(width - 0.026 + i * 0.002, y - 0.004, d + 0.008 + loose * 0.04),
            ]
        )
    paths.append(
        [
            tr(width + 0.021, 0.01, -0.018),
            tr(width + 0.019, 0.027, -d + 0.003),
            tr(width - 0.001, 0.04, -d - 0.012 - loose * 0.016),
            tr(width - 0.024, 0.028, -d - 0.011 - loose * 0.025),
        ]
    )
    fingers(b, paths, c, [0, 1, 0])
    return w


def support(b, P, c, loose=0, turn=None):
    if turn is not None:
        local=Batch()
        wrist=support(local,P,c,loose)
        for (tex,mode),(verts,faces,_) in local.parts.items():
            vv=np.concatenate(verts)
            b.add((vv[:,:3]-wrist)@turn.T+wrist,vv[:,3:6]@turn.T,vv[:,6:8],np.concatenate(faces),vv[:,8:],tex,mode)
        return wrist
    a = P + [-0.027, -0.023, 0]
    w = P + [-0.091, -0.041, -0.011]
    tube(b, [w, a], [0.028, 0.033], c, "hide", res=7)
    ball(b, a, [0.057, 0.027, 0.041], c, "hide", res=8)
    paths = []
    for i in range(4):
        z = 0.028 - 0.019 * i
        paths.append(
            [
                a + [0.014, 0, z],
                P + [0.037, -0.014, z],
                P + [0.065, -0.009, z],
                P + [0.079, 0.002 - loose * 0.023, z],
            ]
        )
    paths.append(
        [
            a + [-0.029, 0, -0.015],
            P + [-0.061, 0.007, -0.046],
            P + [-0.047, 0.028, -0.067 - loose * 0.009],
            P + [-0.031, 0.042, -0.071 - loose * 0.023],
        ]
    )
    fingers(b, paths, c)
    return w


def parcel_hand(b, P, s, c, loose):
    def v(x, y, z):
        return P + [x * s, y, z]

    W = v(0.099, -0.041, -0.049)
    palm = v(0.086, -0.004, -0.008)
    ball(b, W, [0.029, 0.028, 0.03], c, "hide", res=6)
    ball(b, palm, [0.026, 0.043, 0.041], c, "hide", res=7)
    tube(b, [W, palm], [0.026, 0.029], c, "hide", res=7)
    for i in range(4):
        y = 0.027 - i * 0.018
        z = -0.061 + 0.003 * abs(i - 2)
        x = 0.028 + 0.004 * (i - 1) ** 2
        path = [
            v(0.086, y, -0.014),
            v(0.08, y, -0.036),
            v(0.065, y, z + 0.008 - loose * 0.014),
            v(0.047 + 0.012 * loose, y, z - 0.003 - loose * 0.043),
            v(x + 0.012 * loose, y + 0.005 * (i - 2), z - 0.012 - loose * 0.061),
        ]
        tube(b, path, [0.011, 0.0104, 0.0099, 0.009, 0.0079], c, "hide", res=6, axis=[0, 1, 0])
        ball(b, path[-1], 0.0082, c, "hide", res=6)
        ball(
            b,
            path[-1] + [s * 0.0051, 0, -0.0072],
            [0.0073, 0.005, 0.0019],
            A(c) * [1.06, 1.11, 1.12],
            res=8,
            R=rot(0, -s * 19),
        )
    path = [
        v(0.086, 0.009, 0.004),
        v(0.075, 0.026, 0.032),
        v(0.058, 0.032, 0.05 + loose * 0.022),
        v(0.029, 0.032, 0.058 + loose * 0.044),
    ]
    tube(b, path, [0.018, 0.016, 0.013, 0.01], c, "hide", res=7)
    ball(b, path[-1], 0.011, c, "hide", res=6)
    return W

def receive(b,P,c,loose):
    """Ivory sleeve approaches from +X. Finger pads curl under the far bottom edge."""
    w=P+[.129,-.042,-.059]
    palm=P+[.102,-.017,-.011]
    ball(b,palm,[.026,.041,.039],c,'hide',res=8)
    tube(b,[w,palm],[.029,.026],c,'hide',res=7)
    paths=[]
    for i in range(4):
        y=.014-.016*i
        z=.033+.004*i
        paths.append([palm+[0,y+.016,.005],P+[.095,y,.023],
                      P+[.081+.02*loose,y-.003,z+.009],
                      P+[.058+.034*loose,y-.006,z+.027],
                      P+[.035+.044*loose,y-.009,z+.038]])
    paths.append([palm+[0,0,-.014],P+[.087,.004,-.043],P+[.065,.017,-.061],
                  P+[.046,.014,-.073-.02*loose]])
    fingers(b,paths,c,[0,1,0])
    return w
