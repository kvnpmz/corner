"""make_board.py - the Part 4 board and STORYBOARD.md from storyboard.json + shots.json.

No 3D render exists for this part yet, so the panels are schematic: every figure and prop is
projected through its own shot's camera into the panel, so the framing you see is the framing
the board asks for. Club shots get the booth and the table; every other shot gets the cabin.
When the Part 4 scene is built and rendered to part4/stills/, swap the panel source for the
stills the way Part 3's make_board.py does.

usage: python3 part4/make_board.py
"""
import json
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "storyboard", "storyboard.json")))
S = json.load(open(os.path.join(HERE, "shots.json")))
SH = B["shots"]
CAM = {s["id"]: s for s in S["shots"]}

FONT = "/usr/share/fonts/TTF/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT):
    FONT = FONTB = "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"
f_s, f_b, f_t = ImageFont.truetype(FONT, 13), ImageFont.truetype(FONTB, 15), ImageFont.truetype(FONTB, 23)

COLS, TW, TH, TXT = 6, 220, 391, 190
W = COLS * (TW + 12) + 12
rows = (len(SH) + COLS - 1) // COLS
TOP = 92
H = TOP + rows * (TH + TXT + 14) + 46
img = Image.new("RGB", (W, H), (18, 16, 20))
d = ImageDraw.Draw(img)

ABBR = {"marv": "M", "gus": "G", "destiny": "D"}
INSERTS = {"09"}
CLUB_IDS = {"01", "02", "03"}
LOT_IDS = {"04", "05", "06", "22"}
SHIRT = {"marv": (46, 44, 52), "gus": (204, 198, 188), "destiny": (196, 76, 120)}
V3 = lambda v: [float(x) for x in v]


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return [x / n for x in a]


def project(P, shot, w, h):
    """World point -> panel pixel + depth, through this shot's 720x1280 camera."""
    cam = V3(shot["cam"])
    f = unit(sub(V3(shot["tgt"]), cam))
    r = cross(f, [0, 1, 0])
    if math.sqrt(dot(r, r)) < 1e-6:
        r = [1.0, 0.0, 0.0]
    r = unit(r)
    u = cross(r, f)
    dd = sub(V3(P), cam)
    z = dot(dd, f)
    if z < 0.12:
        return None
    k = shot["lens"] / 12.0
    nx = dot(dd, r) / z * k * (w / h)
    ny = dot(dd, u) / z * k
    return (w / 2 + nx * w / 2, h / 2 - ny * h / 2), z


GLYPH = (240, 216, 156, 245)
INK = (24, 14, 22, 255)


def glyph(g, name, x, y, r):
    if name == "radio_dial":
        g.ellipse([x - r, y - r, x + r, y + r], fill=GLYPH, outline=INK, width=2)
        g.ellipse([x - r * 0.22, y - r * 0.22, x + r * 0.22, y + r * 0.22], fill=(60, 44, 60, 255), outline=INK)
        g.line([x, y - r * 0.95, x, y - r * 0.55], fill=INK, width=3)
    elif name == "mop_bucket":
        g.polygon([[x - r * 0.7, y - r * 0.3], [x + r * 0.7, y - r * 0.3],
                   [x + r * 0.5, y + r], [x - r * 0.5, y + r]], fill=(150, 154, 166, 245), outline=INK)
        g.line([x, y - r * 0.2, x + r * 0.5, y - r * 1.2], fill=INK, width=4)
        for k in (-1, 0, 1):
            g.line([x + r * 0.5, y - r * 1.2, x + r * 0.5 + k * r * 0.35, y - r * 1.5],
                   fill=(220, 216, 200, 255), width=2)
    elif name == "car_door_open":
        g.rectangle([x - r * 0.7, y - r, x + r * 0.7, y + r], fill=(120, 128, 148, 200), outline=INK, width=2)
        g.line([x - r * 0.7, y - r, x - r * 0.9, y + r], fill=INK, width=3)
    else:
        g.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], fill=GLYPH, outline=INK)


