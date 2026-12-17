"""Build captions from the exact event samples and the illustrated shot list from the decode."""

from pathlib import Path as P
from PIL import Image, ImageDraw, ImageFont
import textwrap, json, sys

base = P("out/part12")


def captions():
    def stamp(t):
        m = round(t / 48)
        return f"00:{m // 60000:02}:{m // 1000 % 60:02},{m % 1000:03}"

    rows = []
    for i, e in enumerate(json.load(open("part12/performance.json")), 1):
        rows.append(
            f"{i}\n{stamp(e['startSample'])} --> {stamp(e['endSample'])}\n"
            + textwrap.fill({"Y":"Mom: ","M":"Marv: ","G":"Gus: ","D":"Destiny: ","Q":"Dad: "}.get(e["speaker"],"")+e["text"], 30, break_long_words=False, break_on_hyphens=False)
        )
    (base / ("review.srt" if "--review" in sys.argv else "captions.srt")).write_text("\n\n".join(rows) + "\n")


def plates():
    pages = []
    b = json.load(open("part12/shots.json"))
    cameras = json.load(open("part12/cameras.json"))["frames"]
    lines = {e["id"]: e["text"] for e in json.load(open("part12/performance.json"))}

    def font(n, t="Sans"):
        return ImageFont.truetype("/usr/share/fonts/TTF/DejaVu" + t + ".ttf", n)

    for j, s in enumerate(b["shots"]):
        if j % 4 == 0:
            page = Image.new("RGB", (1500, 1840), "#132831")
            pages.append(page)
            d = ImageDraw.Draw(page)
            d.text((64, 46), "12    /    THE LAST TWO WORDS", fill="#ffc77a", font=font(42, "Serif-Bold"))
            d.text((1415, 54), f"THE CORNER      •      {j // 4 + 1:02}", anchor="ra", font=font(28))
        f = (s["start"] + s["end"]) // 2
        y = 154 + (j % 4) * 414
        page.paste(Image.open(base / "detail" / f"{f:04}.png").resize((216, 384)), (64, y))
        d.text(
            (324, y + 4),
            f"{j + 1:02}   {s['id'].upper()}     /     {s['start']:04} – {s['end'] - 1:04}",
            font=font(29, "Sans-Bold"),
            fill="#ffc77a",
        )
        d.text((324, y + 72), s["action"], font=font(31, "Serif"))
        d.text(
            (324, y + 138),
            "On camera   "
            + "  ".join(s["visible"])
            + "      •      Voice   "
            + ("  ".join(s["speakers"]) or "—"),
            fill="#afdfd5",
            font=font(25),
        )
        d.multiline_text(
            (324, y + 195),
            textwrap.fill(" ".join(lines[k] for k in s["lines"]), 68),
            fill="#ffe5c0",
            font=font(28, "Serif-Italic"),
        )
        d.text(
            (324, y + 339),
            "Camera   " + "   ".join(f"{v:.2f}" for v in cameras[f][1:]),
            font=font(22),
            fill="#b6c4cd",
        )
    pages[0].save(
        "part12/storyboard/Illustrated.pdf", save_all=True, append_images=pages[1:], resolution=150, quality=95
    )


if "--captions" in sys.argv or "--review" in sys.argv:
    captions()
else:
    plates()
