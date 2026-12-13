from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from math import ceil

root = Path(__file__).parent
lines = [l.strip().split(" | ") for l in (root / "SCRIPT.md").read_text().splitlines() if " | " in l]
gaps = dict(
    fork=11,
    who=9,
    bed=33,
    there=17,
    here=6,
    eight=10,
    promise=10,
    call=19,
    alone=10,
    why=18,
    soft=14,
    syrup=15,
    private=18,
    first=28,
    years=12,
    please=12,
    gus=102,
    jesus=6,
    out=10,
    cold=11,
    kiss=12,
    no=10,
    seat=15,
    knew=115,
    its=12,
    know=21,
)
cams = {
    "catch": (
        [0.066, 1.266, 1.087],
        [-0.015, 0.851, 0.393],
        43,
        "MG",
        "follow plate left",
        "fork intercepted above the butter",
    ),
    "pair": ([0, 1.28, 1.83], [0, 1.037, 0.02], 57, "MG", "push in", "side by side, red vinyl"),
    "left": ([0.23, 1.28, 0.77], [-0.305, 1.119, 0.04], 46, "M", "drift", "jacket framed above the stack"),
    "right": ([-0.24, 1.29, 0.735], [0.305, 1.14, 0.04], 46, "G", "drift", "fork in foreground"),
    "call": ([-0.18, 1.321, 0.657], [-0.14, 0.833, 0.385], 38, "", "push in", "timer lit on syrup stack"),
    "hush": ([-0.01, 1.043, 0.669], [-0.262, 1.053, 0.147], 53, "M", "descend", "speaker and chin align"),
    "gaze": ([-0.318, 1.24, 0.58], [0.293, 1.18, 0.035], 35, "G", "push in", "eyes away from sleeper"),
    "eyes": ([0.23, 1.232, 0.52], [-0.292, 1.18, 0.045], 36, "M", "push in", "Gus just off lens"),
    "battle": ([0.016, 1.53, 1.045], [0, 0.83, 0.355], 46, "MG", "track right", "hands around plate"),
    "high": ([0, 2.31, 1.46], [0, 0.924, 0.183], 52, "MG", "crane down", "shared breakfast"),
    "sleep": ([0.33, 1.167, 0.67], [-0.221, 1.06, 0.121], 47, "M", "follow nod", "head dips, palm passes"),
    "jolt": ([-0.81, 1.32, 0.48], [0.288, 1.117, 0.037], 46, "MG", "recoil", "sleeping Marv in foreground"),
    "take": ([0, 1.215, 1.612], [0, 1.016, 0.048], 59, "MG", "close in", "both profiles"),
    "lean": ([-0.095, 1.214, 1.075], [-0.143, 1.051, 0.09], 50, "MG", "follow kiss", "faces and contact"),
    "wake": ([-0.125, 1.174, 1.163], [-0.067, 1.09, 0.094], 48, "MG", "hold", "delayed eye contact"),
}
edit = [
    ("steal", "fork", -11, "catch", "Fork drops. Marv slides the whole stack to safety. Tink."),
    ("warning", "fork", 9, "left", "Snap to Marv. Hushed panic goes straight past Gus."),
    ("search", "who", -7, "pair", "Gus turns away from Marv, checks the empty room behind his shoulder."),
    ("proof", "bed", -24, "call", "Reveal the third guest. Hear breath, then the boast."),
    ("pride", "bed", 11, "left", "Smile develops. A glance across for approval."),
    ("stir", "there", -5, "call", "Her voice over the ticking call."),
    ("pillow", "here", -4, "hush", "He folds over the speaker, tender and solicitous."),
    ("job", "eight", 12, "high", "Gus watches Marv nod along, fork lowers."),
    ("vow", "promise", -7, "left", "A solemn undertaking, betrayed by a long blink."),
    ("math", "call", -11, "right", "Gus tries common sense. Fork goes down."),
    ("alone", "alone", -4, "eyes", "Look up sharply. Incredulous."),
    ("breakfast", "why", -10, "pair", "Gus indicates the plate. Marv looks down."),
    ("heat", "soft", -8, "hush", "Offer the palm as if demonstrating radiant heat."),
    ("offer", "syrup", -9, "right", "Eyeline goes to syrup, then cuts over to Marv."),
    ("secret", "private", -9, "eyes", "A private, unexpectedly filthy smile."),
    ("tug", "first", -24, "battle", "A stealthy grab checked by the palm. Scrape."),
    ("plea", "years", -6, "left", "His bravado slips. Wait for the difficult admission."),
    ("yield", "please", -4, "right", "We hear the question over Gus melting. Fingers retreat."),
    ("down", "please", 38, "sleep", "A smile. Chin folds. Snore, then Gus tests for life."),
    ("ghost", "gus", -13, "jolt", "Voice from below. Gus jumps, comes down embarrassed."),
    ("check", "out", -5, "take", "Gus checks his friend once more. Hand down."),
    ("favor", "kiss", -6, "call", "The speaker makes a proposal."),
    ("never", "kiss", 24, "gaze", "Listen, then refuse without turning."),
    ("price", "seat", -7, "right", "Unmoved until the last word. Eyes first."),
    ("terms", "knew", -87, "take", "Head follows. Weight shifts toward Marv."),
    ("seal", "knew", -49, "lean", "Pucker. Contact. A loud smack. Freeze close."),
    ("dream", "knew", -5, "wake", "Eyes closed, one corner lifts. Gus stays in close."),
    ("morning", "know", -11, "lean", "Marv looks right at him. Gus registers it. Service bell."),
]


