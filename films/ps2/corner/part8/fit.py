from play import *
import play

setup(216, 2)
data()


def sheet(name, frames, funcs):
    im = Image.new("RGB", (216 * len(frames), 384 * len(funcs)))
    for j, g in enumerate(funcs):
        for i, f in enumerate(frames):
            a = render(f, g(f), j >= 2)
            ImageDraw.Draw(a).text((5, 4), str(f), font=font(16), stroke_width=2, stroke_fill="black")
            im.paste(a, (216 * i, 384 * j))
    im.save("out/part8/comparisons/" + os.getenv("TEST", "") + name + ".jpg", quality=94)


for name, frames, w in [
    ("fit", [6, 27, 180, 313, 536, 584, 1068], 0),
    ("handoff", [1092, 1128, 1136, 1147, 1159, 1171], 1),
    ("souvenir", [1189, 1203, 1219, 1231, 1251, 1276, 1286], -1),
    ("grip", [1308, 1315, 1321, 1421, 1522, 1534], 1),
]:
    x = w * 0.42
    sheet(
        name,
        frames,
        [
            lambda f: None,
            lambda f: (
                [x - 0.39 if w else -0.14, 1.155, 0.348],
                [x if w else -0.42, 0.911, -0.01],
                70 if w else 73,
            ),
            lambda f: ([x + 0.733 if w else 1.04, 1.136, -0.328], [x, 0.882, -0.012], 53),
            lambda f: ([x, 0.966, 0.907], [x, 0.767, -0.028], 64 if w else 108),
        ],
    )
