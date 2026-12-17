from pathlib import Path
import json
root=Path("part13")
lines=[tuple(v.strip() for v in x.split('|')) for x in (root/'SCRIPT.md').read_text().splitlines() if ' | ' in x]
plan=[0,66,122,181,205,276,335,397,429,504,558,591,646,714,776,865,904,951,1010,1121,1177,1445,1469,1600,1670]
def compose(events):
    t={e['id']:e['start'] for e in events}
    tail={e['id']:e['end'] for e in events}
    cuts=[
      ('alarm',0,'MG','Seize lapel, flinch, roll Gus','stricken','M to G','high close, widen left'),
      ('hair',t['hair']-5,'GM','Squint over crooked glasses','tender skull','G up','low across pillows'),
      ('spins',t['spin']-6,'MG','Feel the movement','nauseous','M up then G','drift to the right'),
      ('brass',t['no']-24,'G','Follow a single pole','calculating','G across rims','low past passing brass'),
      ('round',tail['us']-3,'MGWICRF','Bed sweeps into spot','delighted','women to bed','fixed past mimosa'),
      ('night',t['night']-4,'MG','Brace on elbows','appalled','M to G','rise with him'),
      ('blank',t['thing']-6,'GM','Look for an answer','vacant','G to M','across sheets'),
      ('bid',t['empty']-4,'MG','A call from the floor','alert','M out','front pair'),
      ('tip',t['off']+11,'M','Read fifty, go for knot','resigned','M down','tilt to bill'),
      ('breakfast',t['correction']+1,'Y','Fork suspended','kind','Y up then aside','tight reveal'),
      ('polite',t['morning']-17,'M','Fix the tie','civil','M downstage','push in'),
      ('secret',t['mom']-6,'MG','Turn to Gus','horror','M to G','profile pair'),
      ('order',t['four']-7,'Y','Identify the regulars','pleased','Y aside','draw back to plate'),
      ('point',t['fold']-13,'Y','Give order with fork','firm','Y to bed','close'),
      ('brake',tail['fold']-3,'MGWKVS','Brake and dismount','unsteady','boys to corners','high wide'),
      ('elastic',t['fitted']-15,'G','Show her the elastic','hopeful','G to Y','down to piping'),
      ('purr',t['know']-6,'Y','Lower fork','knowing','Y to G','close'),
      ('peel',tail['know']+1,'GM','Pull both ends clear','instinct','down','across end'),
      ('cant',t['cant']+7,'G','Already has two pockets','anxious','G to M','single'),
      ('why',t['hands']-6,'M','Spot the perfect grip','surprised','M across','over linen'),
      ('discovery',tail['hands']-13,'G','Check each hand','astonished','G left then right','open to hands'),
      ('inside',t['inside']-8,'M','Invite him in','earnest','M to G','reverse'),
      ('promise',t['look']-5,'G','Make eye contact','solemn','G to M','lift'),
      ('approach',tail['look']-3,'MG','Round mattress in step','fluent','each other','rise and follow'),
      ('nest',tail['look']+35,'GM','Two pairs, one pocket inside each','rapt','locked','waist up, hold four hands'),
      ('study',t['call']-106,'W','Hips stop mid swivel','intent','W to fold','low up'),
      ('thirds',t['call']-85,'MG','Turn under and fold twice, slap','precise','hands','pitch down to mattress'),
      ('cheer',t['call']-29,'ICRF','Cash and hands go up','wild','to stage','at tables'),
      ('voice',t['call']-3,'G','Locate the voice','caught','G down','follow chin'),
      ('reach',t['specs']+1,'GQY','A palm comes up past the lip','waiting','Q up','over stage'),
      ('return',tail['specs']+8,'GQ','Crouch, transfer, fit frames','careful','both to frames','side pair'),
      ('check',t['twice']-26,'QY','Focus and wait for service','expectant','Q above fold','through fold, Mom eats')]
    n=tail['once']+28
    shots=[]
    for (k,a,v,action,expression,eyeline,camera),(_,b,*_) in zip(cuts,cuts[1:]+[('end',n)]):
        assert a<b,k
        live=[e for e in events if a<e['end'] and e['start']<b]
        speakers=sorted(set(e['speaker'] for e in live))
        shots.append(dict(id=k,start=a,end=b,duration=b-a,visible=list(v),speakers=speakers,
                     offscreen=sorted(set(speakers)-set(v)),lines=[e['id'] for e in live],
                     action=action,expression=expression,eyeline=eyeline,camera=camera))
    return dict(title='Muscle Memory',fps=30,rate=48000,frames=n,shots=shots)

def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# Muscle Memory", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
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
    events=[dict(id=k,speaker=w,start=a,end=min(a+dict(us=16,fold=18,know=19,look=44,specs=29).get(k,55),z-4) if a else 21) for (k,w,*_),a,z in zip(lines,plan,plan[1:]+[1760],strict=True)]
    events[-1]['end']=1735
    write(compose(events),"initial")
    (root/'storyboard/guide.json').write_text(json.dumps(events,indent=2))
