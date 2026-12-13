from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from math import ceil

root = Path(__file__).parent
lines = [l.strip().split(" | ") for l in (root / "SCRIPT.md").read_text().splitlines() if " | " in l]
gaps = dict(
    zip(
        [l[0] for l in lines],
        [25, 4, 190, 5, 5, 70, 6, 4, 4, 4, 2, 3, 5, 13, 4, 3, 13, 5, 3, 5, 32, 6, 11, 10, 15, 14, 12, 121, 9],
        strict=True,
    )
)
cams = {
    "endcall": ([0.081, 1.528, 0.45], [0.172, 1.259, 0.76], 47, "M", "over his shoulder", "End call"),
    "clockpush": ([0.424, 1.184, 0.661], [0.301, 0.827, 0.003], 44, "", "push in slowly", "8 AM to noon"),
    "chest": (
        [0.657, 1.607, 0.739],
        [0.048, 0.906, 0.162],
        52,
        "M",
        "follow the visitor",
        "ginger cat, handset",
    ),
    "wake": ([0.46, 1.35, 0.78], [0.066, 0.90, -0.042], 60, "M", "rise with him", "phone at ear, clock"),
    "sit": ([0.23, 1.51, 1.028], [-0.038, 1.359, 0.422], 50, "M", "watch the smile", "receiver"),
    "collapse": (
        [0.619, 1.473, 1.044],
        [0.0, 1.006, 0.251],
        56,
        "M",
        "follow fall and settling cat",
        "pillow, cat, handset",
    ),
    "lunch": ([0.176, 1.457, 0.41], [-0.04, 0.897, -0.052], 45, "M", "hold", "phone against ear"),
    "dial": ([-0.008, 0.991, -0.013], [0.058, 1.238, 0.224], 57, "M", "thumb taps contact", "call Gus"),
    "mark": ([0.037, 1.098, 0.348], [0.408, 1.046, -0.154], 55, "G", "read the eyes", "rim"),
    "cream": ([0.416, 1.041, 0.218], [0.421, 0.82, -0.147], 76, "G", "tilt", "cream cotton"),
    "side": ([0.703, 1.112, 0.435], [0.18, 0.958, -0.161], 84, "MG", "lean in", "wheel"),
    "mortified": ([-0.017, 1.141, 0.36], [-0.438, 1.026, -0.123], 55, "M", "tighten", "speakerphone"),
    "call": ([-0.548, 1.216, 0.026], [-0.562, 0.905, 0.132], 61, "M", "float", "live call"),
    "curb": ([3.48, 1.31, 5.099], [0.12, 0.76, 0.57], 57, "", "settle on arrival", "pink coupe"),
    "phone": ([0.33, 1.226, 0.162], [0.325, 0.74, 0.008], 42, "", "creep in", "phone"),
    "bed": ([0.218, 1.35, 0.421], [-0.022, 0.84, 0.029], 49, "M", "drift down", "pillow"),
    "close": ([-0.094, 1.319, 0.195], [-0.037, 0.894, -0.057], 48, "M", "push in", "pillow"),
    "passenger": ([-0.308, 1.103, 0.556], [-0.437, 0.973, -0.134], 60, "M", "drift", "phone in hand"),
    "mcu": ([-0.081, 1.057, 0.297], [-0.413, 1.083, -0.159], 50, "M", "push", "open collar"),
    "tee": ([-0.41, 0.943, 0.408], [-0.414, 0.826, -0.132], 43, "M", "tilt down", "navy lapels"),
    "driver": ([-0.024, 1.154, 0.414], [0.415, 0.979, -0.124], 61, "G", "follow eyes", "wheel"),
    "gcu": ([0.034, 1.081, 0.265], [0.394, 1.086, -0.145], 46, "G", "push", "wheel rim"),
    "duo": ([-0.704, 1.084, 0.416], [-0.166, 0.981, -0.172], 85, "MG", "push", "dashboard"),
    "entry": ([-1.313, 1.458, 2.536], [0.099, 1.259, 0.094], 49, "MG", "slide past rack", "oak counter"),
    "rack": ([-0.069, 1.47, 1.19], [0.409, 1.403, 0.093], 53, "G", "follow hanger", "plum suit"),
    "friend": ([0.204, 1.646, 0.522], [-0.273, 1.636, 0.021], 43, "M", "push", "rail"),
    "pick": ([1.18, 1.689, 1.96], [0.024, 1.406, 0.117], 54, "MG", "track", "hanger"),
    "him": ([-0.167, 1.681, 0.44], [0.26, 1.64, 0.02], 46, "G", "drift in", "plum shoulder"),
    "idea": ([-0.83, 1.46, 2.01], [-1.04, 1.26, 0.841], 56, "", "push", "lettering service"),
    "cloth": ([0, 1.67, 0.87], [0, 1.56, -1.36], 47, "", "track rings", "curtain"),
    "blade": ([-0.217, 1.399, 0.637], [-0.285, 1.33, 0.096], 42, "M", "settle", "tie"),
    "both": ([0, 1.53, 2.127], [0, 1.336, 0], 48, "MG", "slow push", "matching silk"),
    "satisfied": ([-0.078, 1.606, 0.821], [0.244, 1.555, 0.032], 48, "G", "hold", "plum lapel"),
    "answer": ([0.077, 1.6, 0.826], [-0.245, 1.55, 0.037], 48, "M", "hold", "teal lapel"),
}
edit = [
    ("wake", "shout", -25, "wake", "Eight. Phone at his ear. Bolt upright with the first breath."),
    ("rise", "shout", -2, "sit", "One great shout. Then listen. A satisfied smile."),
    ("hangup", "food", -183, "endcall", "Taps to end the call. The screen goes dark."),
    (
        "drop",
        "food",
        -167,
        "collapse",
        "Falls back on the pillow. Lowers the handset. A cat pads up the quilt, curls on his chest and falls asleep.",
    ),
    ("hours", "food", -115, "clockpush", "The light warms as the numbers change from eight to twelve."),
    (
        "noon",
        "food",
        -51,
        "chest",
        "Marv stirs under the sleeping cat. Ears up. Only now does he pick up the phone.",
    ),
    ("dial", "food", -23, "dial", "Thumb hits call. Gus answers."),
    ("hungry", "food", -3, "lunch", "Marv orders a lift."),
    ("punch", "slept", -6, "close", "Perfectly reasonable."),
    ("curb", "done", -66, "curb", "Pink coupe pulls to a stop at Marv's. Two toots."),
    ("pickup", "done", -42, "duo", "Going for lunch. Radio on. Phone rings."),
    ("speaker", "done", -26, "call", "Incoming call from Destiny. Accept on speaker."),
    ("recall", "done", 9, "mcu", "Marv registers the date."),
    ("early", "time", -7, "driver", "Both hands on wheel."),
    ("inspect", "wear", 2, "mcu", "Marv attentive."),
    ("proud", "coat", 13, "passenger", "Offers his chest."),
    ("underneath", "under", -3, "tee", "Tilt to slogan."),
    ("romance", "met", -8, "mcu", "The shirt means something."),
    ("objection", "hell", -13, "mortified", "Let the penny drop."),
    ("relay", "change", -6, "mcu", "Turns toward driver."),
    ("seen", "both", -3, "mark", "Eyes go to phone before the head."),
    ("privacy", "video", -7, "gcu", "Gus quietly alarmed."),
    ("audio", "no", -7, "passenger", "Looks from screen to Gus."),
    ("order", "rules", -4, "duo", "They digest each item in turn."),
    ("linen", "rules", 18, "cream", "Same damn shirt."),
    ("look", "rules", 46, "side", "Both resolve to fix this."),
    ("signal", "shop", -7, "driver", "Spots shop. Signals."),
    ("inside", "ring", -27, "entry", "Door chime. Men looking through stock."),
    ("pocket", "ring", -4, "rack", "A jacket comes off the rail."),
    ("trunk", "safe", -4, "friend", "Marv nods outside."),
    ("again", "plum", -21, "pick", "Gus dithers with the hanger."),
    ("confide", "effort", -12, "him", "Eyes fall. Then come up to Marv."),
    ("kind", "help", -19, "friend", "Amusement gives way to affection."),
    ("really", "two", -11, "him", "A small smile."),
    ("thought", "yeah", -4, "friend", "Something down at the counter."),
    ("letters", "shirts", -101, "idea", "Lettering while you wait."),
    ("draw", "shirts", -77, "cloth", "Curtain whips closed."),
    ("straight", "shirts", -59, "blade", "Hand leaves tie. Let them read."),
    ("double", "shirts", -26, "both", "Show both men."),
    ("terms", "shirts", 6, "satisfied", "Gus turns."),
    ("kept", "did", -6, "answer", "Marv answers."),
    ("ready", "did", 14, "both", "Together. Turn forward. Nod."),
]


