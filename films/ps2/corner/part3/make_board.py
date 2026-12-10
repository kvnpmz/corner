"""make_board.py - Part 3 board image and STORYBOARD.md from storyboard/storyboard.json + stills/sNN.png.

usage: python3 part3/make_board.py   (after part3/stills.sh)
"""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "storyboard", "storyboard.json")))
SH = B["shots"]

FONT = "/usr/share/fonts/TTF/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT):
    FONT = FONTB = "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"
f_s, f_b, f_t = ImageFont.truetype(FONT, 13), ImageFont.truetype(FONTB, 15), ImageFont.truetype(FONTB, 26)

COLS, TW, TH, TXT = 6, 220, 391, 170
W = COLS * (TW + 12) + 12
rows = (len(SH) + COLS - 1) // COLS
H = 70 + rows * (TH + TXT + 14)
img = Image.new("RGB", (W, H), (18, 16, 20))
d = ImageDraw.Draw(img)
d.text((14, 18), f"PART 3 - DESTINY   {len(SH)} shots  {B['frames']} frames  {B['seconds']:.1f} s  "
       f"720x1280 @ {B['fps']} fps   music out {B['music']['film_out_s']} s", font=f_t, fill=(240, 230, 240))

ABBR = {"marv": "M", "gus": "G", "destiny": "D"}
for i, s in enumerate(SH):
    cx, cy = 12 + (i % COLS) * (TW + 12), 70 + (i // COLS) * (TH + TXT + 14)
    st = Image.open(os.path.join(HERE, "stills", f"s{s['id']}.png")).convert("RGB").resize((TW, TH))
    img.paste(st, (cx, cy))
    d.rectangle([cx, cy, cx + TW - 1, cy + TH - 1], outline=(90, 80, 95))
    y = cy + TH + 4
    d.text((cx, y), f"{s['id']} {s['name']}", font=f_b, fill=(255, 210, 120)); y += 19
    d.text((cx, y), f"{s['in_s']:.1f}s +{s['dur_s']}s ({s['frames']}f)  {s['camera']}", font=f_s, fill=(200, 200, 210)); y += 16
    poses = "  ".join(f"{ABBR[k]} {v.split('_')[0]}" for k, v in s["poses"].items()) + "  (_booth)"
    d.text((cx, y), poses, font=f_s, fill=(150, 200, 255)); y += 16
    for ln in textwrap.wrap(s["in_frame_line"], 34)[:3]:
        d.text((cx, y), ln, font=f_s, fill=(220, 220, 220)); y += 15
    dl = " / ".join(f"{x['speaker']}: {x['text']}" for x in s["audio"]["dialogue"]) or "- no dialogue -"
    for ln in textwrap.wrap(dl, 34)[:3]:
        d.text((cx, y), ln, font=f_s, fill=(255, 170, 210)); y += 15
out = os.path.join(HERE, "storyboard", "storyboard-part3.png")
img.save(out)
print("board ->", out, img.size)

# ---------- STORYBOARD.md ----------
L = []
L.append("# STORYBOARD - Part 3: Destiny\n")
L.append(f"**{B['seconds']:.1f} s / {B['frames']} frames, {len(SH)} shots, 720x1280 at {B['fps']} fps.** "
         "Every cut changes height or lens; no two consecutive shots share both.\n")
L.append("Board image: `storyboard-part3.png`. Machine-readable: `storyboard.json`. "
         "Source of both, and of the renderer's `../shots.json`: `../make_shots.py`. Frames: `../stills/` (`../stills.sh`).\n")
L.append("## Story\n")
L.append("Inside the club. Marv announces he has found the love of his life; Gus points out it is the bouncer. Gus is "
         "throwing cash and perfectly happy, and holds Marv to the Part 2 bet: twenty says he cracks. Destiny comes over. "
         "Marv reads every word she says as fate. She charges twenty dollars a song. Marv pays, which loses him the bet, "
         "and Gus claims his twenty. Destiny is gone; Marv asks if they are coming back next week. Gus: \"Sure.\" (the Part 2 callback).\n")
L.append("## Rules\n")
L.append("- Cast is static. Poses: `sit_booth` | `stand_booth` (replaces `sit_car` | `stand_door` for this part). "
         "No walking, gestures, head turns or lip-sync; any change of place happens across a cut.\n"
         "- One line per shot, at about 4 words per second, with at least 0.3 s spare (checked by `make_shots.py`).\n"
         "- Cast: Marv (approved q1 look), Gus (approved g3 look), Destiny (new, `characters/destiny`). "
         "Background: two seated patrons and a dancer on the stage (recoloured builds, never in focus).\n")
L.append("## Shot table\n")
L.append("| # | name | in | dur | f | camera | poses | what is in frame | line |")
L.append("|---|---|---|---|---|---|---|---|---|")
for s in SH:
    poses = ", ".join(f"{k} {v}" for k, v in s["poses"].items())
    dl = " / ".join(f"{x['speaker']}: {x['text']}" for x in s["audio"]["dialogue"]) or "-"
    L.append(f"| {s['id']} | {s['name']} | {s['in_s']:.1f} | {s['dur_s']} | {s['frames']} | {s['camera']} | {poses} | {s['in_frame_line']} | {dl} |")
L.append("\n## Frame arithmetic\n")
L.append("```\n" + " + ".join(str(s["frames"]) for s in SH) + f" = {B['frames']} frames = {B['seconds']:.1f} s\n"
         f"{len(SH)} shots, {min(s['dur_s'] for s in SH)}-{max(s['dur_s'] for s in SH)} s each\n```\n")
m = B["music"]
L.append("## Audio\n")
L.append(f"- **Music:** `{m['file']}`, {m['role']}. Diegetic, ducked under dialogue. Starts at song time "
         f"{m['song_in_s']} s (where Part 2's radio was cut), so it plays as the same song carrying on. "
         f"Film {m['film_in_s']} s to **{m['film_out_s']} s** (song {m['song_in_s']}-{m['song_in_s'] + m['film_out_s']:.1f} s). "
         f"**Killed by:** {m['killed_by']}.\n"
         "- **Room tone:** the club's own background murmur and air under everything, from 0.0 to the end. "
         f"Planned file `{B['room_tone']['file']}`.\n"
         "- **Effects:** room tone only. No car in this part.\n"
         "- **Dialogue:** TTS only. Marv and Gus use their existing voices; **Destiny needs a new TTS voice**.\n")
L.append("## Assets\n")
L.append("| asset | from |\n|---|---|\n"
         "| `media/part3/club_set.glb` | `club/make_set.py`: room, PolyFork booth (recoloured red), table, stage risers, pole, truss, bar, back bar, stools, second booth, neon signs (made) |\n"
         "| props: `cash_bundle` (PolyFork), `bills_air`, `bills_table`, `wallet_twenty`, `wallet_empty`, `twenty_table`, `drink` (made) | `club/make_set.py` |\n"
         "| `marv_*`, `gus_*`, `destiny_*`, `extra1/2_sit_booth`, `dancer_stand_booth` | `club/cast_part3.sh` from `characters/*/media` |\n"
         "| scene | `club.tsx`, reads `part3/shots.json` |\n")
L.append("## Open points\n")
L.append("1. **Destiny's look needs your approval** (turnaround `characters/destiny/v/turnaround_stand_booth.jpg`). "
         "Her hair is built from hanging locks, so close up (10, 14, 17) it reads as chunky strands, and the crown has a small notch.\n"
         "2. **Sitters' hands rest in their laps under the table edge**, not on the table: the table had to sit above their knees (0.78 m).\n"
         "3. **Destiny's voice and the club room tone** still have to be made.\n"
         "4. **Background patrons** are recoloured Marv/Gus/Destiny builds. They are dim and out of focus, but Gus's hair shape is recognisable on `extra1`.\n"
         "5. **z-fight warnings** (not errors) from abutting stage risers in `club_set.glb`; worth removing the doubled faces before the final render.\n")
open(os.path.join(HERE, "storyboard", "STORYBOARD.md"), "w").write("\n".join(L) + "\n")
print("md ->", os.path.join(HERE, "storyboard", "STORYBOARD.md"))
