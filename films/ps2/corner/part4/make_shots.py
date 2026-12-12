"""make_shots.py - the Part 4 board, one source for the renderer and the storyboard.

Writes part4/shots.json (camera, figures, props per shot, read by a Part 4 scene) and
part4/storyboard/storyboard.json (the board: timing, poses, what is in frame, dialogue, audio).
Prints the frame arithmetic and fails if any rule is broken.

Rules (the series rule):
  720x1280, 30 fps, 20-24 shots, 2.0-3.8 s each, 50-60 s total.
  Held poses: sit_booth | stand_booth (club), sit_car | sit_rear_lean | stand_door.
  One exchange per shot, at about 4 words per second with 0.3 s spare.
  No two consecutive shots share height + lens.
  No line is repeated verbatim inside the part unless it is a declared motif, and none is
  repeated from Part 3 at all.

Frames: the car's own frame, which is the frame of media/part2/car_cut.glb and of Part 2's
blocking: origin at the car, FORWARD +z (dash and radio at z +0.37, seat backs at z -0.22..-0.59),
driver +x (Gus, wheel at x +0.42), passenger -x (Marv), passenger hinge at (-0.955, 0.4).
Part 2 seats the men at (+-0.42, 0.2737, -0.04), yaw 0 = facing +z, and every in-car camera sits
inside the cabin under the 1.21 m roof. The club coordinates are the Part 3 booth.

Rig rules (added in the animation review):
  - Cast is still posed, not clipped: each figure is one held pose per shot, no turns at all.
    Seating: Destiny front passenger, Gus driving, Marv in the back leaning in (sit_rear_lean).
  - The only motion on screen is rigid: the door on its hinge, her hand prop on the radio dial, and a
    two-state jaw swap (closed / open, driven by the VO envelope) in 01 and 24.
  - In-car cameras stay inside the cabin (singles) or on the bonnet at the windscreen (two-shots); Marv's crown stays under the roof; nobody stands in the
    door's swing, and only the person getting in or out stands in its aperture.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CORNER = os.path.dirname(HERE)
FPS = 30
PI = math.pi

MARV_B = {"who": "marv", "pose": "sit_booth", "pos": [-0.45, 0.44, -0.15], "yaw": 0.0}
GUS_B = {"who": "gus", "pose": "sit_booth", "pos": [0.45, 0.44, -0.15], "yaw": 0.0}
DEST_B = {"who": "destiny", "pose": "stand_booth", "pos": [0.2, 0.826, 1.45], "yaw": PI}
DEST_C = {"who": "destiny", "pose": "sit_car", "pos": [-0.42, 0.2737, -0.04], "yaw": 0.0}
GUS_C = {"who": "gus", "pose": "sit_car", "pos": [0.42, 0.2737, -0.04], "yaw": 0.0}
MARV_R = {"who": "marv", "pose": "sit_rear_lean", "pos": [-0.05, 0.20, -1.00], "yaw": 0.0}
DOOR_DEG = 75.0
HINGE = (-0.955, 0.4)
DOOR_LEN = 0.97
MARV_D = {"who": "marv", "pose": "stand_door", "pos": [-1.50, 0.0, -0.30], "yaw": -0.3}
GUS_D = {"who": "gus", "pose": "stand_kerb", "pos": [-1.30, 0.0, 1.45], "yaw": 3.75}
DEST_D = {"who": "destiny", "pose": "stand_kerb", "pos": [-2.10, 0.0, -0.70], "yaw": 1.2}
DEST_K = dict(DEST_D, pos=[-1.50, 0.0, -0.30], yaw=PI / 2 - 0.5)

POSES = {"sit_booth", "stand_booth", "sit_car", "sit_rear_lean", "stand_door", "stand_kerb"}
HEAD = {"stand_kerb": 1.72, "sit_booth": 1.22, "stand_booth": 1.52, "sit_car": 1.22, "sit_rear_lean": 1.08,
        "stand_door": 1.72}
FOOT = {"stand_kerb": 0.0, "sit_booth": 0.44, "stand_booth": 0.0, "sit_car": 0.2737, "sit_rear_lean": 0.20,
        "stand_door": 0.0}
CLUB_HEADS = {"marv": [-0.45, 1.22, -0.05], "gus": [0.45, 1.22, -0.05], "destiny": [0.2, 1.52, 1.45]}
MH, GH = CLUB_HEADS["marv"], CLUB_HEADS["gus"]
D_F = [-0.42, 1.05, -0.27]
M_R = [-0.05, 1.03, -0.74]
M_K = [-1.50, 1.62, -0.30]
D_K = [-1.50, 1.55, -0.30]

KERB = [MARV_D, GUS_D, DEST_D]
CAR = [DEST_C, GUS_C, MARV_R]
FIGS = {"01": [MARV_B], "02": [MARV_B, GUS_B, DEST_B], "03": [MARV_B, GUS_B, DEST_B],
        "04": KERB, "05": KERB, "06": KERB, "09": [],
        "22": [GUS_C, MARV_R, DEST_K], "23": [GUS_C, MARV_R], "24": [GUS_C, MARV_R]}
for _i in range(7, 22):
    FIGS.setdefault(f"{_i:02d}", CAR)
CLIP = {"sit_booth": "SitBooth", "stand_booth": "StandBooth", "sit_car": "SitCarHeld",
        "sit_rear_lean": "SitRearLean", "stand_door": "StandDoor", "stand_kerb": "StandBooth"}
SCALE = {"marv": 1.0, "gus": 1.0, "destiny": 0.92}
HIP = {"sit_car": 0.40, "sit_rear_lean": 0.40}
HIP_Z = {"sit_car": -0.10, "sit_rear_lean": -1.06}
MAN = {w: json.load(open(os.path.join(CORNER, "media", "cast_sh2", f"{w}.clips.json"))) for w in SCALE}


def origin(f):
    """World position of the model origin for a figure (yaw rotates the manifest offsets)."""
    m = MAN[f["who"]][CLIP[f["pose"]]]; k = SCALE[f["who"]]
    c, s_ = math.cos(f["yaw"]), math.sin(f["yaw"])
    rx = lambda v: (v[0] * c + v[2] * s_, v[1], -v[0] * s_ + v[2] * c)
    if f["pose"] in HIP:
        h = rx([k * x for x in m["hip"]])
        tgt = (f["pos"][0], HIP[f["pose"]], HIP_Z[f["pose"]])
        return [round(tgt[i] - h[i], 4) for i in range(3)]
    return [f["pos"][0], round(-k * m["sole_y"], 4), f["pos"][2]]


def crown(f):
    m = MAN[f["who"]][CLIP[f["pose"]]]
    return origin(f)[1] + SCALE[f["who"]] * m["crown_y"]


JAW = {"01": "marv", "24": "marv"}

MOP = {"name": "mop_bucket", "pos": [1.05, 0.0, 1.25]}
RADIO = {"name": "radio_dial", "pos": [0.0, 0.72, 0.372]}
HAND = {"name": "destiny_hand", "pos": [-0.12, 0.74, 0.36], "move": {"turn_deg": 90, "at_s": 1.0, "dur_s": 0.3}}
DOOR = {"name": "car_door_open", "pos": [HINGE[0], 0.0, HINGE[1]], "angle_deg": DOOR_DEG}
BENCH = {"name": "rear_bench", "pos": [0.0, 0.0, -1.05]}
TIP = {"name": "passenger_seat_tipped", "pos": [-0.42, 0.28, -0.22], "angle_deg": 30}

SHOTS = [
    ("01", "romance", 2.2, "EYE", 40, [-0.20, 1.20, 1.35], MH, [MOP],
     "Marv in the booth, deadpan, the last lights of the club behind him; he is shouting one word",
     [("MARV", "Romance!")], []),
    ("02", "closing", 2.6, "HIGH", 24, [1.95, 2.20, 3.30], [0.0, 1.05, 0.45], [MOP],
     "The club at closing: chairs up, the pole dark, Destiny in her coat with a mop bucket, both men still seated",
     [("DESTINY", "My shift's over. My ride's not coming.")], ["chairs", "mop"]),
    ("03", "a car", 2.4, "LOW", 35, [0.95, 0.92, 1.05], GH, [],
     "Gus in the booth, not even looking up; his keys jingle off-screen on his line",
     [("MARV", "I have a car."), ("GUS", "It's my car.")], ["keys"]),
    ("04", "the door", 2.2, "LOW", 28, [-3.10, 0.80, -1.40], [-1.70, 1.30, 0.30], [DOOR, TIP],
     "The kerb: door open, seat tipped forward, Marv in the gap holding the door, Destiny waiting behind it, Gus at the front wing",
     [("GUS", "She's not a door.")], []),
    ("05", "gentleman", 2.0, "EYE", 50, [-2.30, 1.62, 0.90], M_K, [DOOR, TIP],
     "Marv in the door gap, hand on the door top, the tipped seat beside him, neon from the club behind",
     [("MARV", "I'm being a gentleman.")], []),
    ("06", "passenger", 2.2, "HIGH", 35, [-1.75, 2.30, -0.75], [-1.30, 1.55, 1.45], [DOOR, TIP],
     "Gus from above, past Marv's shoulder, at the front wing, unimpressed",
     [("GUS", "You're being a passenger.")], []),
    ("07", "where", 2.4, "EYE", 35, [0.10, 1.05, 1.30], [-0.10, 1.00, -0.60], [BENCH],
     "Through the windscreen: Destiny in Marv's seat, Gus driving, Marv in the back leaning in between them",
     [("MARV", "Where do you live?"), ("DESTINY", "Off the 90.")], []),
    ("08", "soul", 2.4, "HIGH", 40, [0.05, 1.18, 0.30], M_R, [BENCH],
     "Marv from the dash, high, leaning in between the front seats",
     [("MARV", "I meant in your soul.")], []),
    ("09", "the dial", 2.2, "HIGH", 50, [0.14, 1.02, -0.10], [0.0, 0.72, 0.372], [RADIO, HAND],
     "Insert: her hand on the radio dial, one turn, the station sliding off the club's song",
     [], ["radio click", "station change"]),
    ("10", "our song", 2.2, "LOW", 40, [0.0, 0.86, 0.33], M_R, [BENCH],
     "Marv in the back, low from the dash, between the seats",
     [("MARV", "That was our song.")], []),
    ("11", "the club's song", 2.6, "EYE", 32, [0.10, 1.06, 0.33], D_F, [BENCH],
     "Destiny in the front seat, street lights crossing the side glass behind her",
     [("DESTINY", "That was the club's song.")], []),
    ("12", "sister's", 2.4, "LOW", 24, [0.0, 0.86, 0.36], D_F, [BENCH],
     "Destiny, low from the dash, coat still on, Marv's face over her shoulder",
     [("DESTINY", "Drop me at my sister's. I'm late.")], []),
    ("13", "fitting", 2.0, "EYE", 50, [-0.04, 1.06, 0.30], M_R, [BENCH],
     "Marv, tight, between the headrests, genuinely puzzled",
     [("MARV", "Late for what?")], []),
    ("14", "wedding", 2.2, "HIGH", 40, [-0.03, 1.18, 0.33], D_F, [BENCH],
     "Destiny from above the seat backs, coat buttoned, eyes on the road",
     [("DESTINY", "Her wedding. Saturday.")], []),
    ("15", "maid of honour", 2.2, "LOW", 35, [0.08, 0.86, 0.36], D_F, [BENCH],
     "Destiny, low, the street light rolling across the roof lining",
     [("DESTINY", "I'm the maid of honour.")], []),
    ("16", "we're going", 2.4, "EYE", 28, [0.10, 1.06, 0.32], [-0.05, 1.02, -0.70], [BENCH],
     "From the dash, wide: Marv leaning in between their two heads, to nobody",
     [("MARV", "We're going to a wedding.")], []),
    ("17", "the ex", 2.6, "HIGH", 50, [-0.02, 1.16, 0.38], [-0.32, 1.00, -0.12], [BENCH],
     "Destiny, tight from above, eyes on the road, not looking at him",
     [("DESTINY", "My ex will be there. With his new girlfriend.")], []),
    ("18", "a favour", 2.8, "LOW", 28, [0.12, 0.87, 0.37], D_F, [BENCH],
     "Destiny, low and close, the offer being made",
     [("DESTINY", "I need someone. You'd be doing me a favour.")], []),
    ("19", "honoured", 2.2, "EYE", 40, [0.06, 1.06, 0.32], M_R, [BENCH],
     "Marv between the seats, and the second he decides this is a proposal",
     [("MARV", "I'd be honoured.")], []),
    ("20", "a favour", 2.8, "HIGH", 35, [0.0, 1.18, 0.32], D_F, [BENCH],
     "Destiny from above, deadpan, the line said again",
     [("DESTINY", "You'd be doing me a favour.")], []),
    ("21", "practise", 2.8, "LOW", 40, [0.0, 0.90, 1.45], [0.0, 1.02, -0.55], [BENCH],
     "All three through the windscreen, low: Destiny and Gus up front, Marv leaning in between them",
     [("MARV", "Should we practise?"), ("GUS", "He's been practising since the club.")], []),
    ("22", "jacket", 2.6, "LOW", 24, [-1.08, 0.50, 1.30], D_K, [DOOR],
     "Destiny out first at the kerb, upright in the open door, coat closed, talking down into the car",
     [("DESTINY", "Saturday. Wear a jacket.")], []),
    ("23", "likes me", 3.4, "HIGH", 28, [-0.25, 1.22, 1.10], [0.05, 0.95, -0.60], [BENCH],
     "Through the windscreen, from the bonnet: Gus driving, the front passenger seat empty, Marv alone in the back",
     [("MARV", "I think she likes me."), ("GUS", "She asked you to be a prop.")], ["door slam (on the cut in)"]),
    ("24", "a prop", 2.4, "EYE", 50, [0.02, 1.08, 0.30], M_R, [BENCH],
     "Marv, close, alone in the back, past her empty seat; Gus is off-screen",
     [("MARV", "A date."), ("GUS", "A prop.")], []),
]
CAR_IDS = {s[0] for s in SHOTS if 7 <= int(s[0]) <= 24 and s[0] != "22"}
KERB_IDS = {"04", "05", "06", "22"}


def roof(z):
    """Underside of the coupe's roof at x ~ 0 (car_cut.glb): flat to z -0.95, then the rear glass."""
    return 1.19 if z >= -0.95 else 1.19 - (-0.95 - z) * 0.35 / 0.86


