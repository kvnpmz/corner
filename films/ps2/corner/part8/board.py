from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from math import ceil

root = Path(__file__).parent
lines = [l.strip().split(" | ") for l in (root / "SCRIPT.md").read_text().splitlines() if " | " in l]
gaps = dict(
    zip(
        [l[0] for l in lines],
        [0, 1, 6, 13, 16, 11, 9, 4, 10, 4, 6, 5, 70, 10, 5, 17, 9, 9, 6, 4, 330, 3, 8, 13, 18, 17, 17],
        strict=True,
    )
)
cams = {
    "dash": ([-0.62, 1.111, 0.207], [0.018, 1.048, -0.17], 73, "MG", "across Marv", "ties, wheel"),
    "marv": ([-0.081, 1.057, 0.297], [-0.411, 1.08, -0.152], 49, "M", "push", "passenger"),
    "gus": ([0.034, 1.081, 0.265], [0.394, 1.086, -0.145], 46, "G", "push", "driver"),
    "front": ([0.433, 1.067, 0.36], [0.42, 1.078, -0.178], 51, "G", "hold", "plum"),
    "heart": ([-0.385, 1.11, 0.358], [-0.419, 1.081, -0.15], 45, "M", "push", "passenger"),
    "window": ([1.24, 1.13, 0.174], [0.423, 0.998, -0.17], 48, "GM", "slide", "window"),
    "menu": ([0.135, 1.18, -0.45], [1.44, 1.245, 0.266], 58, "", "rack", "menu & speaker"),
    "lane": ([-3.18, 2.08, 5.25], [0.24, 0.83, 0.16], 55, "", "follow", "coupe"),
    "line": ([-0.12, 1.112, -0.34], [0.15, 0.99, 4.8], 57, "", "hold", "brake lights"),
    "dream": ([-0.023, 1.12, 0.347], [-0.41, 0.961, -0.11], 64, "M", "tilt", "imagined slip"),
    "rim": ([0.267, 1.069, -0.019], [0.592, 0.864, 0.193], 54, "G", "drop", "wheel"),
    "pay": ([0.56, 1.156, -0.336], [1.13, 1.002, 0.066], 57, "G", "hold", "payment"),
    "serve": ([0.38, 1.13, -0.28], [0.994, 1.01, 0.021], 53, "G", "follow", "bag"),
    "pass": ([-0.048, 1.2, 0.378], [0, 0.836, -0.012], 68, "MG", "follow", "bag"),
    "slip": ([-0.356, 1.16, -0.129], [-0.382, 0.876, 0.129], 46, "M", "follow", "thermal paper"),
    "pocket": ([-0.167, 0.904, 0.222], [-0.47, 0.827, -0.088], 49, "M", "follow", "lapel"),
    "four": ([0.382, 1.166, -0.06], [0.718, 0.972, 0.095], 52, "G", "follow", "double"),
    "food": ([0.508, 1.155, -0.135], [0.352, 0.949, 0.082], 51, "G", "hold", "pickles"),
    "plum": ([0.143, 1.064, 0.325], [0.366, 0.941, -0.073], 58, "G", "tilt", "lapel"),
}
edit = [
    ("interrupt", "wait", 0, "marv", "Lunge and recoil."),
    ("flinch", "what", -11, "gus", "Look for danger."),
    ("emergency", "destiny", -2, "marv", "Urgency evaporates."),
    ("soften", "three", -26, "front", "Gives him that one."),
    ("order", "three", 4, "menu", "Add one for Destiny."),
    ("extra", "double", -24, "window", "Practised precision."),
    ("turn", "buns", -34, "marv", "Wait for the head turn."),
    ("answer", "seeds", -3, "front", "Gus barely turns."),
    ("catch", "he", -10, "marv", "Eyes first."),
    ("identity", "ex", -2, "gus", "Let the question play over Gus."),
    ("patience", "guy", -2, "dash", "Back to the road."),
    ("roll", "receipt", -70, "lane", "Ease around bend."),
    ("brake", "receipt", -27, "line", "Arrive in line."),
    ("request", "receipt", 12, "heart", "Eyes on the horizon."),
    ("resign", "why", -5, "gus", "Hope then resignation."),
    ("imagine", "grandkids", -3, "dream", "Fifty years ahead."),
    ("family", "grandma", -6, "marv", "Address the kids."),
    ("reality", "kiss", -4, "front", "Point out a tiny omission."),
    ("patienceAgain", "years", -2, "marv", "Gus has misunderstood."),
    ("depart", "back", -346, "gus", "Hold his face."),
    ("go", "back", -324, "line", "Brake lights go out. The wagon slips ahead."),
    ("advance", "back", -300, "lane", "Move under canopy."),
    ("release", "back", -284, "rim", "Gus releases the wheel."),
    ("pay", "back", -268, "pay", "Window opens and card taps."),
    ("receive", "back", -231, "serve", "Weight changes hands."),
    ("pass", "back", -194, "pass", "Across the cabin."),
    ("save", "back", -153, "slip", "Peel and smooth."),
    ("keepsake", "back", -109, "dream", "Marv looks down and allows himself a private smile."),
    ("precious", "back", -73, "pocket", "Place under lapel."),
    ("special", "back", -39, "four", "Another parcel."),
    ("ask", "back", -17, "marv", "Marv looks up."),
    ("admit", "yeah", -6, "gus", "Direct answer."),
    ("inspect", "burger", 8, "food", "Consider those buns."),
    ("approach", "car", -4, "front", "The invitation."),
    ("lapel", "suit", -15, "plum", "The clincher."),
    ("agree", "girlfriend", -14, "marv", "Nod, then concern."),
    ("forward", "cab", -18, "front", "No doubt at all."),
]


