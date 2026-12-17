from pathlib import Path
import json
root=Path('part14')
lines=[tuple(v.strip() for v in x.split('|')) for x in (root/'SCRIPT.md').read_text().splitlines() if ' | ' in x]
plan=[0,65,103,137,177,268,327,389,526,592,656,727,1000,1083,1161,1224,1272,1450,1504,1638]
def compose(events):
    t={e['id']:e['start'] for e in events}
    tail={e['id']:e['end'] for e in events}
    cuts=[
      ('door',0,'MG','Shoulder door, cover, sweep to duck','delight / shock','right','follow finger to glass'),
      ('nextdoor',14,'MG','Point across two windows','delighted','right','track from Rooster to Golden Bay'),
      ('bird',37,'','Reveal roast duck on hook','glossy','bird','tight in window'),
      ('sweep',49,'GM','Peek under the sleeve','agony','up left','low under arm'),
      ('thumb',t['eat']-4,'MG','Rise, thumb over shoulder','resigned','back at club','track two'),
      ('enter',t['act']+6,'MG','Walk through doors','adamant','buffet','pull through entrance'),
      ('snap',t['movie']-23,'MG','Two clicks above steam','one eye shut','G to steel','foreground tongs'),
      ('movie',t['movie']+6,'M','Flash a grin','boastful','M to G','across food'),
      ('hang',t['hang']-6,'G','Flinch dies away','dry','G to M','tight'),
      ('serve',t['pics']-4,'MG','Find the best piece and serve','generous','duck to G','tilt with transfer'),
      ('bite',t['remember']-19,'MG','Put down fork','curious','M to G','push over dishes'),
      ('son',t['son']-7,'M','Catch the memory','proud','M to G','three quarter'),
      ('cake',t['cake']-5,'G','Correct him','bone dry','G to M','reverse'),
      ('family',tail['cake']-2,'M','Laugh then go quiet','wistful','G then down','ease closer'),
      ('offer',tail['seconds']-9,'MG','Watch him eat, find offer','intent','G to M then tent','tilt to tent'),
      ('signal',t['birthday']-146,'MG','Tap card, point to Marv','conspirator','G to host','both over tent'),
      ('conduct',t['birthday']-111,'H','Nod, lift steel and click','on duty','to booth','head and hands'),
      ('wince',t['birthday']-78,'G','Recognize sound','pain','to host','tight'),
      ('wave',t['birthday']-69,'TICRFVSKW','Rise and clap in pairs, cart rolls','glee','along aisle','down the room'),
      ('gold',t['birthday']-28,'MT','Settle crown','chewing','M to G','match on face'),
      ('birthday',t['birthday']+9,'MG','Call Gus on it','aghast','M to G','wide two'),
      ('squeeze',t['squeeze']-6,'H','Lift camera','big welcome','to friends','low up'),
      ('exit',t['where']-43,'MG','G slides out, M grabs','helpful','G away','stay with M'),
      ('catch',t['where']-8,'MG','Hold the lapel','urgent','M to G','across grip'),
      ('said',t['said']-6,'GM','Explain','puzzled','G to M','tight over grip'),
      ('heard',t['heard']-8,'MG','Keep hold','steady','M to G','reverse'),
      ('one',tail['heard']+3,'MG','Pull left and take photo','smile','to lens','tighten on both'),
      ('feed',t['another']-106,'G','Print emerges, hand comes in','careful','to print','cart macro'),
      ('give',t['another']-72,'MG','Admire and slide left','reluctance','G down','follow hand'),
      ('another',t['another']-4,'M','Ask','hopeful','M to H','lift to eyes'),
      ('policy',t['policy']-5,'H','Lower camera','blank','H to M','still'),
      ('look',tail['policy']+4,'MG','Look both ways, point','idea','M to G then H','hold two'),
      ('again',t['happy']-42,'GT','Crown Gus','stunned','G to M','match on face'),
      ('encore',t['happy']-19,'ICRFVSKW','Stand again','delight','to booth','aisle'),
      ('ear',t['happy']-4,'MG','Whisper','affection','M to G','profile'),
      ('two',tail['happy']-5,'MG','Pull right, second shutter','grins','to lens','two crowns'),
      ('keep',tail['happy']+37,'MG','Pocket print and shield first','protective','both down','tilt to hands')]
    n=tail['happy']+103
    shots=[]
    for (k,a,v,action,expression,eyeline,camera),(_,b,*_) in zip(cuts,cuts[1:]+[('end',n)]):
        assert a<b,k
        live=[e for e in events if a<e['end'] and e['start']<b]
        speakers=sorted(set(e['speaker'] for e in live))
        shots.append(dict(id=k,start=a,end=b,duration=b-a,visible=list(v),speakers=speakers,
                     background=list("ICRFVSKW") if a>=t["movie"]-23 and k not in ("wave","encore","squeeze","conduct","policy") else [],offscreen=sorted(set(speakers)-set(v)),lines=[e['id'] for e in live],
                     action=action,expression=expression,eyeline=eyeline,camera=camera))
    return dict(title='Family Style',fps=30,rate=48000,frames=n,shots=shots)

def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# Family Style", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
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
        for x, txt in zip([32, 224, 390, 515, 1170], fields):
            d.text((x, 37 + i * 60), txt, fill="#ffcc87" if x == 32 else "#fff1da", font=font)
    p.with_suffix(".md").write_text("\n".join(rows) + "\n")
    im.save(p.with_suffix(".png"))

if __name__=='__main__':
    events=[dict(id=k,speaker=w,start=a,end=a+n) for (k,w,*_),a,n in zip(lines,plan,[15,33,30,34,62,50,47,83,60,54,58,108,66,37,43,33,24,43,33,47],strict=True)]
    write(compose(events),"initial")
    (root/'storyboard/guide.json').write_text(json.dumps(events,indent=2))