def compose(perf):
    p = {r["id"]: r for r in perf}
    spans = [max(0, p[k]["start"] + off) for _, k, off, *_ in edit] + [perf[-1]["end"] + 38]
    shots = []
    for (sid, k, off, view, beat), a, b in zip(edit, spans, spans[1:]):
        assert b > a, (sid, a, b)
        pos, aim, fov, vis, move, prop = cams[view]
        live = [r for r in perf if r["start"] < b and r["end"] > a]
        speakers = list(dict.fromkeys(r["speaker"] for r in live))
        if sid == "morning":
            move = "widen as Gus recoils"
        if sid == "steal":
            move = "follow the plate, cut on the warning"
        if sid == "price":
            move = "tighten on the eyes"
        acting = {
            "steal": "G tines down on 12. M holds rim.",
            "tug": "G reaches to the right rim. M checks his hand on the far side.",
            "down": "M rests on vinyl side of stack. G waves in front of him.",
            "ghost": "G retracts hand on hearing his name.",
            "seal": "Both hands planted as Gus leans sideways.",
        }
        cue = {
            "steal": "scrape, fork tink",
            "proof": "breath on phone",
            "math": "fork down",
            "tug": "porcelain scrape",
            "yield": "plate returns, music winds down",
            "down": "snore and exhale",
            "seal": "cloth, Mwah and smack",
            "morning": "pass bell",
        }
        shots.append(
            dict(
                id=sid,
                start=a,
                end=b,
                duration=b - a,
                location="Sunny Side booth",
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
                hands=acting.get(
                    sid,
                    "G holds fork, M guards far rim"
                    if a < 350
                    else "M guards far rim, G elbow on edge"
                    if a < 840
                    else "palms down by stack",
                ),
                sound=cue.get(sid, "room and soft radio" if a < 860 else "room, no music"),
                foreground="Marv fingers" if view == "call" else prop,
                transition="cut",
            )
        )
    return dict(frames=spans[-1], shots=shots)


def write(board, name):
    path = root / "storyboard" / name
    path.with_suffix(".json").write_text(json.dumps(board, indent=1))
    md = [
        "# Bed and Breakfast • " + name,
        "30 fps • [in, out) • Sunny Side • straight cuts • room, radio and speakerphone. Marv guards the left rim. Gus works the fork then the right rim. Hands fall away after the truce.",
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

        ins = s["setup"] in ("catch", "battle", "call")
        if not ins:
            for z in w:
                m = z == "M"
                sl = 18 <= i < 27 and m
                cx = (45 if m else 154) if len(w) > 1 else 98
                if i >= 24:
                    cx = 60 if m else (125 if i in [25, 26] else 145)
                cy = 90 + sl * 30
                r = 36 if len(w) > 1 else 64
                oval(cx, cy + 106, r * 1.7, 78, "#232e49" if m else "#ffedcb")
                oval(cx, cy, r, r * 1.25, "#e28c60" if m else "#945535")
                oval(cx, cy - r, r, 0.36 * r, "#412a23" if m else "#dfa34c")
                for j in [-1, 1]:
                    oval(cx + r * (j * 0.36 + (0.13 if m else -0.13)), cy, r * 0.1, 1 if sl else 4, "black")
                oval(cx, cy + 0.57 * r, 0.22 * r, 5 if z in s["speakers"] else 1, "#542431")
        y0 = 120 if ins else 226
        rad = 88 if ins else 39
        g.rectangle((0, y0 - 42, 201, 260), "#72422a")
        cx = 100 if ins else 84
        oval(cx, y0, rad * 1.11, rad * 0.68, "ivory")
        oval(cx, y0, rad, rad * 0.6, "#de8730")
        g.rounded_rectangle(
            (cx - rad * 0.65, y0 - rad * 0.38, cx + rad * 0.65, y0 + rad * 0.38), 6, "#102330"
        )
        g.text((cx, y0), "DESTINY" if ins else "•••", anchor="mm", fill="white", font=font)
        if ins and w:
            for j, c in [(-1, "#e28c60"), (1, "#945535")]:
                g.line((100 + 130 * j, 225, 100 + 72 * j, 140), c, 26)
        im.paste(tile, (x, y + 22))
        d.text((x, y + 280), s["movement"] + " " + ",".join(s["speakers"]), font=font, fill="white")
    path.with_suffix(".md").write_text("\n".join(md))
    im.save(path.with_suffix(".png"))


if __name__ == "__main__":
    t = 0
    events = []
    for k, w, l, d in lines:
        a = t + gaps[k]
        t = a + int(9.3 * len(l.split())) + 10
        events.append(dict(id=k, speaker=w, start=a, end=t, direction=d))
    write(compose(events), "initial")
