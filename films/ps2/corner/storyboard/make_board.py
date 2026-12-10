"""make_board.py - render the agreed Part 2 board.

The agreed board: 22 shots of 2.0-4.0 s. Every cut changes camera angle, height or lens; no two
consecutive shots share the same height+lens pair. The nine frame schematics come from
frame_sketches.py and are cropped/mirrored per lens so the framing is visible, not just written
in the caption.

usage: python3 storyboard/make_board.py storyboard/storyboard-part2.png
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

import frame_sketches as m

HERE = os.path.dirname(os.path.abspath(__file__))
FB = m.FB
F = m.F
FO = m.FO

BG, INK, DIM, DIMMER, COOL, SEP = m.BG, m.INK, m.DIM, m.DIMMER, m.COOL, m.SEP
PW, PH = 500, 281
SW, SH = m.SW, m.SH
FPS = 30

ZOOM = {20: 1.00, 24: 0.92, 28: 0.84, 32: 0.74, 35: 0.66, 40: 0.58, 50: 0.46}
YF = {"LOW": 0.78, "EYE": 0.50, "HIGH": 0.18}

SHOTS = [
    ("01", "THE CLUB", 0.0, 3.2, m.s1, 20, "LOW", False, "MARV",
     ["MARV: Every man in this town is going to the club."],
     "Low dash-cam. He sets up the whole town as the enemy."),
    ("02", "CASH", 3.2, 2.0, m.s2, 28, "HIGH", False, "MARV",
     ["MARV: To throw cash at dancers."],
     "From above. The thing he says he will not do."),
    ("03", "NOT ME", 5.2, 3.2, m.s2, 35, "EYE", False, "MARV",
     ["MARV: Not me. I'm finding the love of my life."],
     "The claim, in full. He says it to a friend going to the same place."),
    ("04", "HER NAME", 8.4, 2.0, m.s3, 40, "LOW", False, "GUS",
     ["GUS: What's her name?"],
     "Tight on Gus. The obvious question, asked flatly."),
    ("05", "NOT YET", 10.4, 2.0, m.s2, 50, "HIGH", False, "MARV",
     ["MARV: I don't know her yet."],
     "Very tight. No metaphor, no puzzle — just the facts."),
    ("06", "DRIVING", 12.4, 2.2, m.s3, 24, "EYE", True, "GUS",
     ["GUS: So we're driving to a strip club"],
     "Mirrored. He starts repeating Marv's words back at him."),
    ("07", "A WOMAN", 14.6, 2.2, m.s3, 35, "LOW", False, "GUS",
     ["GUS: to meet a woman you don't know."],
     "Same thought, new angle. The sentence finishes itself."),
    ("08", "DIFFERENT", 16.8, 2.8, m.s2, 28, "EYE", False, "MARV",
     ["MARV: I'm not throwing cash. Love. That's different."],
     "His one defence, said out loud so Gus can demolish it."),
    ("09", "THE BET", 19.6, 3.2, m.s4, 40, "HIGH", False, "MARV",
     ["MARV: Twenty says I don't spend a dollar in there."],
     "He changes the subject to a bet. Friends, after work. No fare."),
    ("10", "DONE", 22.8, 2.0, m.s3, 50, "EYE", False, "GUS",
     ["GUS: Done."],
     "One word. He already knows how this ends."),
    ("11", "ARRIVAL", 24.8, 2.4, m.s5, 28, "LOW", False, "—",
     ["tyres · engine · engine OFF", "no dialogue"],
     "Grounded wide. The lot they both said they were going to."),
    ("12", "FOR LOVE", 27.2, 2.8, m.s6, 32, "EYE", False, "MARV",
     ["MARV: I'm only here for love.", "GUS: Sure."],
     "Through the open window. Marv is already out; Gus stays at the wheel."),
    ("13", "LAST TRY", 30.0, 3.4, m.s7, 35, "LOW", False, "MARV",
     ["MARV: You know, the love of my life might be in there."],
     "Up at him from the ground. The neon is his only light."),
    ("14", "SHE'S NOT", 33.4, 2.0, m.s8, 50, "HIGH", True, "GUS",
     ["GUS: She's not."],
     "Mirrored, from the car. No pause, no kindness."),
    ("15", "HOW", 35.4, 2.0, m.s7, 24, "EYE", True, "MARV",
     ["MARV: How do you know?"],
     "Off-axis at the door. He genuinely does not know."),
    ("16", "TWELVE", 37.4, 3.8, m.s8, 20, "LOW", False, "GUS",
     ["GUS: Because I said that. In a parking lot just like this."],
     "Wide, low, held. The film turns here, and he is not smiling."),
    ("17", "COURT DATE", 41.2, 4.0, m.s8, 35, "EYE", True, "GUS",
     ["GUS: Twelve years ago. I came out with a bar tab",
      "and a court date."],
     "The weird line, said completely flat. Nothing is explained."),
    ("18", "GO ON", 45.2, 2.0, m.s8, 40, "HIGH", False, "GUS",
     ["GUS: Go on, then."],
     "He does not follow him in yet. He waits."),
    ("19", "OUT", 47.2, 2.2, m.s7, 28, "EYE", True, "BOTH",
     ["street · radio"],
     "Both are already out of the car, standing at the kerb. The radio still plays. They look at the club."),
    ("20", "SLAM", 49.4, 2.2, m.s6, 24, "LOW", False, "GUS",
     ["car door slam"],
     "Gus swings the car door shut. The slam kills the radio. Both turn toward the club."),
    ("21", "INSIDE", 51.6, 2.2, m.s7, 35, "HIGH", True, "BOTH",
     ["club door · room tone"],
     "From inside the club: their backs in the doorway, the door swinging shut behind them."),
    ("22", "DIAL", 53.8, 2.2, m.s9, 50, "EYE", False, "—",
     ["silence"],
     "Close on the car radio dial in the empty car, lit. Last frames black. Loops into shot 01."),
]

def pchip(d, text, x, y, fill=INK, size=16):
    f = ImageFont.truetype(FB, size)
    w = d.textlength(text, font=f) + 16
    d.rounded_rectangle([x, y, x + w, y + size + 12], radius=5, fill=(8, 10, 14),
                        outline=(74, 80, 96), width=1)
    d.text((x + 8, y + 5), text, font=f, fill=fill)

def make_panel(base, lens, height, mirror, who):

    saved, m.chip = m.chip, (lambda *a, **k: None)
    try:
        im = base()
    finally:
        m.chip = saved

    z = ZOOM[lens]
    w, h = int(SW * z), int(SH * z)
    x0 = (SW - w) // 2
    y0 = int((SH - h) * YF[height])
    off_axis = ""

    flip = mirror and base not in (m.s4, m.s7)
    if mirror and not flip:
        x0 = min(SW - w, x0 + int((SW - w) * 0.55))
        off_axis = " · off-axis"
    im = im.crop((x0, y0, x0 + w, y0 + h))
    if flip:
        im = ImageOps.mirror(im)
    im = im.resize((PW, PH), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    if who != "—":
        pchip(d, who, 12, 12, size=17)
    pchip(d, f"{height}  {lens}mm" + off_axis, PW - 12 - 190, 12, fill=COOL, size=15)
    return im

def wrap(d, text, font, maxw):
    return m.wrap(d, text, font, maxw)

SKETCH_NAMES = {
    m.s1: "two-shot through windscreen", m.s2: "Marv close", m.s3: "Gus close",
    m.s4: "reverse two-shot", m.s5: "lot wide", m.s6: "side-on through window",
    m.s7: "Marv at club door", m.s8: "Gus alone", m.s9: "radio dial",
}

FORMAT = {"width": 720, "height": 1280, "orientation": "vertical",
          "platform": "YouTube Shorts", "hard_limit_seconds": 60}
CHARACTERS = {
    "MARV": {"role": "the romantic", "relationship": "friend of Gus, coworker, passenger",
             "position_in_car": "left in the two-shot", "rim_light": "amber",
             "model_dir": "characters/marv"},
    "GUS": {"role": "the witness", "relationship": "friend of Marv, coworker, driver",
            "position_in_car": "right in the two-shot", "rim_light": "cool blue",
            "model_dir": "characters/gus"},
}
CONTINUITY = {
    "setting": "friends leaving work, driving to the strip club together",
    "no_fare": True,
    "bet": "Twenty dollars says Marv does not spend a dollar inside. Gus says 'Done.'",
    "marv_goes_inside": True,
    "both_go_inside": True,
    "not_in_story": ["bank teller", "lanyard", "forty-one weeks",
                     "For the money / For the day", "Same speech. Different jacket / You're all jackets",
                     "paid driver / Uber", "I'm only using the bathroom"],
    "loop": "last frame of shot 22 cuts to first frame of shot 01",
}
MUSIC = {
    "file": "audio/music/neon_drive_bed.wav",
    "source": "diegetic (car radio)",
    "in_s": 0.0,
    "out_s": 50.4,
    "stop": "hard cut on the slam in shot 20",
    "gain_db": 0,
    "duck_db": -6,
    "fade_in_s": 0.0,
    "fade_out_s": 0.0,
    "loop": False,
}

ASSETS = {
    "01": "audio/vo/marv_take.wav", "02": "audio/vo/marv_take.wav",
    "03": "audio/vo/marv_take.wav", "04": "audio/vo/gus_take.wav",
    "05": "audio/vo/marv_take.wav", "06": "audio/vo/gus_take.wav",
    "07": "audio/vo/gus_take.wav", "08": "audio/vo/marv_take.wav",
    "09": "audio/vo/marv_take.wav", "10": "audio/vo/gus_take.wav",
    "11": "audio/sfx/engine.wav", "12": "audio/vo/marv_take.wav",
    "13": "audio/vo/marv_take.wav", "14": "audio/vo/gus_take.wav",
    "15": "audio/vo/marv_take.wav", "16": "audio/vo/gus_take.wav",
    "17": "audio/vo/gus_take.wav", "18": "audio/vo/gus_take.wav",
    "19": "audio/sfx/street.wav", "20": "audio/sfx/slam.wav",
    "21": "audio/sfx/street.wav", "22": "silence",
}

CUT_RULES = [
    "every shot is between 2.0 and 4.0 seconds",
    "every cut changes camera angle, height or lens",
    "no two consecutive shots share the same height and lens pair",
    "50mm is reserved for punchlines",
    "no title card - shot 22 loops into shot 01",
]

SFX_WORDS = {"tyres", "engine", "engine OFF", "radio", "click", "silence",
             "room tone", "footsteps", "club door"}

def parse_audio(sound):
    """Split a shot's sound into TTS dialogue and everything else (sfx / silence)."""
    dialogue, sfx = [], []
    for raw in sound:
        for piece in raw.split(" · "):
            piece = piece.strip()
            if not piece or piece.startswith("—") or piece == "no dialogue":
                continue
            if piece in SFX_WORDS:
                sfx.append(piece)
                continue
            if ": " in piece:
                head, tail = piece.split(": ", 1)
                if head in ("MARV", "GUS", "GUS (o.s.)"):
                    line = {"speaker": head.replace(" (o.s.)", ""), "text": tail}
                    if "(o.s.)" in head:
                        line["offscreen"] = True
                    dialogue.append(line)
                    continue
            if dialogue and piece[0].islower():
                dialogue[-1]["text"] += " " + piece
            else:
                sfx.append(piece)
    return {"dialogue": dialogue, "sfx": sfx}

