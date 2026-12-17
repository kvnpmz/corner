from pathlib import Path
import json
root=Path("part11")
lines=[tuple(v.strip() for v in x.split('|')) for x in (root/'SCRIPT.md').read_text().splitlines() if ' | ' in x]
gaps=dict(zip([r[0] for r in lines],[0,190,27,112,143,97,25,42,112,67],strict=True))
def compose(events):
    t={e['id']:e['start'] for e in events}
    tail={e['id']:e['end'] for e in events}
    reveal=tail['seduction']+60
    cuts=[
      ('attack',0,'G','One word to the lens','solemn','lens','extreme close'),
      ('reveal',reveal,'GXS','A double on his lap','resolute','G to X','snap to the row'),
      ('lapel',reveal+53,'G','Check the suit. Change his mind.','gather courage','collar to X','follow the hand'),
      ('offer',t['lunch']-24,'GX','Lunch rises between them','surprised','double to G','front pair'),
      ('lunch',t['lunch']-7,'X','For me?','disarmed','G','near reverse'),
      ('order',t['pickles']-9,'G','Give him the order','matter of fact','X','close'),
      ('double',tail['pickles']-8,'GX','He knows what Tanner likes','careful','parcel','look down'),
      ('duck',tail['pickles']+26,'GX','Check under the second heel','pleased','X to burger','from below'),
      ('lean',t['sharing']-43,'XS','She notices the double','friendly','G via lunch','uncover her smile'),
      ('sharing',t['sharing']-7,'S','Make the offer','generous','G','near reverse'),
      ('freeze',tail['sharing']+2,'G','Stop in mid offer','taken aback','S','push toward G'),
      ('sizing',tail['sharing']+48,'GXS','Look from her to him and back','calculating','G to S via X','three across'),
      ('terms',t['weekends']-38,'G','Name his terms','decisive','S','close from her side'),
      ('couple',tail['weekends']+7,'XS','They check with each other','puzzled','S and X','tight pair'),
      ('counsel',t['christmas']-39,'MG','Marv leans in with advice','urgent','M to G','slide to Marv'),
      ('christmas',t['christmas']-7,'M','Ask for Christmas','certain','G','quiet close'),
      ('why',t['why']-12,'G','Check with Marv','worried','M','reverse'),
      ('sidepieces',t['sidepieces']-24,'M','Explain the rule','expert','G','deliberate push'),
      ('verdict',tail['sidepieces'],'MG','Gus takes this in','alarmed','M to G','two friends'),
      ('beat',tail['sidepieces']+50,'GXS','An awkward silence','trying to follow','across X','return down the row'),
      ('burger',t['burger']-15,'S','Explain what she meant','patient','burger to G','close'),
      ('withdraw',tail['burger']+3,'GX','Draw lunch back','protective','G to parcel','track the paper'),
      ('his',t['his']-17,'G','Set her straight','gentle','S then X','close'),
      ('weight',tail['his']+2,'GX','Offer it only to Tanner. Let go.','tender','G and X','faces and hands'),
      ('release',tail['his']+114,'X','Tanner settles the double','touched','burger then G','stay on X'),
      ('rest',tail['his']+160,'MGXS','The empty hand comes to rest','satisfied','G to ceremony','end on Gus')]
    n=tail['his']+247
    shots=[]
    for (k,a,v,action,expression,eyeline,camera),(_,b,*_) in zip(cuts,cuts[1:]+[('end',n)]):
        assert a<b,k
        live=[e for e in events if a<e['end'] and e['start']<b]
        speakers=sorted(set(e['speaker'] for e in live))
        shots.append(dict(id=k,start=a,end=b,duration=b-a,visible=list(v),speakers=speakers,
                     offscreen=sorted(set(speakers)-set(v)),lines=[e['id'] for e in live],
                     action=action,expression=expression,eyeline=eyeline,camera=camera))
    return dict(title='Seduction',fps=30,rate=48000,frames=n,shots=shots)

def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# Seduction", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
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

if __name__=='__main__':
    events=[]
    i=0
    for (k,w,text,_),d in zip(lines,[30,39,65,56,35,39,20,68,43,59],strict=True):
        a=i+gaps[k]
        i=a+d
        events.append(dict(id=k,speaker=w,start=a,end=i))
    write(compose(events),"initial")
    (root/'storyboard/guide.json').write_text(json.dumps(events,indent=2))