def compose(perf):
    p = {r["id"]: r for r in perf}
    spans = [max(0, p[k]["start"] + off) for _, k, off, *_ in edit] + [perf[-1]["end"] + 14]
    shots = []
    for (sid, k, off, view, beat), a, b in zip(edit, spans, spans[1:]):
        assert b > a, (sid, a, b)
        pos, aim, fov, vis, move, prop = cams[view]
        live = [r for r in perf if r["start"] < b and r["end"] > a]
        speakers = list(dict.fromkeys(r["speaker"] for r in live))
        place = (
            "speaker"
            if a < p["receipt"]["start"] - 70
            else "queue"
            if a < p["back"]["start"] - 300
            else "pickup"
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
                props="till slip" if sid == "keepsake" else prop,
                blocking=dict(
                    M=[-0.42, 1.05, -0.18],
                    G=[0.42, 1.05, -0.18],
                    wheel=[0.42, 0.752, 0.205],
                    driverSide="+X",
                ),
                hands=beat if place == "pickup" else "G on wheel, M on knees or miming paper",
                sound={
                    "speaker": "idle, hiss",
                    "queue": "indicator, radio",
                    "pickup": "glass, paper, cloth",
                }[place],
                transition="cut",
                anchor=[k, off],
            )
        )
    return dict(gaps=gaps, frames=spans[-1], shots=shots)


def write(board, name):
    path = root / "storyboard" / name
    path.with_suffix(".json").write_text(json.dumps(board, indent=1))
    md = [
        "# The Fourth Burger • " + name,
        "30 fps • [in, out) • speaker • queue • pickup",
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
            {"speaker": "#834733", "pickup": "#443339", "queue": "#354149"}[s["location"]],
        )
        if not w or s["setup"] in (
            "slip",
            "food",
            "serve",
            "menu",
            "pay",
            "line",
            "lane",
            "pass",
            "pocket",
            "four",
        ):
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
                    "#284055" if m else "#7f4851",
                )
                oval(cx, cy, r, r * 1.24, "#df9873" if m else "#945535")
                oval(cx, cy - r, r, 0.36 * r, "#382420" if m else "#e0b35e")
                for j in [-1, 1]:
                    oval(cx + r * (j * 0.36 + (0.13 if m else -0.13)), cy, 0.1 * r, 3, "#29191a")
                oval(cx, cy + 0.57 * r, 0.22 * r, 5 if z in s["speakers"] else 1, "#57292a")
                if r < 48:
                    g.polygon(
                        [
                            (cx - 11, cy + 1.54 * r),
                            (cx + 11, cy + 1.54 * r),
                            (cx + 14, 235),
                            (cx - 14, 235),
                        ],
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
        t = a + (int(9.3 * len(l.split())) + 10)
        events.append(dict(id=k, speaker=w, start=a, end=t, direction=d))
    if not (root / "storyboard/initial.json").exists():
        write(compose(events), "initial")
