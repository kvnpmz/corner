from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path as P
import subprocess as sp, glob, json, io, sys

dest = P("out/part7")
refs = dest / "refs"
comp = dest / "comparisons"


def crop(im, x, y, w, h):
    return im.crop(tuple(round(v) for v in (x, y, x + w, y + h)))


def turn(k, i, w=0):
    return crop(Image.open(comp / (k + ".jpg")), 240 * i, w * 360, 240, 323)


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


def captions():
    def stamp(n):
        m = round(n / 48)
        return f"00:{m // 60000:02}:{m // 1000 % 60:02},{m % 1000:03}"

    lines = json.load(open("part7/performance.json"))
    import textwrap

    result = []
    for i, r in enumerate(lines):
        words = "\n".join(
            textwrap.wrap(
                r["text"],
                max(26, (len(r["text"]) + 5) // 2) if len(r["text"]) > 34 else 34,
                break_long_words=False,
            )
        )
        a = r["start"] * 1600
        result.append(f"{i + 1}\n{stamp(a)} --> {stamp(a + r['samples'])}\n{words}")
    (dest / "captions.srt").write_text("\n\n".join(result) + "\n")


def extract(path, frames):
    frames = sorted(set(frames))
    choose = "+".join(f"eq(n\\,{i})" for i in frames)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-i",
        path,
        "-vf",
        "select=" + choose + ",scale=360:640",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        data = {i: Image.frombytes("RGB", (360, 640), p.stdout.read(360 * 640 * 3)) for i in frames}
        assert not p.stdout.read(1) and not p.wait()
    return data


def plates():
    shots = json.load(open("part7/shots.json"))["shots"]
    mid = [(s["start"] + s["end"]) // 2 for s in shots]
    choices = [155, 173, 203, 241, 253, 261, 1559, 1652]
    wardrobe = [779, 1125, 1657, 1715, 1749, 1796]
    business = [29, 119, 141, 244, 255, 467, 628, 1006, 1255, 1434, 1500, 1766]
    f = extract("out/part7.mp4", mid + choices + wardrobe + business)
    w = extract(dest / "workprint.mp4", choices)
    cells = [(f"{r['start']:04}   {r['id']}", f[i]) for r, i in zip(shots, mid)]
    page(
        "illustrated",
        "07    /    DRESS CODE      •      Shot in and setup",
        [cells[i : i + 6] for i in range(0, len(cells), 6)],
        202,
        359,
    )
    page(
        "revision",
        "07    /    First print and final edit     •     same frames",
        [
            [(f"{k}   {n}", src[n]) for n in choices[i : i + 2] for k, src in [("WP", w), ("Final", f)]]
            for i in range(0, 8, 2)
        ],
        225,
        400,
    )
    for data, name, title, cols in [
        (wardrobe, "wardrobe", "Shirts, silk and suits", 3),
        (business, "business", "Hands, eyes and reactions", 4),
    ]:
        page(
            name,
            "07    /    " + title,
            [[(str(n), f[n]) for n in data[i : i + cols]] for i in range(0, len(data), cols)],
            270,
            480,
        )
    rows = []
    for j, name in enumerate(["neutral6", "neutral"]):
        rows.append(
            [
                (f"0{6 + j}   {angle}", turn(name, i))
                for i, angle in enumerate(
                    ["front", "40°", "profile", "rear", "reverse", "315°", "high", "low"]
                )
            ]
        )
    page("cast", "07    /    Matching lens and poses     •     unlit controls", rows, 215, 295)
    rows = []
    for t, i, x, y in [("4.2", 0, 5, 82), ("6", 1, 24, 68), ("10.9", 2, 15, 113)]:
        ref = Image.open(refs / f"r{t}.jpg")
        rows.append(
            [
                (f"Ref 6   {t}s", crop(ref, x, y, 152, 211)),
                ("06   control", turn("angles-neutral6", i)),
                ("07   neutral", turn("angles-neutral", i)),
                ("07   key light", turn("angles-faces", i)),
            ]
        )
    page(
        "hair",
        "07    /    Study of the front and temple     •     reference for private review",
        rows,
        225,
        311,
    )
    rows = []
    for j, setname in enumerate(["car", "shop"]):
        for n, lab in [("turn6", "06"), ("turn7", "07")]:
            src = Image.open(comp / (n + ".jpg"))
            rows.append(
                [
                    (
                        f"{lab}  {setname}   {(935 if j == 0 else 1566) + i * 6}",
                        crop(src, i * 270, 480 * j + 64, 270, 345),
                    )
                    for i in range(5)
                ]
            )
    page("turn", "07    /    Same performance     •     car and shop", rows, 254, 330)
    page("mobile", "07    /    Lettering at 180 px", [[(str(i), f[i]) for i in wardrobe]], 180, 320)


if __name__ == "__main__":
    captions()
    if "--captions" not in sys.argv:
        plates()