def door_clear(p):
    """Distance from a point (x, z) to the open door, a segment from the hinge."""
    a = math.radians(DOOR_DEG)
    e = (HINGE[0] - DOOR_LEN * math.sin(a), HINGE[1] - DOOR_LEN * math.cos(a))
    dx, dz = e[0] - HINGE[0], e[1] - HINGE[1]
    t = max(0.0, min(1.0, ((p[0] - HINGE[0]) * dx + (p[1] - HINGE[1]) * dz) / (dx * dx + dz * dz)))
    return math.hypot(p[0] - HINGE[0] - t * dx, p[1] - HINGE[1] - t * dz)


def rig_errors():
    errs = []
    for sid, name, dur, height, lens, cam, tgt, *_ in SHOTS:
        figs = FIGS[sid]
        for f in figs:
            if f["pose"] not in POSES:
                errs.append(f"{sid} unknown pose {f['pose']}")
        if sid in CAR_IDS:
            inside = cam[1] <= roof(cam[2]) - 0.01 and abs(cam[0]) < 0.9 and -1.3 < cam[2] < 0.40
            windscreen = 0.9 < cam[2] < 1.6 and abs(cam[0]) < 0.5 and cam[1] <= 1.25
            if not (inside or windscreen):
                errs.append(f"{sid} camera is neither in the cabin nor at the windscreen: {cam}")
            for f in figs:
                if f["pose"] in HIP and crown(f) > roof(HIP_Z[f["pose"]] + 0.28 * (f["pose"] == "sit_rear_lean")) + 0.005:
                    errs.append(f"{sid} {f['who']} crown {crown(f):.3f} breaks the roof")
        if sid in KERB_IDS:
            for f in figs:
                if f["pose"].startswith("stand") and door_clear((f["pos"][0], f["pos"][2])) < 0.25 \
                        and not (f["pos"][2] < 0.15 and f["pos"][0] > -1.85):
                    errs.append(f"{sid} {f['who']} stands in the door's swing")
                if f["pose"].startswith("stand") and f["pos"][0] > -1.20:
                    errs.append(f"{sid} {f['who']} is inside the car's skin")
    return errs


