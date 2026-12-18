"""Half a Mile. Timing targets in frames, separate from the words on screen."""
import json, sys
from pathlib import Path
import sound, roster
HERE=Path(__file__).resolve().parent
assert Path(sound.__file__).resolve()==roster.ENGINE/"sound.py"
OUT=HERE.parent/"out/part16"
V=OUT/"verification/night"
BANK=dict(sound.cast,C=("claire","cosette"),F=("nell","fantine"))
COPY=[
 ('okay', 0, 'M', 'Okay!', 'Controlled, bright exclamation.', 'Okay.'),
 ('look', 66, 'M', "Gus, don't look now.", 'A little too conspiratorial.', "Gus. Don't look now."),
 ('think', 122, 'M', "I think this girl's hitting on me.", 'Just loud enough for her to hear.', "I think this girl's hittin' on me."),
 ('mile', 201, 'G', "Marv, you've carried her half a mile.", 'Incredulous. Flat finish.', "Marv. You've carried her half a mile."),
 ('know', 315, 'M', 'I know.', 'Matter of fact.', 'I know!'),
 ('good', 351, 'M', "She's good.", 'Genuine admiration.', "She's good!"),
 ('hear', 407, 'C', 'You know I can hear you, right?', 'Play along.', 'You know I can hear you. Right?'),
 ('count', 484, 'M', "I'm counting on it.", 'Right to Claire. Warm.', "I'm counting on it!"),
 ('tired', 607, 'C', 'Getting tired?', 'A little challenge.', 'You getting tired?'),
 ('date', 681, 'M', "Yeah, I'm getting tired… of waiting for you to ask me out.", 'A small concession. A pause before the reversal.', "Yeah, I’m getting tired... of waiting for you to ask me out."),
 ('laugh', 805, 'F', 'Ha ha ha!', 'She gets the joke.', 'Ha! Ha ha!'),
 ('hand', 923, 'G', 'You want a hand?', 'Perfectly helpful.', 'You want a hand.'),
 ('last', 984, 'C', 'No, I wanna see how long he can last.', 'Quick no, then to Marv.', 'No. I wanna see how long he can last.'),
 ('campus', 1097, 'M', "Baby, we're gonna run outta campus.", 'Low, effortless assurance.', "Baby. We're gonna run out of campus."),
 ('fourth', 1288, 'C', "I'm on the fourth floor.", 'Offer another test.', "I'm on the fourth floor!"),
 ('elevator', 1358, 'G', "Elevator's right there.", 'Just trying to help.', "Elevator's right there!"),
 ('stairs', 1493, 'C', "We'll take the stairs.", 'Quietly decisive, smile in her voice.', "We'll take the stairs!"),
]

def take_id(k,alt):
    if k in ("okay","laugh","hand"):
        return "p16-"+k+"-"+str(alt)
    return "p16-stairs-"+k+"-"+str(alt)
def read(alt,generate=False):
    lines=[(k,w,t,d) for k,_,w,t,d,_ in COPY]
    return sound.schedule("night",lines,{k:0 for k,*_ in COPY},
        {k:take_id(k,alt) for k,*_ in COPY},generate,
        voices=dict(BANK,F=("nell","eponine")) if alt else BANK,
        deliveries={k:altword for k,_,_,_,_,altword in COPY} if alt else {})
PICKS=dict(think=1,date=1,laugh=1,last=1,campus=1)
def lock(events):
    return {e["id"]:[e["take"],e["path"],e["sha256"]] for e in events}
def conform(approve=False):
    events=[]
    for k,start,w,text,direction,other in COPY:
        alt=PICKS.get(k,0)
        delivery=other if alt else text
        bank=dict(BANK,F=("nell","eponine")) if alt else BANK
        take=take_id(k,alt)
        e,=sound.schedule("night",[(k,w,text,direction)],{k:start},{k:take},
                          voices=bank,deliveries={k:delivery})
        e.update(startSample=start*1600,endSample=start*1600+e["samples"])
        assert not events or events[-1]["end"]<start
        events.append(e)
    dest=HERE/"approved.json"
    if approve:
        opts=json.loads((V/"options.json").read_text())
        assert all(e["sha256"]==opts[PICKS.get(e["id"],0)][i]["sha256"] for i,e in enumerate(events))
        sound.dump(dest,lock(events))
        sound.dump(V/"take-decisions.json",dict(method="Trimmed waveform and local speech recognition. No speaker monitor.",
          choices=lock(events),notes="See review-notes.txt."))
    assert lock(events)==json.loads(dest.read_text())
    return events
if __name__=="__main__":
    if sys.argv[1]=="voices":
        V.mkdir(exist_ok=True,parents=True)
        sound.dump(V/"options.json",[read(0,True),read(1,True)])
    elif sys.argv[1]=="approve":
        print("PASS voice lock",len(conform(True)))
