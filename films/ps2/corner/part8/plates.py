from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path as P
import subprocess as sp, glob, json, io, sys

dest = P("out/part8")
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

    lines = json.load(open("part8/performance.json"))
    # Keep the sense of each phrase intact on the portrait player.
    breaks = {
        "eight": "She's been running around since eight.",
        "double": "And a double. Extra pickles.",
        "grandkids": "Fifty years from now,",
        "grandma": "That's the first meal",
        "years": "I said fifty years, Gus.",
        "burger": "And you think a cheeseburger",
        "car": "The burger gets him",
        "girlfriend": "Shit. We didn't get",
    }
    result = []
    for i, r in enumerate(lines):
        words = r["text"]
        at = breaks.get(r["id"])
        if at and words.startswith(at + " "):
            words = at + "\n" + words[len(at) + 1:]
        a = r["start"] * 1600
        result.append(f"{i + 1}\n{stamp(a)} --> {stamp(a + r['samples'])}\n{words}")
    (dest / "captions.srt").write_text("\n\n".join(result) + "\n")


def extract(path, frames, width):
    n = width * width * 16 // 9 * 3
    out = {}
    with sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            f"scale={width}:-1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    ) as proc:
        f = 0
        while True:
            b = proc.stdout.read(n)
            if not b:
                break
            if f in frames:
                out[f] = Image.frombytes("RGB", (width, width * 16 // 9), b)
            f += 1
    assert proc.wait() == 0 and set(out) == set(frames)
    return out


captions()
if "--captions" in sys.argv:
    quit()
board = json.load(open("part8/shots.json"))
thumb = [(s["start"] + s["end"]) // 2 for s in board["shots"]]
src = dest / "candidate.mp4" if "--candidate" in sys.argv else dest.with_suffix(".mp4")
d = extract(src, set(thumb), 360)
story = P("part8/storyboard")
imgs = []
for j in range(0, len(thumb), 10):
    panel = Image.new("RGB", (1300, 1012), "#19212b")
    draw = ImageDraw.Draw(panel)
    draw.text(
        (18, 12),
        "THE FOURTH BURGER      /      08     +     " + str(j // 10 + 1),
        font=font(24),
        fill="#ffbc78",
    )
    for i, f in enumerate(thumb[j : j + 10]):
        s = board["shots"][j + i]
        x, y = (i % 5) * 258 + 12, (i // 5) * 480 + 54
        panel.paste(d[f].resize((234, 416)), (x, y))
        draw.text(
            (x, y + 420),
            s["id"] + "   " + str(s["start"]) + "–" + str(s["end"]),
            font=font(17),
            fill="#f5d5ab",
        )
    imgs.append(panel)
imgs[0].save(story / "Illustrated.pdf", save_all=True, append_images=imgs[1:], quality=95, resolution=144)
# All editorial excerpts come directly from the full-size current cut.
for title,a,z in [("clip",0,150),("response",418,508),("idea",673,777),
                  ("lunch",1108,1232),("pocket",1268,1341),("confidence",1501,1729)]:
    sp.run(["ffmpeg","-v","error","-y","-ss",str(a/30),"-i",src,
            "-t",str((z-a)/30),"-vf","scale=360:640","-c:v","libx264","-crf","15",
            "-pix_fmt","yuv420p","-colorspace","bt709","-color_trc","bt709",
            "-color_primaries","bt709","-color_range","tv","-c:a","aac","-b:a","256k",
            "-movflags","faststart",comp/(title+".mp4")],check=True)
