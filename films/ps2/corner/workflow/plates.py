from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path as P
import subprocess as sp, glob, json, io, sys

dest = P("out/part6")
refs = dest / "refs"
comp = dest / "comparisons"


def get(file, t):
    return Image.open(
        io.BytesIO(
            sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    str(t),
                    "-i",
                    file,
                    "-frames:v",
                    "1",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "png",
                    "-",
                ]
            )
        )
    )


def source(title, fn, t):
    name = refs / (title + ".jpg")
    if not name.exists():
        get(glob.glob(fn)[0], t).save(name, quality=96)
    return Image.open(name)


def p5(f):
    return source(f"p5-{f}", "out/part5.mp4", f / 30)


def film(f):
    return get("out/part6.mp4", f / 30)


def draft(f):
    return get(dest / "workprint.mp4", f / 30)


def ref(k, t):
    return source(
        f"{k}-{t}",
        (
            "/workspace/ref/profiles/*/*" + k + "*.mp4"
            if len(k) > 2
            else f"/workspace/ref/ps2_refstyle{k}.mp4"
        ),
        t,
    )


def crop(im, x, y, w, h):
    return im.crop(tuple(round(v) for v in (x, y, x + w, y + h)))


def turn(k, i, w=0):
    return crop(Image.open(dest / (k + ".jpg")), 240 * i, w * 360, 240, 323)


def font(s):
    return ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", s)


def page(name, title, rows, w=290, h=440):
    n = len(rows[0])
    im = Image.new("RGB", (24 + (w + 6) * n, 78 + len(rows) * (h + 57)), "#141c24")
    d = ImageDraw.Draw(im)
    d.text((14, 13), title, font=font(24), fill="#ffc77c")
    for j, row in enumerate(rows):
        for i, (tag, src) in enumerate(row):
            tile = ImageOps.contain(src, (w, h))
            x = 14 + i * (w + 6)
            y = 55 + j * (h + 57)
            im.paste(tile, (x + (w - tile.width) // 2, y + (h - tile.height) // 2))
            d.text((x, y + h + 8), tag, font=font(min(17, int(1.6 * w / len(tag)))), fill="#e7e3d8")
    im.save(comp / (name + ".jpg"), quality=95, subsampling=0)


def cut(im, x, y, size):
    return crop(im, x, y, size, size * 1.24)


def cast():
    page(
        "cast",
        "06   /   THE CUT     •     refstyle6 hair only     /     no beard transfer",
        [
            [
                ("05 cut   •   neutral", turn("old", 1)),
                ("Ref 6   •   6.0 s", cut(Image.open(refs / "h6.png"), 17, 95, 177)),
                ("06   •   neutral", turn("neutral", 1)),
                ("06   •   diner", cut(film(350), 94, 216, 580)),
            ],
            [
                ("05   •   original profile", turn("old", 2)),
                ("Ref 6   •   10.9 s", cut(Image.open(refs / "h10.9.png"), 23, 138, 190)),
                ("06   •   profile", turn("neutral", 2)),
                ("06   •   reverse", turn("neutral", 4)),
            ],
            [
                ("05   •   Gus neutral", turn("old", 0, 1)),
                ("06   •   same light", turn("neutral", 0, 1)),
                ("05   •   in car", cut(p5(1549), 43, 119, 630)),
                ("06   •   in booth", cut(film(1260), 59, 224, 610)),
            ],
        ],
        268,
        360,
    )
    page(
        "wardrobe",
        "06   /   WARDROBE     •     original rigs, SitBooth and new lighting",
        [
            [
                ("05   •   dinner jacket", p5(730)),
                ("06   •   workprint", draft(143)),
                ("06   •   jacket", film(143)),
                ("06   •   shirt", film(402)),
            ],
            [
                ("Ref 6   •   4.2 s", Image.open(refs / "h4.2.png")),
                ("05   •   shirt", p5(818)),
                ("06   •   shirt & fork", film(62)),
                ("06   •   lean", film(1411)),
            ],
        ],
    )
    for src, out in [
        ("neutral", "turn-neutral"),
        ("faces", "turn-lit"),
        ("old", "turn-previous"),
        ("wpfit", "fit-first"),
        ("finalfit", "fit-final"),
    ]:
        srcpath = dest / (src + ".jpg")
        if srcpath.is_file():
            (comp / (out + ".jpg")).write_bytes(srcpath.read_bytes())
        else:
            assert (comp / (out + ".jpg")).is_file()


def comparison():
    page(
        "coverage",
        "06   /   PLACES     •     sightlines above breakfast",
        [
            [
                (k, v)
                for k, v in [
                    ("Venezuela   •   8.6 s", ref("Dg3MiB", 8.6)),
                    ("05   •   two-shot", p5(1410)),
                    ("06   •   workprint", draft(63)),
                    ("06   •   final", film(63)),
                ]
            ],
            [
                ("Spain   •   8.2 s", ref("Dgsts", 8.2)),
                ("05   •   hand insert", p5(1049)),
                ("06   •   workprint", draft(744)),
                ("06   •   final", film(744)),
            ],
            [
                ("Brazil   •   5.6 s", ref("Dg2Y", 5.6)),
                ("05   •   street", p5(1214)),
                ("06   •   workprint", draft(991)),
                ("06   •   final", film(991)),
            ],
        ],
        240,
        410,
    )
    page(
        "motion",
        "06   /   THE LOOK     •     lids, glance, turn",
        [
            [(f"Ref 5    {t:.2f} s", ref("5", t)) for t in (38.1, 38.55, 38.88, 39.24, 39.58)],
            *[
                [(k + "    " + str(f), fn(f)) for f in frames]
                for k, fn, frames in [
                    ("05", p5, [1282, 1302, 1326, 1351, 1376]),
                    ("06 WP", draft, [1248, 1274, 1288, 1305, 1333]),
                    ("06 final", film, [1248, 1274, 1288, 1305, 1333]),
                    ("06 final", film, [1497, 1509, 1519, 1537, 1562]),
                ]
            ],
        ],
        208,
        332,
    )
    page(
        "business",
        "06   /   PHYSICAL COMEDY     •     time runs left to right",
        [
            [(title + "  " + str(f), fn(f)) for f in frames]
            for title, fn, frames in [
                ("WP", draft, [0, 9, 19, 31, 47]),
                ("Final", film, [0, 9, 19, 31, 47]),
                ("Final", film, [720, 729, 735, 748, 758]),
                ("Final", film, [877, 895, 910, 934, 978]),
                ("Final", film, [1385, 1398, 1409, 1414, 1427]),
            ]
        ],
        224,
        388,
    )


def editorial():
    shots = json.loads(P("part6/shots.json").read_text())["shots"]
    cells = [(str(r["start"]) + "  " + r["id"], film((r["start"] + r["end"]) // 2)) for r in shots]
    page(
        "illustrated",
        "BED AND BREAKFAST    /    Illustrated board     •     shot in + ID",
        [cells[i : i + 6] for i in range(0, len(cells), 6)],
        200,
        355,
    )

    def stamp(n):
        m = round(n / 48)
        return f"00:{m // 60000:02}:{m // 1000 % 60:02},{m % 1000:03}"

    lines = json.load(open("part6/performance.json"))
    (dest / "captions.srt").write_text(
        "\n\n".join(
            f"{i + 1}\n{stamp(r['start'] * 1600)} --> {stamp(r['start'] * 1600 + r['samples'])}\n{r['text']}"
            for i, r in enumerate(lines)
        )
        + "\n"
    )


cast()
comparison()
editorial()