def shot_to_json(s):
    n, name, start, dur, base, lens, height, mirror, who, sound, why = s
    camera = {"height": height, "lens_mm": lens, "mirrored": mirror,
              "sketch": SKETCH_NAMES[base]}
    if mirror and base in (m.s4, m.s7):
        camera["off_axis"] = True
    return {
        "id": n, "name": name, "start_s": start, "duration_s": dur,
        "frames": round(dur * FPS), "camera": camera,
        "asset": ASSETS[n],
        "audio": parse_audio(sound),
        "note": why,
    }

def emit_json():
    data = {
        "film": "The Corner - Part 2", "title": "You're All Jackets",
        "status": "agreed board", "fps": FPS,
        "frames": int(round(sum(s[3] for s in SHOTS) * FPS)),
        "runtime_seconds": sum(s[3] for s in SHOTS),
        "format": FORMAT,
        "files": {"board_image": "storyboard.png",
                  "written_board": "STORYBOARD.md",
                  "generator": "make_board.py", "sketch_library": "frame_sketches.py"},
        "characters": CHARACTERS, "continuity": CONTINUITY,
        "music": MUSIC,
        "cut_rules": CUT_RULES, "shot_count": len(SHOTS),
        "shots": [shot_to_json(s) for s in SHOTS],
    }
    path = os.path.join(HERE, "storyboard.json")
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"wrote {path}  {len(SHOTS)} shots")

