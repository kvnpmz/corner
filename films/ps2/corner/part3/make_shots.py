"""make_shots.py - the Part 3 board, one source for the renderer and the storyboard.

Writes part3/shots.json (camera, figures, props per shot, read by club.tsx) and
part3/storyboard/storyboard.json (the board: timing, poses, what is in frame, dialogue, audio).
Prints the frame arithmetic and fails if any rule is broken.

Rules (from the Part 3 brief): 720x1280, 30 fps, 20-24 shots, 2.0-3.8 s each, 50-60 s total.
Static cast, poses sit_booth | stand_booth only. One line per shot, fitting with 0.3 s spare.
No two consecutive shots share height + lens.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
PI = math.pi

# where people are (metres, y up, booth opens toward +z)
MARV = {"who": "marv", "pose": "sit_booth", "pos": [-0.45, 0.44, -0.15], "yaw": 0.0}
GUS = {"who": "gus", "pose": "sit_booth", "pos": [0.45, 0.44, -0.15], "yaw": 0.0}
DESTINY = {"who": "destiny", "pose": "stand_booth", "pos": [0.2, 0.826, 1.45], "yaw": PI}
EXTRAS = [
    {"who": "extra1", "pose": "sit_booth", "pos": [-3.65, 0.44, -0.6], "yaw": PI / 2},
    {"who": "extra2", "pose": "sit_booth", "pos": [-2.75, 0.44, -0.6], "yaw": -PI / 2},
    {"who": "dancer", "pose": "stand_booth", "pos": [0.35, 1.226, -3.7], "yaw": 0.0},
]
MH, GH, DH = [-0.45, 1.22, -0.05], [0.45, 1.22, -0.05], [0.2, 1.52, 1.45]   # head targets

BUNDLE = {"name": "cash_bundle", "pos": [0.5, 0.78, 0.52], "yaw": 0.3}
DRINK = {"name": "drink", "pos": [-0.78, 0.78, 0.55]}
BILLS_T = {"name": "bills_table", "pos": [0, 0, 0]}
BILLS_A = {"name": "bills_air", "pos": [0, 0, 0]}
WALLET20 = {"name": "wallet_twenty", "pos": [-0.38, 0.78, 0.6], "yaw": 0.15}
WALLET0 = {"name": "wallet_empty", "pos": [-0.38, 0.78, 0.6], "yaw": 0.15}
TWENTY = {"name": "twenty_table", "pos": [-0.08, 0.781, 0.95]}

# id, name, seconds, height, lens, cam, tgt, people in frame, props, what is in frame, speaker, line, sfx
# poses: M = Marv, G = Gus, D = Destiny ("sit" = sit_booth, "stand" = stand_booth)
SHOTS = [
    ("01", "love", 2.8, "EYE", 40, [-0.2, 1.18, 1.15], MH, "MG-", [DRINK, BUNDLE],
     "Marv in booth, red booth back and purple club wall behind", "MARV", "I think I just found the love of my life.", []),
    ("02", "bouncer", 2.0, "LOW", 35, [0.75, 0.95, 1.0], GH, "MG-", [DRINK, BUNDLE],
     "Gus in booth, stage truss lights and pole behind", "GUS", "That's the bouncer.", []),
    ("03", "the room", 2.4, "HIGH", 24, [1.6, 2.4, 3.2], [0, 0.95, 0.0], "MG-", [DRINK, BUNDLE, BILLS_T, BILLS_A],
     "Wide: both in booth, table, stage and pole with dancer, patrons seated, bills mid-air", None, None, []),
    ("04", "the bet", 2.0, "EYE", 50, [-0.15, 1.45, 2.3], [0.45, 0.98, 0.25], "MG-", [DRINK, BUNDLE, BILLS_T],
     "Gus at the table, cash bundle and bills on the table", "GUS", "Twenty says you crack.", []),
    ("05", "for love", 2.4, "LOW", 28, [-0.75, 0.9, 1.1], [-0.45, 1.15, 0.0], "MG-", [DRINK, BUNDLE, BILLS_T],
     "Marv in booth, stage truss and pole behind", "MARV", "I'm here for love, not lap dances.", []),
    ("06", "cash", 2.2, "HIGH", 35, [0.3, 1.95, 1.4], [0.0, 0.95, 0.65], "MG-", [DRINK, BUNDLE, BILLS_T, BILLS_A],
     "Close: bills on table and mid-air", None, None, []),
    ("07", "company", 2.6, "EYE", 24, [1.3, 1.45, 2.5], [-0.05, 1.1, 0.3], "MGD", [DRINK, BUNDLE, BILLS_T],
     "Destiny standing across the table in the foreground, both seated facing her", "DESTINY", "You boys want some company?", []),
    ("08", "forever", 2.0, "HIGH", 40, [0.55, 1.65, 1.2], MH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Marv, from Destiny's side of the table", "MARV", "Yes. Forever.", []),
    ("09", "hello", 2.0, "LOW", 50, [0.25, 0.95, 1.35], GH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Gus in booth, purple club wall behind", "GUS", "He means hello.", []),
    ("10", "destiny", 2.6, "EYE", 35, [-0.1, 1.45, 0.3], DH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Destiny, standing, head and shoulders, dark club wall behind", "DESTINY", "I'm Destiny.", []),
    ("11", "a sign", 2.4, "LOW", 24, [-0.3, 0.85, 0.9], MH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Marv", "MARV", "Destiny. That's a sign.", []),
    ("12", "work name", 2.0, "HIGH", 40, [0.95, 1.95, 1.2], GH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Gus", "GUS", "It's her work name.", []),
    ("13", "first sight", 3.2, "EYE", 35, [1.0, 1.75, 2.3], [-0.45, 1.15, -0.05], "MGD", [DRINK, BUNDLE, BILLS_T],
     "Over Destiny's shoulder onto Marv", "MARV", "Do you believe in love at first sight?", []),
    ("14", "songs", 2.4, "LOW", 50, [-0.3, 1.0, 0.3], DH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Destiny", "DESTINY", "I believe in twenty-dollar songs.", []),
    ("15", "great deal", 2.2, "HIGH", 28, [1.05, 2.1, 1.65], [0.4, 1.2, 0.3], "MGD", [DRINK, BUNDLE, BILLS_T, BILLS_A],
     "Gus, bills mid-air", "GUS", "Great deal!", []),
    ("16", "investment", 3.6, "EYE", 50, [-0.55, 1.25, 1.35], MH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Marv, table", "MARV", "If I pay, it's not love. It's an investment.", []),
    ("17", "cash only", 2.4, "HIGH", 35, [-0.3, 2.0, 0.4], DH, "MGD", [DRINK, BUNDLE, BILLS_T],
     "Destiny", "DESTINY", "Cash only, sweetie.", []),
    ("18", "wallet", 2.2, "HIGH", 50, [-0.36, 1.42, 0.98], [-0.38, 0.78, 0.6], "MGD", [DRINK, BUNDLE, BILLS_T, WALLET20],
     "Close: open wallet on table, one twenty", None, None, []),
    ("19", "take it", 2.4, "EYE", 28, [-0.85, 1.45, -0.5], [0.15, 1.2, 1.3], "MGD", [DRINK, BUNDLE, BILLS_T, WALLET0, TWENTY],
     "Over Marv's shoulder onto Destiny; the twenty on the table between them", "MARV", "Here. Take it.", []),
    ("20", "you cracked", 2.6, "LOW", 35, [0.75, 0.9, 0.9], GH, "MGD", [DRINK, BUNDLE, BILLS_T, WALLET0, TWENTY],
     "Gus in booth, stage truss lights behind", "GUS", "And that one's mine. You cracked.", []),
    ("21", "gone", 2.8, "HIGH", 24, [-1.3, 2.3, 3.0], [0.0, 0.95, 0.3], "MG-", [DRINK, BUNDLE, BILLS_T, WALLET0],
     "Wide: booth with Destiny gone, both seated, bills on table", None, None, []),
    ("22", "next week", 3.4, "EYE", 32, [0.0, 1.3, 3.0], [0.0, 1.0, 0.3], "MG-", [DRINK, BILLS_T, WALLET0],
     "Both in booth, table, empty wallet", "MARV", "Same time next week? / GUS: Sure.", []),
]

MUSIC = {"file": "audio/music/skyline_car_song.mp3", "role": "club PA (the Part 2 car-radio song)",
         "song_in_s": 50.4, "film_in_s": 0.0, "film_out_s": 51.2, "duck_under_dialogue": True,
         "killed_by": "hard cut into shot 22 at 51.2 s; shot 22 is room tone only"}
ROOM_TONE = {"file": "audio/sfx/part3/club_room_tone.wav (to make)", "from_s": 0.0, "to_s": "end"}
VOICES = {"MARV": "existing Marv TTS voice", "GUS": "existing Gus TTS voice", "DESTINY": "new TTS voice (to choose)"}


def push(cam, tgt, k=0.07):
    """A short straight push toward the target, 7 percent of the distance."""
    return [round(c + (t - c) * k, 7) for c, t in zip(cam, tgt)]


def main():
    errs = []
    rows, board, render = [], [], []
    at = 0
    prev = None
    for (sid, name, dur, height, lens, cam, tgt, who, props, frame, spk, line, sfx) in SHOTS:
        frames = round(dur * FPS)
        figs = [f for f, k in ((MARV, "M"), (GUS, "G"), (DESTINY, "D")) if k in who]
        poses = {f["who"]: f["pose"] for f in figs}
        if not 2.0 <= dur <= 3.8:
            errs.append(f"{sid} duration {dur}")
        if prev == (height, lens):
            errs.append(f"{sid} repeats height+lens {height} {lens}mm")
        prev = (height, lens)
        words = 0
        if line:
            words = len(line.replace("/ GUS:", "").split())
            if words / 4.0 + 0.3 > dur + 1e-9:
                errs.append(f"{sid} line too long: {words} words in {dur}s")
        render.append({"id": sid, "frames": frames, "lens": lens, "cam": cam, "tgt": tgt,
                       "cam1": push(cam, tgt), "tgt1": tgt, "figs": figs, "props": props})
        dialogue = []
        if line:
            if "/ GUS:" in line:
                a, b = line.split("/ GUS:")
                dialogue = [{"speaker": spk, "text": a.strip()}, {"speaker": "GUS", "text": b.strip()}]
            else:
                dialogue = [{"speaker": spk, "text": line}]
        music = "club PA" if at / FPS < MUSIC["film_out_s"] else "none (killed at 51.2 s)"
        board.append({
            "id": sid, "name": name, "in_s": round(at / FPS, 2), "dur_s": dur, "frames": frames,
            "in_frame": at, "camera": f"{height} {lens}mm", "poses": poses,
            "in_frame_line": frame, "props": [p["name"] for p in props],
            "audio": {"dialogue": dialogue, "music": music, "sfx": ["room tone"] + sfx},
            "asset": f"audio/vo/part3/s{sid}.wav" if dialogue else "room tone",
        })
        rows.append((sid, name, at / FPS, dur, frames, height, lens, poses, frame, line or "—"))
        at += frames
    total = at
    if not 20 <= len(SHOTS) <= 24:
        errs.append(f"{len(SHOTS)} shots")
    if not 50 * FPS <= total <= 60 * FPS:
        errs.append(f"total {total} frames")

    json.dump({"fps": FPS, "extras": EXTRAS, "shots": render}, open(os.path.join(HERE, "shots.json"), "w"), indent=1)
    json.dump({"title": "Part 3 - Destiny", "width": 720, "height": 1280, "fps": FPS, "frames": total,
               "seconds": total / FPS, "pose_rule": "sit_booth | stand_booth", "music": MUSIC,
               "room_tone": ROOM_TONE, "voices": VOICES, "shots": board},
              open(os.path.join(HERE, "storyboard", "storyboard.json"), "w"), indent=1)

    print(" + ".join(str(round(d * FPS)) for _, _, d, *_ in SHOTS), f"= {total} frames = {total / FPS:.1f} s")
    print(f"{len(SHOTS)} shots, {min(s[2] for s in SHOTS)}-{max(s[2] for s in SHOTS)} s each")
    if errs:
        raise SystemExit("RULE ERRORS: " + "; ".join(errs))
    print("rules ok")


if __name__ == "__main__":
    main()
