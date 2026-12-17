from pathlib import Path
import json
root=Path("part12")
lines=[tuple(v.strip() for v in x.split('|')) for x in (root/'SCRIPT.md').read_text().splitlines() if ' | ' in x]
plan=[0,67,151,195,286,333,373,438,476,561,605,667,727,767,802,885,958,1068,1132,1176,1261,1300,1344,1396,1470,1570,1625,1678]
def compose(events):
    t={e['id']:e['start'] for e in events}
    tail={e['id']:e['end'] for e in events}
    cuts=[
      ('surge',0,'M','Spring up by the saved seat','ecstatic','M to D then B','ride his rise'),
      ('profiles',21,'BHP','Grab both lapels, kiss and part','delighted','B and H','past the raised palm'),
      ('ribbon',78,'MG','Lift the saved chair','dry','G to M','pan to pink silk'),
      ('firstsit',116,'MD','Plant the seat under her','relieved','D to Y','match ribbon then pull back'),
      ('alarm',t['stop']+29,'D','Spot the mic','horrified','D to M then Y','rush in'),
      ('glass',t['toast']-8,'YHBP','Toast. Groom stands with glass','proud','Y to H','sweep past cake'),
      ('down',t['sit']-14,'YHB','Wave him down, confiscate glass','fond','Y to H to M','follow the glass'),
      ('rescue',t['dance']-13,'MY','Accept the rescue','polite','M to Y','dip to the hands'),
      ('spin',t['mentioned']-15,'MY','Spin Marv away from the mic','conspiratorial','M to D','follow the turn'),
      ('bait',t['what']-10,'YM','Stop the wave to listen','curious','M and Y','travel in a pair'),
      ('misstep',t['marry']+28,'MY','Miss the step. Hips lead','eager','M to Y','widen down'),
      ('duck',t['grinding']-18,'GMY','Slip under the arch of arms','appalled','G to M','rise with Gus'),
      ('info',t['info']-4,'MGY','Explain over her shoulder','earnest','M to G','over berry satin'),
      ('tap',t['father']-9,'GQYM','Dad presents his palm','hopeful','G to Q, M to Q','open the floor'),
      ('switch',t['know']+7,'YQM','Dad takes Marv into tango','assured','Q to M','arc with new lead'),
      ('scoop',t['wish']-35,'HB','Scoop up the bride','enchanted','Q to B shoes','past Dad'),
      ('wish',t['wish']+10,'QM','Follow the satin shoes','wistful','Q to B','tight pair'),
      ('hop',t['trade']-6,'MQ','Volunteer, try a hop','certain','M to Q','open to feet'),
      ('frames',tail['trade']-21,'QG','Hand off glasses, back away','grave','Q to G','follow the frames'),
      ('lane',t['weigh']-5,'QMGD','Reveal the lane and the cake','alarmed','M to Q','rise down lane'),
      ('appeal',t['knees']-6,'MD','Stand up, take chair clear','betrayed','M to D','chase teal'),
      ('coach',t['toes']-8,'D','Coach Dad instead','wicked','D to Q','lean in'),
      ('run',tail['toes']-12,'MQ','Run, launch and catch on two arms','triumphant','M and Q','track into catch'),
      ('melt',t['son']-7,'MQ','Look up on son. Miss the step','struck','M to Q','push close'),
      ('pivot',tail['called']-7,'MQPB','Pivot through cake. Plate saves top','desperate','M to Q, P to cake','keep the whole fall'),
      ('payment',t['quote']-4,'QM','Pay up from the sponge','amused','Q to Y','low across icing'),
      ('wave',tail['quote']-29,'Y','Mom waves like a bride','coy','Y to M','reverse past Marv'),
      ('wipe',t['short']-6,'DM','Wipe the eyebrow','unreadable','D to M','eyes before smile'),
      ('peer',t['smiling']-4,'GM','Peer over Dad’s glasses','puzzled','G to M','follow the eyes'),
      ('echo',t['car']-10,'MGD','Back up. Bend on instinct','awed','M to G then D','uncover Destiny')]
    n=tail['car']+14
    shots=[]
    for (k,a,v,action,expression,eyeline,camera),(_,b,*_) in zip(cuts,cuts[1:]+[('end',n)]):
        assert a<b,k
        live=[e for e in events if a<e['end'] and e['start']<b]
        speakers=sorted(set(e['speaker'] for e in live))
        shots.append(dict(id=k,start=a,end=b,duration=b-a,visible=list(v),speakers=speakers,
                     offscreen=sorted(set(speakers)-set(v)),lines=[e['id'] for e in live],
                     action=action,expression=expression,eyeline=eyeline,camera=camera))
    return dict(title='The Last Two Words',fps=30,rate=48000,frames=n,shots=shots)

def write(b, name):
    from PIL import Image, ImageDraw, ImageFont

    p = root / "storyboard" / name
    p.with_suffix(".json").write_text(json.dumps(b, indent=1) + "\n")
    rows = ["# The Last Two Words", "", "| Shot | Frames | Cast | Action | Cues |", "|---|---|---|---|---|"]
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
    events=[dict(id=k,speaker=w,start=a,end=min(a+70,z-4) if a else 21) for (k,w,*_),a,z in zip(lines,plan,plan[1:]+[1760],strict=True)]
    events[-1]['end']=1756
    write(compose(events),"initial")
    (root/'storyboard/guide.json').write_text(json.dumps(events,indent=2))