MUSIC = {
    "a": {"file": "audio/music/skyline_car_song.mp3", "role": "car radio, the same station the club was playing",
          "song_in_s": 101.6, "film_in_s": 0.0, "film_out_s": 20.0,
          "killed_by": "shot 09: she turns the dial, hard cut on the click (1.3 s into the shot)"},
    "b": {"file": "audio/music/neon_drive_bed.wav", "role": "the next station, which the car lands on",
          "song_in_s": 0.0, "film_in_s": 20.0, "film_out_s": None,
          "killed_by": "hard cut into shot 24"},
}
ROOM_TONE = {"file": "audio/sfx/part4/club_room_tone.wav (01-03) + audio/sfx/street.wav (04-06) "
                     "+ audio/sfx/engine.wav (07-24, ducked)",
             "from_s": 0.0, "to_s": "end"}
VOICES = {"MARV": "jean (as Parts 1-3)", "GUS": "javert (as Parts 1-3)",
          "DESTINY": "eponine (as Part 3)"}

MOTIFS = {}


def push(cam, tgt, k=0.07):
    """A short straight push toward the target, 7 percent of the distance."""
    return [round(c + (t - c) * k, 7) for c, t in zip(cam, tgt)]


def norm(s):
    return " ".join(s.lower().replace("\u2019", "'").split()).rstrip(".")