def compose(perf):
    p = {r["id"]: r for r in perf}
    spans = [max(0, p[k]["start"] + off) for _, k, off, *_ in edit] + [perf[-1]["end"] + 41]
    shots = []
    for (sid, k, off, view, beat), a, b in zip(edit, spans, spans[1:]):
        assert b > a, (sid, a, b)
        pos, aim, fov, vis, move, prop = cams[view]
        live = [r for r in perf if r["start"] < b and r["end"] > a]
        speakers = list(dict.fromkeys(r["speaker"] for r in live))
        place = (
            "curb"
            if view == "curb"
            else "bedroom"
            if view in ("wake", "sit", "collapse", "lunch", "dial", "close", "endcall", "chest", "clockpush")
            else "coupe"
            if a < p["ring"]["start"] - 27
            else "shop"
        )
        shots.append(
            dict(
                id=sid,
                start=a,
                end=b,
                duration=b - a,
                location=place,
                setup=view,
                position=pos,
                target=aim,
                vfov=fov,
                movement=move,
                visible=list(vis),
                speakers=speakers,
                offscreen=[w for w in speakers if w not in vis],
                listeners=[w for w in vis if w not in speakers],
                lines=[r["id"] for r in live],
                direction=beat,
                action=[r["direction"] for r in live],
                props=prop,
                blocking={
                    "curb": {"car": [0, 0, 0]},
                    "bedroom": {
                        "M": [-0.038, 1.343, 0.42] if view == "sit" else [-0.038, 0.862, -0.042],
                        "clock": [0.312, 0.811, -0.04],
                    },
                    "coupe": {
                        "M": [-0.414, 1.055, -0.181],
                        "G": [0.414, 1.055, -0.181],
                        "wheel": [0.42, 0.752, 0.205],
                    },
                    "shop": {
                        "M": [-0.285, 1.598, -0.014],
                        "G": [0.285, 1.598, -0.014],
                        "rail": [0.845, 1.507, 0.397],
                    },
                }[place],
                telephone=[r["id"] for r in live if r["speaker"] == "D" or r["id"] == "again"],
                hands={
                    "coupe": "G on rim, M on handset",
                    "bedroom": {
                        "hangup": "thumb ends call",
                        "drop": "handset goes down, hand opens on quilt",
                        "hours": "handset beside Marv",
                        "noon": "reach after waking",
                        "dial": "thumb calls Gus",
                    }.get(sid, "phone to ear"),
                    "shop": "G at rack before change. M adjusts silk",
                    "curb": "brake and stop",
                }[place],
                sound={
                    "curb": "engine, pickup horn",
                    "bedroom": {
                        "drop": "pillow, handset, paws on cloth",
                        "hours": "ticks and room tone",
                        "noon": "stomach growl, cat moves off",
                    }.get(sid, "bedding, alarm, phone"),
                    "coupe": "radio, road and speaker",
                    "shop": "bell, hangers, silk",
                }[place],
                transition="cut",
                anchor=[k, off],
            )
        )
    return dict(frames=spans[-1], shots=shots)


