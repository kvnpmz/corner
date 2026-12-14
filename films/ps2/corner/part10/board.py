from pathlib import Path

root = Path("part10")
lines = [
    tuple(s.strip() for s in row.split("|"))
    for row in (root / "SCRIPT.md").read_text().splitlines()
    if " | " in row
]
import json

gaps = dict(
    zip(
        [r[0] for r in lines],
        [0,51,10,19,10,10,34,21,22,12,52,239,60,10,37,8,90,62,5,32,34],
        strict=True,
    )
)


def compose(events):
    t = {e["id"]: e["start"] for e in events}
    end = events[-1]["end"]
    # Shot id, inclusive start, intended cast and camera action.
    cuts = [
        ("lift",0,"G","Continue the smile and heart"),
        ("traffic",18,"GXSLV","A stream of guests cuts the axis"),
        ("left",46,"G","Late to move. The double stays level"),
        ("stride",t["dance"]-5,"MG","Track both men towards us"),
        ("answer",t["answer"]-6,"G","Check the book over Marv"),
        ("study",t["names"]-9,"M","Track the confession"),
        ("and",t["and"]-6,"G","One brow, no judgement"),
        ("notes",t["notes"]-5,"M","A little emphasis with the free hand"),
        ("ache",t["read"]-30,"DB","Shift off a heel, find Marv"),
        ("heel",t["read"]-2,"D","She lets one shoe dangle"),
        ("read",t["read"]+20,"M","The terrible price of her smile"),
        ("advice",t["class"]-17,"G","A moment of recognition"),
        ("uniform",t["school"]-21,"MG","The dress code"),
        ("school",t["school"]-4,"T","An unsolicited recommendation"),
        ("saturday",t["saturday"]-6,"G","Inspect him downwards"),
        ("denim",t["rules"]-42,"T","Wide jeans and flip-flops"),
        ("rules",t["rules"]-7,"T","Shoulders go up. Grin breaks through"),
        ("row",t["rehearse"]-186,"MGXS","Places in the front row"),
        ("almost",t["rehearse"]-132,"GX","A lift of the double"),
        ("reply",t["rehearse"]-92,"X","His turn"),
        ("rise",t["rehearse"]-66,"P","The priest calls them up"),
        ("stand",t["rehearse"]-39,"MGXS","Up together"),
        ("rehearse",t["rehearse"]-5,"M","Practice under his breath"),
        ("bride",t["sit"]-81,"B","The bride steps out into the light"),
        ("procession",t["sit"]-57,"BD","The sisters make the entrance"),
        ("notice",t["sit"]-31,"M","A glance down"),
        ("sit",t["sit"]-6,"M","Formal bow"),
        ("what",t["what"]-9,"D","Test what she heard"),
        ("chair",t["was"]-36,"M","Palm opens over spare chair"),
        ("offer",t["was"]-4,"MD","The two of them with the chair between"),
        ("was",t["was"]+26,"M","His explanation"),
        ("eyes",t["feet"]+26,"D","She follows his gaze, then smiles"),
        ("sister",t["save"]-44,"BD","Her sister reaches for her"),
        ("save",t["save"]-9,"D","A parting request"),
        ("return",t["taken"]-37,"MT","Back to the vacant chair"),
        ("taken",t["taken"]-11,"T","Bent over, eyes wide"),
        ("yeah",t["yeah"]-3,"M","Instant answer"),
        ("question",t["are"]-20,"G","This one is about you"),
        ("hope",t["hope"]-26,"M","Eyes lead. Let the smile arrive"),
    ]
    n = end + 48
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
    return dict(title="Taken?", fps=30, rate=48000, frames=n, shots=shots)


def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# Taken?", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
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

if __name__=="__main__":
    events=[]
    i=0
    for (k,w,text,_),d in zip(lines,[21,63,38,109,14,34,80,40,28,26,44,41,38,25,48,53,28,15,12,18,33],strict=True):
        a=i+gaps[k]
        i=a+d
        events.append(dict(id=k,speaker=w,start=a,end=i))
    write(compose(events),"initial")