def panel(box, shot, s):
    """One schematic frame: the club booth or the car cabin, plus figures and props."""
    x0, y0 = box
    club = s["id"] in CLUB_IDS
    insert = s["id"] in INSERTS
    im = Image.new("RGB", (TW, TH), (16, 10, 20))
    g = ImageDraw.Draw(im, "RGBA")
    if club:
        for y in range(TH):
            t = y / (TH - 1)
            g.line([0, y, TW, y], fill=(int(58 - 26 * t), int(26 - 12 * t), int(66 - 30 * t)))
        floor = [project(P, shot, TW, TH) for P in
                 ([-4.5, 0, 4.5], [4.5, 0, 4.5], [4.5, 0, -4.5], [-4.5, 0, -4.5])]
        if all(floor):
            g.polygon([p[0] for p in floor], fill=(30, 14, 32, 255), outline=(60, 36, 62, 255))
        back = [project(P, shot, TW, TH) for P in
                ([-2.2, 0.0, -0.75], [2.2, 0.0, -0.75], [2.2, 1.25, -0.75], [-2.2, 1.25, -0.75])]
        if all(back):
            g.polygon([p[0] for p in back], fill=(120, 22, 60, 120))
    elif s["id"] in LOT_IDS:
        for y in range(TH):
            t = y / (TH - 1)
            g.line([0, y, TW, y], fill=(int(24 - 8 * t), int(20 - 8 * t), int(32 - 12 * t)))
        g.rectangle([0, TH * 0.70, TW, TH], fill=(18, 16, 20, 255))
        g.line([0, TH * 0.70, TW, TH * 0.70], fill=(70, 62, 52, 255), width=2)
        g.ellipse([-40, TH * 0.44, 100, TH * 0.60], fill=(255, 190, 110, 26))
    else:
        for y in range(TH):
            t = y / (TH - 1)
            g.line([0, y, TW, y], fill=(int(20 - 6 * t), int(16 - 6 * t), int(28 - 8 * t)))
        g.rectangle([0, TH * 0.16, TW, TH * 0.44], fill=(24, 26, 44, 255))
        for k in range(7):
            g.line([TW * 0.06 + k * TW * 0.14, TH * 0.42, TW * 0.02 + k * TW * 0.14, TH * 0.36],
                   fill=(120, 110, 90, 90), width=2)
        g.polygon([[0, TH * 0.16], [TW, TH * 0.16], [TW, TH * 0.30], [0, TH * 0.26]], fill=(44, 22, 34, 180))
        g.rectangle([0, TH - 26, TW, TH], fill=(26, 21, 28, 255))

    figs = []
    if not insert:
        for fg in shot["figs"]:
            hd = project([fg["pos"][0], fg.get("head", 1.22), fg["pos"][2]], shot, TW, TH)
            if hd:
                hx, hy = hd[0]
                figs.append((hd[1], hx, hy, fg))
    figs.sort(key=lambda t: -t[0])
    for z, hx, hy, fg in figs:
        s = (shot["lens"] / 12.0) / z
        r_head = min(30.0, max(7.0, 0.105 * s * TH))
        wd = r_head * 1.5
        u0 = max(1.0, min(TH - 4.0, hy + r_head * 1.05))
        u1 = max(u0 + 2.0, min(TH - 2, hy + min(150.0, max(22.0, 0.85 * s * TH))))
        g.rounded_rectangle([hx - wd, u0, hx + wd, u1], radius=int(min(wd, 24)),
                            fill=SHIRT.get(fg["who"], (84, 92, 112)) + (255,),
                            outline=(10, 10, 16, 255), width=2)
        hyy = min(max(hy, 1), TH - 1)
        g.ellipse([hx - r_head, hyy, hx + r_head, hyy + r_head * 2],
                  fill=(176, 150, 132, 255), outline=(10, 10, 16, 255), width=2)
        tag = ABBR.get(fg["who"], fg["who"][:1].upper())
        ty = min(max(hy - 1, 1), TH - 18)
        g.rectangle([hx - 9, ty, hx + 9, ty + 15], fill=(6, 8, 12))
        g.text((hx - 4, ty + 1), tag, font=f_b, fill=(255, 244, 230))

    if club:
        tbl = [project(P, shot, TW, TH) for P in
               ([-0.95, 0.78, 0.25], [0.95, 0.78, 0.25], [0.95, 0.78, 0.95], [-0.95, 0.78, 0.95])]
        if all(tbl):
            g.polygon([p[0] for p in tbl], fill=(96, 30, 52, 170), outline=(150, 44, 76, 255))

    seen = []
    for p in shot["props"]:
        pr = project(V3(p["pos"]), shot, TW, TH)
        if not pr:
            continue
        (px, py), z = pr
        if insert:
            for qx, qy in seen:
                if abs(qx - px) < 26 and abs(qy - py) < 26:
                    py -= 40
                    break
            seen.append((px, py))
            gr = int(min(58, max(20, 40 / max(z, 0.35))))
            g.ellipse([px - gr - 8, py - gr - 8, px + gr + 8, py + gr + 8], fill=(255, 236, 170, 22))
            glyph(g, p["name"], px, py - 6, gr)
        else:
            rr = 4 if z < 2.0 else 3
            g.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(232, 206, 140, 240),
                      outline=(40, 20, 24, 255))
    if insert:
        names = [p["name"].replace("_", " ") for p in shot["props"]]
        ly = TH - 12 - (16 + 15 * len(names))
        g.text((8, ly), "INSERT", font=f_b, fill=(226, 200, 140))
        yy = ly + 17
        for n in names:
            g.text((8, yy), "· " + n, font=f_s, fill=(232, 218, 176)); yy += 15

    img.paste(im, (x0, y0))
    d.rectangle([x0, y0, x0 + TW - 1, y0 + TH - 1], outline=(90, 80, 95))
    return im