def write(board, name):
    path = root / "storyboard" / name
    path.with_suffix(".json").write_text(json.dumps(board, indent=1))
    md = [
        "# Dress Code • " + name,
        "30 fps • [in, out) • bedroom • curb • coupe • shop",
        "",
    ]
    panels = board["shots"]
    im = Image.new("RGB", (1100, ceil(len(panels) / 5) * 315), "#201d22")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 15)
    for i, s in enumerate(panels):
        x = i % 5 * 220 + 6
        y = i // 5 * 315 + 4
        a, b = s["start"], s["end"]
        w = s["visible"]
        title = f"{s['id']}  {a}–{b}"
        md += [
            f"## {title} · {s['setup']} · {s['duration']}f",
            f"{s['position']} → {s['target']} • {s['vfov']}° • {s['movement']} • {s['props']}",
            f"In view {w} • listening {s['listeners']} • off {s['offscreen']} • {s['lines']}",
            (s["direction"] + " " + " ".join(s["action"])).rstrip(),
            s["hands"] + " • " + s["sound"],
            "",
        ]
        d.text((x, y), title, font=font, fill="#ffe1a8")
        tile = Image.new("RGB", (198, 255), "#deac76")
        g = ImageDraw.Draw(tile)
        g.rectangle((0, 50, 200, 205), "#984442")

        def oval(cx, cy, r, h, col):
            g.ellipse((cx - r, cy - h, cx + r, cy + h), col)

        g.rectangle(
            (0, 40, 198, 223),
            {"shop": "#5b3631", "bedroom": "#586187", "curb": "#bb8868", "coupe": "#383042"}[s["location"]],
        )
        if not w or s["setup"] in ("tee", "blade", "cream", "call"):
            g.rounded_rectangle((24, 69, 174, 183), 12, "#172635")
            g.text((98, 126), s["props"], anchor="mm", font=font)
        else:
            for z in w:
                m = z == "M"
                cx = (47 if m else 152) if len(w) > 1 else 99
                r = min(69, int(2120 / s["vfov"])) if len(w) == 1 else 26
                cy = 96
                oval(
                    cx,
                    cy + r * 3,
                    r * 1.9,
                    2 * r,
                    "#284055"
                    if m
                    else "#ebdbc1"
                    if s["start"] < next(t["start"] for t in panels if t["id"] == "straight")
                    else "#7f4851",
                )
                oval(cx, cy, r, r * 1.24, "#df9873" if m else "#945535")
                oval(cx, cy - r, r, 0.36 * r, "#382420" if m else "#e0b35e")
                for j in [-1, 1]:
                    oval(cx + r * (j * 0.36 + (0.13 if m else -0.13)), cy, 0.1 * r, 3, "#29191a")
                oval(cx, cy + 0.57 * r, 0.22 * r, 5 if z in s["speakers"] else 1, "#57292a")
                if s["id"] in ("double", "terms", "kept", "ready"):
                    g.polygon(
                        [(cx - 11, cy + 1.54 * r), (cx + 11, cy + 1.54 * r), (cx + 14, 235), (cx - 14, 235)],
                        "#241f2b",
                    )
        im.paste(tile, (x, y + 22))
        d.text((x, y + 280), s["movement"] + " " + ",".join(s["speakers"]), font=font, fill="white")
    path.with_suffix(".md").write_text("\n".join(md))
    im.save(path.with_suffix(".png"))


if __name__ == "__main__":
    t = 0
    events = []
    for k, w, l, d in lines:
        a = t + gaps[k]
        t = a + (86 if k == "rules" else int(9.3 * len(l.split())) + 10)
        events.append(dict(id=k, speaker=w, start=a, end=t, direction=d))
    write(compose(events), "initial")