def build(out_path):
    M, COLW, GAPX, GAPY = 40, 500, 30, 24
    f_title = ImageFont.truetype(FB, 50)
    f_sub = ImageFont.truetype(F, 21)
    f_head = ImageFont.truetype(FB, 23)
    f_meta = ImageFont.truetype(F, 15)
    f_body = ImageFont.truetype(F, 16)
    f_why = ImageFont.truetype(FO, 15)
    f_tl = ImageFont.truetype(FB, 15)
    f_tls = ImageFont.truetype(F, 13)

    sheet_w = M * 2 + COLW * 4 + GAPX * 3
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    blocks = []
    for s in SHOTS:
        tc = f'{s[2]:04.1f}'
        rev = " · mirrored" if (s[7] and s[4] not in (m.s4, m.s7)) else (
              " · off-axis" if s[7] else "")
        cam = [f'{s[6]} ANGLE · {s[5]}mm' + rev]
        snd = []
        for line in s[9]:
            snd += wrap(probe, line, f_body, COLW)
        why = wrap(probe, s[10], f_why, COLW)
        h = 32 + len(cam) * 19 + 6 + len(snd) * 21 + 6 + len(why) * 19
        blocks.append(dict(tc=tc, cam=cam, snd=snd, why=why, h=h))

    rows = 6
    rowhs = []
    for r in range(rows):
        hs = [blocks[r * 4 + c]["h"] for c in range(4) if r * 4 + c < len(blocks)]
        rowhs.append(PH + (max(hs) if hs else 120) + GAPY)

    header_h, timeline_h = 190, 175
    sheet_h = header_h + sum(rowhs) + timeline_h + M
    img = Image.new("RGB", (sheet_w, sheet_h), BG)
    d = ImageDraw.Draw(img)

    d.text((M, 36), "PART 2 — STORYBOARD  ·  22 SHOTS", font=f_title, fill=INK)
    d.text((M, 96), "Same action, same dialogue. Every shot is 2.0–3.8 s and every cut changes "
                    "the angle, the height or the lens.", font=f_sub, fill=DIM)
    d.text((M, 132), "56.0 s  ·  1680 frames @ 30 fps  ·  MARV = passenger (left in the car)  ·  "
                    "GUS = friend and driver", font=f_meta, fill=DIMMER)
    d.line([M, header_h - 26, sheet_w - M, header_h - 26], fill=SEP, width=2)

    for i, (s, b) in enumerate(zip(SHOTS, blocks)):
        cx = M + (i % 4) * (COLW + GAPX)
        ry = header_h + sum(rowhs[:i // 4])
        art = make_panel(s[4], s[5], s[6], s[7], s[8])
        img.paste(art, (cx, ry))
        d.rectangle([cx, ry, cx + PW - 1, ry + PH - 1], outline=(52, 58, 72), width=1)

        y = ry + PH + 10
        d.text((cx, y), f'{s[0]}  {s[1]}', font=f_head, fill=INK)
        tag = f'{b["tc"]}  ·  {s[3]:.1f}s  ·  {round(s[3] * 30)}f'
        d.text((cx + COLW - d.textlength(tag, font=f_meta), y + 6), tag, font=f_meta, fill=DIMMER)
        y += 32
        for line in b["cam"]:
            d.text((cx, y), line, font=f_meta, fill=COOL)
            y += 19
        y += 6
        for line in b["snd"]:
            d.text((cx, y), line, font=f_body, fill=(216, 213, 205))
            y += 21
        y += 6
        for line in b["why"]:
            d.text((cx, y), line, font=f_why, fill=DIMMER)
            y += 19

    cx = M + 2 * (COLW + GAPX)
    ry = header_h + sum(rowhs[:5])
    d.rounded_rectangle([cx, ry, cx + PW, ry + 150], radius=12, fill=(20, 24, 32),
                        outline=(60, 68, 84), width=2)
    d.text((cx + 20, ry + 16), "CUT RULES", font=f_head, fill=INK)
    for j, line in enumerate([
        "No shot under 2 s or over 4 s.",
        "No two cuts share a height + lens pair.",
        "Every line is plain English. No metaphor.",
        "Extreme lenses (50mm) only on a punchline.",
    ]):
        d.text((cx + 20, ry + 52 + j * 23), line, font=f_meta, fill=DIM)

    ty = header_h + sum(rowhs)
    d.line([M, ty + 4, sheet_w - M, ty + 4], fill=SEP, width=2)
    d.text((M, ty + 18), "TIMELINE", font=f_meta, fill=DIMMER)
    bx0, bx1 = M, sheet_w - M
    total = sum(s[3] for s in SHOTS)
    x = bx0
    for i, s in enumerate(SHOTS):
        w = (bx1 - bx0) * s[3] / total
        col = (40, 46, 60) if i % 2 == 0 else (48, 55, 72)
        if s[4] in (m.s5, m.s6, m.s7):
            col = (66, 40, 68)
        d.rectangle([x, ty + 48, x + w - 2, ty + 102], fill=col)
        if w > 44:
            d.text((x + 6, ty + 54), s[0], font=f_tl, fill=INK)
            d.text((x + 6, ty + 76), f"{s[3]:.1f}s", font=f_tls, fill=DIM)
        x += w
    my = ty + 128
    d.text((M, my), "MUSIC", font=f_meta, fill=DIMMER)
    bx = M + 72
    bw = (bx1 - bx0) * MUSIC["out_s"] / total
    d.rectangle([bx, my + 1, bx + bw, my + 17], fill=(78, 54, 40))
    d.line([bx + bw, my - 2, bx + bw, my + 20], fill=(226, 120, 96), width=3)
    d.rectangle([bx + bw + 2, my + 1, bx1, my + 17], fill=(34, 36, 44))
    d.text((bx + 8, my + 1),
           f'{os.path.basename(MUSIC["file"])} — {MUSIC["source"]} · duck {MUSIC["duck_db"]} dB · {MUSIC["stop"]}',
           font=f_tls, fill=INK)
    d.text((M, my + 28), "grey = INT car   ·   purple = EXT   ·   S11 and S19–S22 have no dialogue   ·   "
                         "S22 loops back to S01", font=f_meta, fill=DIMMER)

    img.save(out_path)
    print(f"wrote {out_path}  {img.size[0]}x{img.size[1]}  {len(SHOTS)} shots")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "storyboard-part2.png")
    build(out)
    emit_json()