d.text((14, 18), "PART 4 - THE LIFT", font=f_t, fill=(240, 230, 240))
d.text((14, 48), f"{len(SH)} shots   {B['frames']} frames   {B['seconds']:.1f} s   720x1280 @ {B['fps']} fps   "
       f"station change at {B['music']['a']['film_out_s']} s", font=f_b, fill=(196, 186, 206))
d.text((14, 68), "Schematic frames: figures and props projected through each shot's own camera. "
       "No 3D render for this part yet.", font=f_s, fill=(150, 140, 150))

for i, s in enumerate(SH):
    shot = CAM[s["id"]]
    cx, cy = 12 + (i % COLS) * (TW + 12), TOP + (i // COLS) * (TH + TXT + 14)
    panel((cx, cy), shot, s)
    y = cy + TH + 4
    d.text((cx, y), f"{s['id']} {s['name']}", font=f_b, fill=(255, 210, 120)); y += 19
    d.text((cx, y), f"{s['in_s']:.1f}s +{s['dur_s']}s ({s['frames']}f)  {s['camera']}", font=f_s, fill=(200, 200, 210)); y += 16
    poses = "  ".join(f"{ABBR[k]} {v.split('_')[0]}" for k, v in s["poses"].items()) or "insert"
    d.text((cx, y), poses, font=f_s, fill=(150, 200, 255)); y += 16
    for ln in textwrap.wrap(s["in_frame_line"], 31)[:2]:
        d.text((cx, y), ln, font=f_s, fill=(220, 220, 220)); y += 15
    dl = " / ".join(f"{x['speaker']}: {x['text']}" for x in s["audio"]["dialogue"]) or "- no dialogue -"
    for ln in textwrap.wrap(dl, 31)[:3]:
        d.text((cx, y), ln, font=f_s, fill=(255, 170, 210)); y += 15

ty0 = H - 40
d.text((14, ty0 - 14), "0 s", font=f_s, fill=(150, 140, 150))
d.text((W - 70, ty0 - 14), f"{B['seconds']:.1f} s", font=f_s, fill=(150, 140, 150))
d.line([12, ty0 + 4, W - 12, ty0 + 4], fill=(70, 60, 76))
for i, s in enumerate(SH):
    x0 = 12 + (W - 24) * s["in_frame"] / B["frames"]
    x1 = x0 + (W - 24) * s["frames"] / B["frames"]
    if s["id"] in INSERTS:
        fill = (86, 74, 40)
    elif s["id"] in CLUB_IDS:
        fill = (92, 34, 62)
    elif s["audio"]["dialogue"]:
        fill = (52, 56, 92) if i % 2 else (40, 44, 74)
    else:
        fill = (46, 46, 52)
    d.rectangle([x0 + 1, ty0, x1 - 1, ty0 + 9], fill=fill, outline=(20, 16, 26))
    if x1 - x0 > 24:
        d.text((x0 + 3, ty0 + 11), s["id"], font=f_s, fill=(196, 188, 200))
mx = 12 + (W - 24) * B["music"]["a"]["film_out_s"] / B["seconds"]
d.line([mx, ty0 - 6, mx, ty0 + 14], fill=(255, 190, 90), width=2)
d.text((mx + 4, ty0 + 16), "dial", font=f_s, fill=(255, 200, 120))

out = os.path.join(HERE, "storyboard", "storyboard-part4.png")
img.save(out)
print("board ->", out, img.size)

L = []
L.append("# STORYBOARD - Part 4: The Lift\n")
L.append(f"**{B['seconds']:.1f} s / {B['frames']} frames, {len(SH)} shots, 720x1280 at {B['fps']} fps.** "
         "Every cut changes height or lens; no two consecutive shots share both. "
         "Out of the club, into the car, one woman, two men, one favour.\n")
L.append("Board image: `storyboard-part4.png` (schematic: figures and props projected through each "
         "shot's camera). Machine-readable: `storyboard.json`. Source of both, and of the scene's "
         "`../shots.json`: `../make_shots.py`.\n")

L.append("## Story\n")
L.append("Marv, alone in the booth, shouts one word at the last lights of the club: *Romance!* The "
         "room answers. Chairs are up, the pole is dark, Destiny is in her coat with a mop bucket, and "
         "both men are still sitting there. *\"My shift's over. My ride's not coming.\"* Marv: *\"I have "
         "a car.\"* Gus: *\"It's my car.\"*\n")
L.append("At the kerb Marv holds the passenger door with the seat tipped forward. It is a coupe: whoever "
         "rides in the back gets in first, and the gentleman has just given away his seat. Gus: *\"She's "
         "not a door.\"* Marv: *\"I'm being a gentleman.\"* Gus: *\"You're being a passenger.\"* "
         "In the car she is up front in Marv's seat, and Marv is in the back, leaning in between "
         "them: *\"Where do you live?\"* *\"Off the 90.\"* *\"I meant in your soul.\"*\n")
L.append("She changes the radio station. *\"That was our song.\"* *\"That was the club's song.\"* She "
         "asks to be dropped at her sister's: she is late for a fitting. Her sister's wedding is "
         "Saturday. She is the maid of honour. Marv, to nobody: *\"We're going to a wedding.\"*\n")
L.append("Then the favour. Her ex will be there with his new girlfriend. She needs someone. *\"You'd "
         "be doing me a favour.\"* *\"I'd be honoured.\"* *\"You'd be doing me a favour.\"* Marv asks "
         "whether they should practise; Gus says he has been practising since the club. She gets out "
         "at the kerb: *\"Saturday. Wear a jacket.\"* Marv, watching her go: *\"I think she likes "
         "me.\"* Gus: *\"She asked you to be a prop.\"* Marv, alone in the back behind her empty seat: "
         "*\"A date.\"* Gus: *\"A prop.\"*\n")

L.append("## Why this and not the menu\n")
L.append("The engine of the series is not that Marv gets upsold; it is that he is **sincere in a room "
         "built to sell the opposite of what he wants**. A laminated price list makes him a customer, "
         "and Part 3 already priced him. This part keeps him a believer and puts him in a car, where "
         "the only intimacy on offer is a lift home, and the only thing he is actually asked to do is "
         "stand next to a woman at a wedding for an afternoon, unpaid, as a prop.\n")
L.append("That is also why the film leaves the club in the first third: the club has said everything "
         "it can say about him. The car says the rest.\n")

L.append("## The hook: 0.0-4.8 s\n")
L.append("A man looks straight down the lens and shouts **\"Romance!\"** — one word, no context, "
         "deadpan, the club's last lights behind him. Nothing tells you where he is. That is the hook: "
         "the word is absurd and you don't yet know why.\n")
L.append("Shot 02 is the answer, and it is the laugh: chairs on tables, the pole unlit, a mop bucket, "
         "a woman in her coat — and two men still seated. It reframes the word from noble to pathetic "
         "in one cut. Then her line sets the plot going.\n")

L.append("## Rules\n")
L.append("- **Held poses, rigid motion.** One held pose per figure per shot: `sit_booth` | "
         "`stand_booth` (club), `sit_car` | `sit_rear_lean` | `stand_door` | `stand_kerb` (car and kerb). Each "
         "pose is a held clip on the rigged cast (see Assets). Nobody "
         "turns round: she faces front, Marv leans in from the back. No walking, no gestures, no "
         "lip-sync; every change of place happens across a cut.\n"
         "- The only things that move on screen: the car (as Part 2), the door on its hinge, her "
         "hand as a rigid prop turning the dial (09), and a two-state jaw swap on Marv's lines in 01 "
         "and 24, driven by the VO envelope.\n"
         "- In-car singles shoot from inside the cabin, under the 1.21 m roof; two-shots (07, 21, 23) "
         "shoot through the windscreen from the bonnet. Both are Part 2's grammar. "
         "`make_shots.py` checks this, Marv's crown against the roof, and that nobody "
         "stands in the swing of the open door.\n"
         "- One exchange per shot, at about 4 words per second with 0.3 s spare. Five shots (03, 07, "
         "21, 23, 24) carry two speakers.\n"
         "- **No line is repeated inside the part** unless it is a declared motif, and none is reused "
         "from Part 3 at all (checked by `make_shots.py`).\n"
         "- One silent insert (09, her hand on the radio dial). It is the only shot with no dialogue.\n"
         "- 50 mm is the punch lens: *\"I'm being a gentleman\"*, *\"Late for what?\"*, *\"My ex will be "
         "there\"*, and *\"A date.\"*\n")
L.append("\n## Shot table\n")
L.append("| # | name | in | dur | f | camera | poses | what is in frame | line |")
L.append("|---|---|---|---|---|---|---|---|---|")
for s in SH:
    poses = ", ".join(f"{k} {v}" for k, v in s["poses"].items()) or "insert"
    dl = " / ".join(f"{x['speaker']}: {x['text']}" for x in s["audio"]["dialogue"]) or "-"
    L.append(f"| {s['id']} | {s['name']} | {s['in_s']:.1f} | {s['dur_s']} | {s['frames']} | {s['camera']} | {poses} | {s['in_frame_line']} | {dl} |")

L.append("\n## Frame arithmetic\n")
L.append("```\n" + " + ".join(str(s["frames"]) for s in SH) + f" = {B['frames']} frames = {B['seconds']:.1f} s\n"
         f"{len(SH)} shots, {min(s['dur_s'] for s in SH)}-{max(s['dur_s'] for s in SH)} s each, 1 silent insert\n```\n")

a, b = B["music"]["a"], B["music"]["b"]
L.append("## Sound\n")
L.append(f"- **Radio A:** `{a['file']}` — {a['role']}. Diegetic, ducked under dialogue, from film 0.0 s "
         f"(song {a['song_in_s']} s, where Part 3's club PA left it) to **{a['film_out_s']} s**, where "
         f"{a['killed_by']}.\n"
         f"- **Radio B:** `{b['file']}` — {b['role']}, from its head at {b['film_in_s']} s to "
         f"**{b['film_out_s']} s** (hard cut into shot 24). Two stations, one car; the song Marv calls "
         "*ours* does not survive the first ten minutes of the drive.\n"
         "- **Room tone:** the club's murmur (01-03), the street at the kerb (04-06), then engine and "
         "tyre hum under the whole drive, ducked.\n"
         "- **Effects:** chairs, mop, keys off-screen (01-03); a door slam on the cut into 23; a radio click and a station "
         "change 1.3 s into 09. No other sound in this part.\n"
         f"- **Dialogue:** TTS. Voices: {B['voices']['MARV']}, {B['voices']['GUS']}, "
         f"{B['voices']['DESTINY']}. Takes to `audio/vo/part4/sNN.wav`.\n")

L.append("## Assets\n")
L.append("| asset | from |\n|---|---|")
L.append("| `media/part3/club_set.glb` | the closing club, reused unchanged (01-03) |")
L.append("| the car | `media/part2/car_cut.glb` + `car_door_w.glb`, unchanged. Same car, same men, same "
         "night as Part 2, an hour later |")
L.append("| the kerb | the Part 2 lot: `kit/street.py` ground and kerb, one sodium lamp. No club "
         "exterior is needed — the club is only ever off-frame neon |")
L.append("| new props: `mop_bucket`, `radio_dial`, `car_door_open` (75 deg), `rear_bench`, "
         "`passenger_seat_tipped` (held, 04-06), `destiny_hand` (rigid, one 90 deg turn) | `club/make_set.py` builders, output `media/part4/` |")
L.append("| **the cast (animated)** | `media/cast_sh2/{marv,gus,destiny}.glb`: the SH2 look, rigged, ~7.5k tris each. "
         "Held clips `SitBooth` `StandBooth` `StandDoor` `SitCarHeld` `SitRearLean` (+ `...Jaw`), plus Idle/Walk/"
         "Turn/Reach/SitDown/StandUp/SitCar. Measured per clip in `<who>.clips.json`; `shots.json` carries each "
         "figure's `model`, `clip`, `scale`, `origin`, `yaw` and `jaw`. Built from `silent_hill_2_reference/merge` "
         "(Marv) and `chars/` (Gus, Destiny) |")
L.append("| scene | new `lift.tsx`, reads `part4/shots.json`; `club.tsx` and `edit_part2.tsx` stay |")
L.append("\nCameras in `shots.json` are a first pass in the car's own frame (origin at the car, "
         "FORWARD +z as in `car_cut.glb` and Part 2's blocking, driver +x). The build maps them onto "
         "the Part 2 car transform.\n")

L.append("## Continuity with Part 2\n")
L.append("The car is the Part 2 car and the seats are the Part 2 seats (sit_car root 0.2737). "
         "Gus drives; Destiny takes the front passenger seat, Marv's seat in Part 2; Marv is in the "
         "back. The coupe has no back seat: behind the front seat backs (z -0.59) the roof runs flat "
         "to z -0.95 and then drops down the rear glass, and the rear wheel tubs leave x +-0.62. He "
         "sits centred, low, on a new `rear_bench` prop, and leans forward, so his head is under the "
         "flat roof and in the gap between the headrests. Every eyeline runs from that gap to the "
         "front, so every shot of either of them is taken from the dash, as in Part 2. Coupe order: he gets "
         "in first behind the tipped seat (04-06); she gets out first (22) and he stays. The radio is "
         "the one Gus switched off in Part 2; this time she is the one who changes it.\n")

L.append("## Open points\n")
L.append("1. **Check `sit_rear_lean` on the real mesh** with `seat_check.py`: crown under the roof, "
         "knees behind the front seat backs, face visible between the headrests from the dash. If "
         "the knees hit, lean him further forward before you move the bench back under the glass.\n"
         "2. **Destiny wearing Marv's seat:** `destiny_sit_car` exists as a hero bake; check it sits at "
         "the Part 2 root (0.2737) like the men.\n"
         "3. **The radio must be visible in 09** — the dial, not the grille. If the dial does not read "
         "at 720 px, the station change happens on the click and the insert is cut.\n"
         "4. **The jacket line is the Part 5 hook.** Marv does not own a jacket; do not show one.\n"
         "5. **No VO, no mix, no stills yet.** This session delivers the script and board.\n")
open(os.path.join(HERE, "storyboard", "STORYBOARD.md"), "w").write("\n".join(L) + "\n")
print("md ->", os.path.join(HERE, "storyboard", "STORYBOARD.md"))
