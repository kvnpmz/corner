"""Compare the same frame in two decodes. The draft column is enlarged twofold."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json, hashlib

base = Path("out/part9")
rev = base / "candidate.mp4" if (base / "candidate.mp4").exists() else Path("out/part9.mp4")
draft = base / "early/workprint.mp4"
for d, movie in [(base, rev), (base / "early", draft)]:
    assert (
        json.load(open(d / "detail/frames.json"))["sha256"] == hashlib.sha256(movie.read_bytes()).hexdigest()
    )
font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 23)
shots = json.load(open("part9/shots.json"))["shots"]
for title, keys in [
    ("revision", ["arrival", "survey", "book", "sisters", "eat", "give", "remember", "weight", "find"]),
    ("performance", ["heart", "held", "meet"]),
]:
    page = Image.new("RGB", (1746, (len(keys) // 3) * 554 + 22), "#13262e")
    draw = ImageDraw.Draw(page)
    for i, k in enumerate(keys):
        s = next(x for x in shots if x["id"] == k)
        f = (s["start"] + s["end"]) // 2 if k != "meet" else s["end"] - 1
        x = 20 + 577 * (i % 3)
        y = 15 + 554 * (i // 3)
        draw.text(
            (x, y), f"{f:04d}   {k.upper()}   /   EARLY   •   NOW", font=font, fill="#ffda99"
        )
        for j, src in enumerate([base / "early", base]):
            page.paste(
                Image.open(src / "detail" / f"{f:04}.png").resize((279, 496), Image.Resampling.LANCZOS),
                (x + 283 * j, y + 38),
            )
    page.save(base / "comparisons" / (title + ".jpg"), quality=96, subsampling=0)