def main():
    errs = []
    board, render = [], []
    at = 0
    prev = None
    silent = 0
    MUSIC["a"]["film_out_s"] = round(sum(s[2] for s in SHOTS if int(s[0]) < 9)
                                     + HAND["move"]["at_s"] + HAND["move"]["dur_s"], 2)
    MUSIC["b"]["film_out_s"] = round(sum(s[2] for s in SHOTS[:-1]), 2)
    errs += rig_errors()
    for (sid, name, dur, height, lens, cam, tgt, props, frame, dialogue, sfx) in SHOTS:
        frames = round(dur * FPS)
        figs = FIGS[sid]
        poses = {f["who"]: f["pose"] for f in figs}
        if not 2.0 <= dur <= 3.8:
            errs.append(f"{sid} duration {dur}")
        if prev == (height, lens):
            errs.append(f"{sid} repeats height+lens {height} {lens}mm")
        prev = (height, lens)
        if dialogue:
            words = sum(len(t.split()) for _, t in dialogue)
            if words / 4.0 + 0.3 > dur + 1e-9:
                errs.append(f"{sid} line too long: {words} words in {dur}s")
        else:
            silent += 1
            if not frame.startswith(("Insert", "The club", "Inside", "From", "The kerb")):
                errs.append(f"{sid} has no line and is not a declared insert")
        render.append({"id": sid, "frames": frames, "lens": lens, "cam": cam, "tgt": tgt,
                       "cam1": push(cam, tgt), "tgt1": tgt, "move": False,
                       "figs": [dict(f, head=HEAD[f["pose"]], foot=FOOT[f["pose"]], model=f"media/cast_sh2/{f['who']}.glb",
                                     clip=CLIP[f["pose"]], scale=SCALE[f["who"]], origin=origin(f),
                                     **({"jaw": "vo_envelope"} if JAW.get(sid) == f["who"] else {}))
                                for f in figs],
                       "props": props})
        out = MUSIC["a"]["film_out_s"]
        board.append({
            "id": sid, "name": name, "in_s": round(at / FPS, 2), "dur_s": dur, "frames": frames,
            "in_frame": at, "camera": f"{height} {lens}mm", "poses": poses,
            "motion": [m for m in ([f"{JAW[sid]} jaw swap on the line"] if sid in JAW else [])
                       + [f"{p['name']} {p['move']['turn_deg']} deg in {p['move']['dur_s']} s"
                          for p in props if "move" in p]],
            "in_frame_line": frame, "props": [p["name"] for p in props],
            "audio": {"dialogue": [{"speaker": s, "text": t} for s, t in dialogue],
                      "music": "radio A (the club's station)" if at / FPS < out else "radio B (new station)",
                      "sfx": sfx},
            "asset": f"audio/vo/part4/s{sid}.wav" if dialogue else "room tone",
        })
        at += frames
    total = at

    if not 20 <= len(SHOTS) <= 24:
        errs.append(f"{len(SHOTS)} shots")
    if not 50 * FPS <= total <= 60 * FPS:
        errs.append(f"total {total} frames")
    if MUSIC["b"]["film_out_s"] >= total / FPS:
        errs.append("music B out is not before the film end")
    if MUSIC["a"]["song_in_s"] + MUSIC["a"]["film_out_s"] > 224.7:
        errs.append("radio A runs past the end of skyline_car_song.mp3")

    p3 = json.load(open(os.path.join(CORNER, "part3", "storyboard", "storyboard.json")))
    p3_lines = {norm(d["text"]) for s in p3["shots"] for d in s["audio"]["dialogue"]}
    motifs = {norm(k) for k in MOTIFS}
    counts = {}
    for s in board:
        for d in s["audio"]["dialogue"]:
            n = norm(d["text"])
            if n in p3_lines:
                errs.append(f"{s['id']} reuses a Part 3 line: {d['text']}")
            counts.setdefault(n, []).append(s["id"])
    for n, ids in counts.items():
        if len(ids) > 1 and n not in motifs:
            errs.append(f"line repeated and not declared a motif ({','.join(ids)}): {n}")
    for k in motifs:
        if len(counts.get(k, [])) < 2:
            errs.append(f"declared motif is not said twice: {k}")

    json.dump({"fps": FPS, "shots": render}, open(os.path.join(HERE, "shots.json"), "w"), indent=1)
    json.dump({"title": "Part 4 - The Lift", "width": 720, "height": 1280, "fps": FPS,
               "frames": total, "seconds": total / FPS,
               "pose_rule": " | ".join(sorted(POSES)) + " (held per shot; motion is rigid props + jaw swap only)",
               "music": MUSIC, "room_tone": ROOM_TONE, "voices": VOICES, "motifs": MOTIFS,
               "shots": board},
              open(os.path.join(HERE, "storyboard", "storyboard.json"), "w"), indent=1)

    print(" + ".join(str(round(d * FPS)) for _, _, d, *_ in SHOTS), f"= {total} frames = {total / FPS:.1f} s")
    print(f"{len(SHOTS)} shots, {min(s[2] for s in SHOTS)}-{max(s[2] for s in SHOTS)} s each, {silent} silent inserts")
    if errs:
        raise SystemExit("RULE ERRORS: " + "; ".join(errs))
    print("rules ok")


if __name__ == "__main__":
    main()
