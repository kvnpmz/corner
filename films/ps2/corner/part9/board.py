from pathlib import Path

root = Path("part9")
lines = [
    tuple(s.strip() for s in row.split("|"))
    for row in (root / "SCRIPT.md").read_text().splitlines()
    if " | " in row
]
import json

gaps = dict(
    zip(
        [r[0] for r in lines],
        [133, 12, 44, 90, 35, 15, 14, 30, 12, 20, 15, 72, 14, 70, 36, 8, 15, 64, 27],
        strict=True,
    )
)


def compose(events):
    t = {e["id"]: e["start"] for e in events}
    end = events[-1]["end"]
    # Shot id, inclusive start, intended cast and camera action.
    cuts = [
        ("arrival", 0, "MG", "Crane up from the pink coupe toward the garden entrance"),
        ("stride", 40, "MG", "Low retreat, the two gifts and two suits"),
        ("guest", 85, "CJ", "Coral turns. Her date ducks under her arm"),
        ("survey", t["hot"] - 8, "MG", "One quick glance across the walk"),
        ("count", t["far"] - 6, "G", "Sideways confirmation"),
        ("book", t["far"] + 31, "P", "Lift from flowers to the white collar"),
        ("priest", t["priest"] - 5, "G", "Follow his eyes back up the path"),
        ("sisters", t["look"] - 81, "BD", "Push through a spray of roses to the veil"),
        ("look", t["look"] - 14, "M", "A different look"),
        ("talk", t["talk"] - 13, "G", "Search Marv’s face"),
        ("hear", t["hear"] - 8, "M", "A small nod"),
        ("hurt", t["hurt"] - 8, "G", "The real question"),
        ("consider", t["what"] - 21, "M", "Ease toward him"),
        ("listen", t["means"] + 14, "G", "A sincere effort to follow"),
        ("straighten", t["once"] - 17, "BD", "A final fuss with the veil"),
        ("heart", t["forever"] - 12, "M", "Come in close for the promise"),
        ("notice", t["eat"] - 47, "D", "The maid of honour sees him"),
        ("eat", t["eat"] - 9, "MD", "The offer"),
        ("mint", t["mint"] - 6, "D", "Counting back to breakfast"),
        ("give", t["mint"] + 39, "MD", "Shared weight. Watch fingers release"),
        ("remember", t["remember"] - 9, "D", "Rise to the surprise"),
        ("answer", t["remember"] + 30, "M", "He has no idea what to say"),
        ("seat", t["seat"] - 6, "D", "She looks beyond his shoulder"),
        ("ours", t["ours"] - 8, "G", "A small correction"),
        ("here", t["here"] - 7, "D", "She points with her eyes"),
        ("weight", t["here"] + 50, "G", "Seedless heels. Plum check"),
        ("how", t["how"] - 18, "G", "He needs a second opinion"),
        ("always", t["always"] - 12, "M", "Let him know"),
        ("axis", end + 13, "GXS", "Across his shoulder to the book"),
        ("find", end + 65, "XS", "A gap opens. He is there"),
        ("held", end + 117, "G", "Gus stops breathing"),
        ("meet", end + 173, "X", "His eyes lift from the book"),
        ("lift", end + 220, "G", "A small smile. A heart rises as their eyes meet"),
    ]
    n = end + 235
    shots = []
    for (k, a, v, desc), (_, b, *_) in zip(cuts, cuts[1:] + [("end", n)]):
        assert b > a, k
        live = [e for e in events if e["start"] < b and e["end"] > a]
        speakers = sorted(set(e["speaker"] for e in live))
        shots.append(
            dict(
                id=k,
                start=a,
                end=b,
                duration=b - a,
                visible=list(v),
                speakers=speakers,
                offscreen=sorted(set(speakers) - set(v)),
                lines=[e["id"] for e in live],
                action=desc,
            )
        )
    return dict(title="Like You Always Do", fps=30, rate=48000, frames=n, shots=shots)


def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# Like You Always Do", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
    im = Image.new("RGB", (1512, 60 * len(b["shots"]) + 70), "#152933")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 21)
    for i, s in enumerate(b["shots"]):
        fields = [
            s["id"],
            str(s["start"]) + "–" + str(s["end"] - 1),
            "".join(s["visible"]),
            s["action"],
            ", ".join(s["lines"]),
        ]
        rows.append("| " + " | ".join(fields) + " |")
        for x, txt in zip([32, 224, 390, 501, 1170], fields):
            d.text((x, 37 + i * 60), txt, fill="#ffcc87" if x == 32 else "#fff1da", font=font)
    p.with_suffix(".md").write_text("\n".join(rows) + "\n")
    im.save(p.with_suffix(".png"))
