"""make_sheet.py - render the Part 2 storyboard as a single portrait board image.

Nine panels (3x3) in the film's night palette. Each panel is a schematic of the frame plus the
timecode, the camera, the dialogue and the reason the shot exists; a proportional timeline strip
runs along the bottom. Arrows are drawn at 1x on top of each panel so they stay crisp.

usage: python3 storyboard/make_sheet.py storyboard/storyboard-part2.png
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/TTF"
F = os.path.join(FD, "DejaVuSans.ttf")
FB = os.path.join(FD, "DejaVuSans-Bold.ttf")
FO = os.path.join(FD, "DejaVuSans-Oblique.ttf")

BG = (10, 12, 16)
INK = (234, 231, 223)
DIM = (140, 149, 164)
DIMMER = (96, 104, 118)
COOL = (132, 162, 206)
SEP = (38, 44, 55)

FIG = (92, 102, 120)
FIG_KEY = (9, 11, 16)
FIG_NEAR = (44, 51, 64)

PW, PH = 500, 281
SS = 2
SW, SH = PW * SS, PH * SS

def vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(SH):
        t = y / (SH - 1)
        d.line([0, y, SW, y], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return img

def glow(img, fn, blur=34):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov))
    ov = ov.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def chip(d, text, x, y):
    """name label drawn in sketch coordinates, so nobody has to guess who is who."""
    f = ImageFont.truetype(FB, 34)
    w = d.textlength(text, font=f) + 28
    d.rounded_rectangle([x, y, x + w, y + 52], radius=10, fill=(8, 10, 14),
                        outline=(76, 82, 98), width=2)
    d.text((x + 14, y + 5), text, font=f, fill=(236, 233, 224))

def head(d, x, y, r, fill=FIG, rim=None, rimw=10, side=1):
    box = [x - r, y - r * 1.18, x + r, y + r * 0.80]
    d.ellipse(box, fill=fill, outline=FIG_KEY, width=3)
    d.rectangle([x - r * 0.42, y + r * 0.60, x + r * 0.42, y + r * 1.15],
                fill=fill, outline=FIG_KEY, width=3)
    if rim:
        d.arc(box, 105 if side > 0 else 255, 255 if side > 0 else 105, fill=rim, width=rimw)

def shoulders(d, x, y, w, h, fill=FIG):
    d.rounded_rectangle([x - w // 2, y, x + w // 2, y + h], radius=w // 3,
                        fill=fill, outline=FIG_KEY, width=3)

def s1():
    img = vgrad(Image.new("RGB", (SW, SH)), (34, 40, 54), (18, 22, 31))
    d = ImageDraw.Draw(img)
    for i in range(6):
        d.rectangle([54 + i * 158, 86, 140 + i * 158, 214], fill=(44, 51, 67))
    img = glow(img, lambda g: (
        g.ellipse([770, 30, 950, 210], fill=(255, 172, 92, 105)),
        g.ellipse([90, 110, 250, 270], fill=(120, 150, 200, 70))), 48)
    d = ImageDraw.Draw(img)
    d.rectangle([0, SH * 0.71, SW, SH], fill=(9, 11, 16))
    d.line([0, SH * 0.71, SW, SH * 0.71], fill=(64, 71, 88), width=5)
    d.rounded_rectangle([26, 22, SW - 26, SH * 0.80], radius=56, outline=(78, 86, 104), width=8)
    d.rounded_rectangle([SW / 2 - 72, 34, SW / 2 + 72, 76], radius=12, fill=(11, 13, 19))

    for x in (SW * 0.31, SW * 0.69):
        shoulders(d, x, SH * 0.60, 220, 160)
        head(d, x, SH * 0.49, 66)
    d.arc([SW * 0.31 - 80, SH * 0.49 - 96, SW * 0.31 + 80, SH * 0.49 + 60],
          205, 335, fill=(244, 186, 128), width=10)
    d.arc([SW * 0.69 - 80, SH * 0.49 - 96, SW * 0.69 + 80, SH * 0.49 + 60],
          210, 330, fill=(150, 186, 232), width=9)
    chip(d, "MARV", int(SW * 0.31) - 48, SH - 82)
    chip(d, "GUS", int(SW * 0.69) - 42, SH - 82)
    return img

def s2():
    img = vgrad(Image.new("RGB", (SW, SH)), (30, 36, 48), (14, 17, 24))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SW * 0.29, SH], fill=(40, 47, 63))
    d.rectangle([SW * 0.29 - 12, 0, SW * 0.29 + 8, SH], fill=(7, 8, 12))
    img = glow(img, lambda g: g.ellipse([-110, 40, 230, 440], fill=(255, 186, 110, 135)), 62)
    d = ImageDraw.Draw(img)
    shoulders(d, SW * 0.62, SH * 0.76, 500, 220)
    head(d, SW * 0.62, SH * 0.48, 152, rim=(255, 198, 132), rimw=15, side=-1)
    chip(d, "MARV", 44, 38)
    return img

def s3():
    img = vgrad(Image.new("RGB", (SW, SH)), (28, 34, 46), (13, 16, 22))
    d = ImageDraw.Draw(img)
    for i in range(6):
        y = SH * 0.16 + i * 28
        d.line([SW * 0.60, y, SW * 0.60 + 110, y + 20], fill=(38, 45, 60), width=7)
    img = glow(img, lambda g: (
        g.ellipse([SW * 0.72, 20, SW * 0.98, 200], fill=(255, 200, 140, 110)),
        g.ellipse([-20, 250, 190, 440], fill=(120, 150, 200, 65))), 54)
    d = ImageDraw.Draw(img)
    shoulders(d, SW * 0.40, SH * 0.78, 520, 230)
    head(d, SW * 0.40, SH * 0.48, 152, rim=(168, 196, 236), rimw=14, side=1)
    d.arc([SW * 0.56, SH * 0.60, SW * 1.04, SH * 1.14], 190, 350, fill=(74, 82, 100), width=18)
    chip(d, "GUS", 44, 38)
    return img

def s4():
    img = vgrad(Image.new("RGB", (SW, SH)), (30, 35, 47), (13, 15, 21))
    d = ImageDraw.Draw(img)
    img = glow(img, lambda g: g.ellipse([SW * 0.58, 10, SW * 0.88, 190],
                                        fill=(214, 112, 172, 85)), 52)
    d = ImageDraw.Draw(img)
    d.polygon([(0, SH), (0, SH * 0.40), (SW * 0.31, SH * 0.56), (SW * 0.35, SH)],
              fill=FIG_NEAR, outline=FIG_KEY)
    d.arc([SW * 0.01, SH * 0.50, SW * 0.45, SH * 1.08], 200, 10, fill=(58, 64, 80), width=20)
    shoulders(d, SW * 0.76, SH * 0.70, 340, 200)
    head(d, SW * 0.76, SH * 0.44, 108, rim=(240, 92, 172), rimw=11, side=1)
    d.polygon([(SW * 0.50, SH * 0.60), (SW * 0.65, SH * 0.56),
               (SW * 0.67, SH * 0.68), (SW * 0.52, SH * 0.72)],
              fill=(126, 152, 122))
    d.text((SW * 0.545, SH * 0.585), "20", font=ImageFont.truetype(FB, 30), fill=(28, 44, 28))
    chip(d, "MARV", 44, 38)
    return img

def s5():
    img = vgrad(Image.new("RGB", (SW, SH)), (13, 16, 26), (17, 15, 20))
    d = ImageDraw.Draw(img)
    for i in range(10):
        d.rectangle([0, SH * 0.55 - i * 6, SW, SH * 0.57 - i * 6],
                    fill=(22 + i * 3, 21 + i * 2, 30 + i))
    d.rectangle([0, SH * 0.55, SW, SH], fill=(15, 15, 19))
    d.line([0, SH * 0.55, SW, SH * 0.55], fill=(44, 44, 54), width=3)
    for i in range(5):
        d.line([-220 + i * 300, SH, 340 + i * 130, SH * 0.56], fill=(32, 33, 42), width=4)
    d.rectangle([SW * 0.60, SH * 0.08, SW, SH * 0.56], fill=(21, 23, 30))
    d.line([SW * 0.60, SH * 0.08, SW * 0.60, SH * 0.56], fill=(38, 40, 50), width=3)
    img = glow(img, lambda g: (
        g.rounded_rectangle([SW * 0.66, SH * 0.16, SW * 0.94, SH * 0.30], radius=10,
                            fill=(240, 64, 154, 235)),
        g.ellipse([SW * 0.42, SH * 0.47, SW * 0.47, SH * 0.53], fill=(255, 244, 210, 220)),
        g.polygon([(SW * 0.43, SH * 0.51), (SW * 0.68, SH * 0.66),
                   (SW * 0.68, SH * 0.76), (SW * 0.43, SH * 0.55)],
                  fill=(255, 238, 194, 70))), 26)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([SW * 0.66, SH * 0.16, SW * 0.94, SH * 0.30], radius=10,
                        outline=(255, 158, 214), width=3)
    d.text((SW * 0.678, SH * 0.183), "RODEO", font=ImageFont.truetype(FB, 42),
           fill=(255, 234, 246))
    d.rounded_rectangle([SW * 0.735, SH * 0.42, SW * 0.80, SH * 0.52], radius=8,
                        fill=(30, 32, 40))
    d.rounded_rectangle([SW * 0.225, SH * 0.49, SW * 0.45, SH * 0.61], radius=16,
                        fill=(26, 29, 37))
    d.line([SW * 0.56, SH * 0.08, SW * 0.56, SH * 0.56], fill=(40, 42, 52), width=7)
    return img

def s6():
    img = vgrad(Image.new("RGB", (SW, SH)), (26, 31, 42), (13, 15, 20))
    d = ImageDraw.Draw(img)
    d.rectangle([0, SH * 0.66, SW, SH], fill=(16, 16, 21))
    img = glow(img, lambda g: (
        g.ellipse([SW * 0.48, 0, SW * 0.88, 150], fill=(234, 70, 160, 95)),
        g.rectangle([SW * 0.62, SH * 0.22, SW * 0.82, SH * 0.50],
                    fill=(255, 176, 120, 80))), 52)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([SW * 0.30, SH * 0.40, SW * 0.92, SH * 0.66], radius=28,
                        fill=(31, 35, 46))
    d.polygon([(SW * 0.40, SH * 0.40), (SW * 0.56, SH * 0.24),
               (SW * 0.74, SH * 0.24), (SW * 0.82, SH * 0.40)], fill=(31, 35, 46))
    d.ellipse([SW * 0.40, SH * 0.60, SW * 0.50, SH * 0.72], fill=(10, 11, 15))
    d.ellipse([SW * 0.76, SH * 0.60, SW * 0.86, SH * 0.72], fill=(10, 11, 15))
    d.polygon([(SW * 0.42, SH * 0.40), (SW * 0.20, SH * 0.26),
               (SW * 0.14, SH * 0.44), (SW * 0.38, SH * 0.53)],
              fill=(48, 54, 70))
    d.polygon([(SW * 0.23, SH * 0.29), (SW * 0.37, SH * 0.31),
               (SW * 0.37, SH * 0.41), (SW * 0.22, SH * 0.38)],
              fill=(96, 104, 124))
    shoulders(d, SW * 0.10, SH * 0.36, 96, 190)
    head(d, SW * 0.10, SH * 0.31, 32, rim=(226, 62, 150), rimw=6, side=1)
    chip(d, "MARV", 42, 36)
    return img

def s7():
    img = vgrad(Image.new("RGB", (SW, SH)), (26, 29, 38), (12, 13, 18))
    d = ImageDraw.Draw(img)
    for i in range(7):
        d.line([0, 26 + i * 48, SW, 26 + i * 48], fill=(24, 27, 35), width=6)
    d.rectangle([SW * 0.16, SH * 0.26, SW * 0.54, SH], fill=(8, 9, 13))
    img = glow(img, lambda g: (
        g.rounded_rectangle([SW * 0.54, SH * 0.05, SW * 0.80, SH * 0.21], radius=8,
                            fill=(240, 64, 154, 245)),
        g.rectangle([SW * 0.18, SH * 0.30, SW * 0.52, SH * 0.98],
                    fill=(255, 170, 110, 80))), 34)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([SW * 0.54, SH * 0.05, SW * 0.80, SH * 0.21], radius=8,
                        outline=(255, 162, 216), width=3)
    d.text((SW * 0.548, SH * 0.078), "RODEO", font=ImageFont.truetype(FB, 42),
           fill=(255, 236, 248))
    shoulders(d, SW * 0.35, SH * 0.58, 240, 240)
    head(d, SW * 0.35, SH * 0.42, 80, rim=(255, 172, 122), rimw=11, side=1)
    d.line([SW * 0.45, SH * 0.68, SW * 0.545, SH * 0.615], fill=FIG, width=28)
    d.ellipse([SW * 0.525, SH * 0.575, SW * 0.565, SH * 0.645], fill=FIG)
    chip(d, "MARV", 40, 36)
    return img

def s8():
    img = vgrad(Image.new("RGB", (SW, SH)), (26, 31, 43), (11, 13, 19))
    d = ImageDraw.Draw(img)
    img = glow(img, lambda g: g.rounded_rectangle(
        [SW * 0.28, SH * 0.06, SW * 0.74, SH * 0.34], radius=14,
        fill=(236, 66, 154, 145)), 48)
    d = ImageDraw.Draw(img)
    d.rectangle([0, SH * 0.60, SW, SH], fill=(9, 10, 14))
    d.arc([SW * 0.06, SH * 0.60, SW * 0.94, SH * 1.28], 200, 340, fill=(56, 62, 78), width=20)
    shoulders(d, SW * 0.50, SH * 0.76, 360, 210)
    head(d, SW * 0.50, SH * 0.42, 100, rim=(226, 62, 150), rimw=10, side=1)
    chip(d, "GUS", 42, 36)
    return img

def s9():
    img = vgrad(Image.new("RGB", (SW, SH)), (18, 21, 30), (8, 9, 13))
    d = ImageDraw.Draw(img)
    d.rectangle([0, SH * 0.30, SW, SH], fill=(15, 17, 23))
    d.line([0, SH * 0.30, SW, SH * 0.30], fill=(34, 38, 50), width=5)
    for i, h in enumerate([44, 92, 138, 178, 214, 178, 124, 78, 46]):
        x = 84 + i * 76
        d.rectangle([x, SH * 0.52 - h, x + 24, SH * 0.52 + h // 2], fill=(30, 34, 46))
    img = glow(img, lambda g: g.ellipse([520, 70, 940, 440], fill=(255, 182, 96, 130)), 62)
    d = ImageDraw.Draw(img)
    d.ellipse([640, 180, 900, 440], fill=(24, 26, 35), outline=(84, 90, 108), width=8)
    d.line([770, 310, 770, 220], fill=(226, 62, 150), width=16)
    d.rounded_rectangle([SW * 0.80, SH * 0.24, SW, SH], radius=6, fill=(4, 4, 6))
    return img

PANELS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]

ARROWS = [
    [[(34, 44), (86, 74)]],
    [[(120, 60), (188, 104)]],
    [[(286, 112), (330, 98)]],
    [[(276, 196), (316, 174)]],
    [[(404, 132), (318, 118)]],
    [[(196, 112), (128, 128)]],
    [],
    [],
    [[(432, 106), (474, 122)]],
]

SHOTS = [
    dict(n="01", name="CLAIM", tc="0:00.0", dur="3.4s", frames="102",
         cam="INT car · through the windscreen · lens 20 · slow push in",
         sound=["MARV: Tonight's the night I find her.",
                "GUS: Mm."],
         why="Premise and the promise of a joke in four seconds. The push makes them lean in "
             "before they know why."),
    dict(n="02", name="EVIDENCE", tc="0:03.4", dur="15.0s", frames="450",
         cam="INT car · Marv 3/4 · lens 20, cutting wider to 24 at +6.4s",
         sound=["MARV: The last one worked at the bank. Every Friday",
                "she said, have a nice day, Marv.",
                "GUS: She has to say that.",
                "MARV: Not like that, she doesn't.",
                "MARV: I went through it forty-one weeks in a row.",
                "GUS: For the money.",
                "MARV: For the day."],
         why="The joke and the theme. She said a cashier's line; he heard his name in it."),
    dict(n="03", name="VERDICT", tc="0:18.4", dur="10.0s", frames="300",
         cam="INT car · Gus close · lens 20 · he turns his head once, on \u201cFour.\u201d",
         sound=["GUS: How many guys said that to me tonight?",
                "MARV: What?",
                "GUS: Four. Same speech. Different jacket.",
                "MARV: I'm not a jacket.",
                "GUS: You're all jackets."],
         why="The turn. One head turn is the only animation the shot needs."),
    dict(n="04", name="BET", tc="0:28.4", dur="4.5s", frames="135",
         cam="INT car · reverse, over Gus's shoulder · lens 24",
         sound=["MARV: Twenty dollars says I don't end up there.",
                "MARV: That's not the point.",
                "GUS: It never is."],
         why="He pays in advance. The joke needs no explanation."),
    dict(n="05", name="ARRIVAL", tc="0:32.9", dur="5.0s", frames="150",
         cam="EXT lot · wide, low · lens 28 · no dialogue",
         sound=["tyres on gravel · engine",
                "engine OFF at +4.2s · neon buzz · muffled song"],
         why="The place he said he would not be. The only shot with no talking, and the "
             "loudest in the film."),
    dict(n="06", name="LIE", tc="0:37.9", dur="4.2s", frames="126",
         cam="EXT · side-on, through the open window · lens 32",
         sound=["MARV: I'm only going in to use the bathroom.",
                "GUS: Sure."],
         why="The lie, said out loud, to a man who has heard it four times tonight."),
    dict(n="07", name="LAST TRY", tc="0:42.1", dur="5.5s", frames="165",
         cam="EXT · Marv at the door, under the sign · lens 35",
         sound=["MARV: You know, the love of my life might be in there.",
                "GUS (o.s.): She's not.",
                "MARV: How do you know?"],
         why="Builds the question. Hold on his face: he genuinely does not know."),
    dict(n="08", name="ANSWER", tc="0:47.6", dur="5.5s", frames="165",
         cam="INT car · Gus alone in the driver's seat · lens 20",
         sound=["GUS: Because I gave that speech in this car twelve years ago."],
         why="Reframes the film. He was never cruel; he was kind, in the only way he can be."),
    dict(n="09", name="MUSIC", tc="0:53.1", dur="2.9s", frames="87",
         cam="INT car · close on the hand on the dial · lens 20, then black",
         sound=["the song, clear, for one second",
                "click · silence"],
         why="The button. It was a love song the whole time, and he shuts it off."),
]

def arrow(d, pts, col=(236, 233, 224), w=3, head=13):
    if len(pts) < 2:
        return
    d.line(pts, fill=col, width=w)
    ang = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    for s in (0.5, -0.5):
        a = ang + math.pi + s * 0.42
        d.line([pts[-1], (pts[-1][0] + head * math.cos(a),
                          pts[-1][1] + head * math.sin(a))], fill=col, width=w)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def build(out_path):
    M = 50
    COLW, GAPX = 500, 40
    GAPY = 34
    f_title = ImageFont.truetype(FB, 52)
    f_sub = ImageFont.truetype(F, 23)
    f_head = ImageFont.truetype(FB, 24)
    f_meta = ImageFont.truetype(F, 16)
    f_body = ImageFont.truetype(F, 17)
    f_why = ImageFont.truetype(FO, 16)
    f_tl = ImageFont.truetype(FB, 17)
    f_tls = ImageFont.truetype(F, 14)

    sheet_w = M * 2 + COLW * 3 + GAPX * 2

    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    blocks = []
    for s in SHOTS:
        cam = wrap(probe, s["cam"], f_meta, COLW)
        snd = []
        for line in s["sound"]:
            snd += wrap(probe, line, f_body, COLW)
        why = wrap(probe, s["why"], f_why, COLW)
        h = 34 + len(cam) * 21 + 7 + len(snd) * 23 + 7 + len(why) * 21
        blocks.append(dict(cam=cam, snd=snd, why=why, h=h))

    rowhs = [PH + max(blocks[r * 3 + c]["h"] for c in range(3)) + GAPY for r in range(3)]
    header_h = 200
    timeline_h = 190
    sheet_h = header_h + sum(rowhs) + timeline_h + M

    img = Image.new("RGB", (sheet_w, sheet_h), BG)
    d = ImageDraw.Draw(img)

    d.text((M, 40), "PART 2 \u2014 \u201cYOU\u2019RE ALL JACKETS\u201d", font=f_title, fill=INK)
    d.text((M, 106), "A man swears tonight is the night he finds love. His driver has already "
                     "heard that sentence four times tonight.",
           font=f_sub, fill=DIM)
    d.text((M, 144), "56.0 s  ·  1680 frames @ 30 fps  ·  9 shots  ·  vertical 720 × 1280  ·  "
                     "MARV (passenger)  ·  GUS (driver)",
           font=f_meta, fill=DIMMER)
    d.line([M, header_h - 30, sheet_w - M, header_h - 30], fill=SEP, width=2)

    for i, (fn, s, b) in enumerate(zip(PANELS, SHOTS, blocks)):
        cx = M + (i % 3) * (COLW + GAPX)
        ry = header_h + sum(rowhs[:i // 3])
        art = fn().resize((PW, PH), Image.LANCZOS)
        img.paste(art, (cx, ry))
        ad = ImageDraw.Draw(img)
        for pts in ARROWS[i]:
            arrow(ad, [(cx + x, ry + y) for x, y in pts])
        d.rectangle([cx, ry, cx + PW - 1, ry + PH - 1], outline=(52, 58, 72), width=1)

        y = ry + PH + 13
        d.text((cx, y), f'{s["n"]}  {s["name"]}', font=f_head, fill=INK)
        tag = f'{s["tc"]}  ·  {s["dur"]}  ·  {s["frames"]}f'
        d.text((cx + COLW - d.textlength(tag, font=f_meta), y + 7), tag, font=f_meta, fill=DIMMER)
        y += 34
        for line in b["cam"]:
            d.text((cx, y), line, font=f_meta, fill=COOL)
            y += 21
        y += 7
        for line in b["snd"]:
            d.text((cx, y), line, font=f_body, fill=(216, 213, 205))
            y += 23
        y += 7
        for line in b["why"]:
            d.text((cx, y), line, font=f_why, fill=DIMMER)
            y += 21

    ty = header_h + sum(rowhs)
    d.line([M, ty + 4, sheet_w - M, ty + 4], fill=SEP, width=2)
    d.text((M, ty + 20), "TIMELINE", font=f_meta, fill=DIMMER)

    bx0, bx1 = M, sheet_w - M
    durs = [3.4, 15.0, 10.0, 4.5, 5.0, 4.2, 5.5, 5.5, 2.9]
    total = sum(durs)
    x = bx0
    for i, (s, t) in enumerate(zip(SHOTS, durs)):
        w = (bx1 - bx0) * t / total
        col = (40, 46, 60) if i % 2 == 0 else (48, 55, 72)
        if i == 4:
            col = (66, 40, 68)
        d.rectangle([x, ty + 52, x + w - 2, ty + 112], fill=col)
        if w > 54:
            d.text((x + 9, ty + 60), s["n"], font=f_tl, fill=INK)
            d.text((x + 9, ty + 84), f"{t:.1f}s", font=f_tls, fill=DIM)
        x += w
    d.text((M, ty + 128), "blue-grey = INT car   ·   purple = EXT lot   ·   S5 carries no "
                          "dialogue   ·   S9 is the loop point",
           font=f_meta, fill=DIMMER)

    img.save(out_path)
    print(f"wrote {out_path}  {img.size[0]}x{img.size[1]}")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "storyboard-part2.png")
    build(out)
