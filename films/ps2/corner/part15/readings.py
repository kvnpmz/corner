"""Open Channel. Timing targets in frames, separate from the words on screen."""
import json, sys
from pathlib import Path
import sound, roster
HERE=Path(__file__).resolve().parent
assert Path(sound.__file__).resolve()==roster.ENGINE/"sound.py"
OUT=HERE.parent/"out/part15"
V=OUT/"verification/channel"
BANK=dict(sound.cast,O=("officer","fantine"))
# id, mark, voice, words, acting, alternate reading
COPY=[
 ("need",0,"M","Gus. I gotta piss.","Urgent, keep walking.","Gus, I gotta piss."),
 ("handoff",46,"G","The handoff's in a minute.","Quiet rebuke.","The handoff is in a minute."),
 ("ten",103,"M","I need ten seconds.","Sounds like a promise.","I need ten seconds!"),
 ("sure",191,"G","You sure you can do this in the dark?","Genuine concern.","You sure you can do this, in the dark?"),
 ("life",272,"M","Gus, I've been doing this my entire life.","Enjoy the absurdity.","Gus. I've been doing this my entire life."),
 ("see",436,"M","See?","Tiny triumph.","See."),
 ("fuck",545,"M","Oh, for fuck's sake.","It sinks in.","Oh. For fuck's sake."),
 ("shoes",618,"M","How the fuck did I get my shoes?","Horrified at the distance.","How the fuck did I get my shoes!"),
 ("two",720,"G","You got two guys outside your door.","Surveillance report.","You've got two guys outside your door."),
 ("what",792,"M","What are they doing?","Very low.","What're they doing?"),
 ("listen",837,"G","Listening.","Almost bored.","Listening?"),
 ("why",881,"M","Why the fuck are they listening to me?","Restrained panic.","Why the fuck are they listening to me!"),
 ("water",987,"M","Okay. I'll tell 'em I splashed myself at the sink.","Working it out.","Okay, I'll tell them I splashed myself at the sink."),
 ("auto",1145,"M","It's one of those automatic ones.","Wave again.","It's one of those automatic ones!"),
 ("out",1214,"G","Power's out.","Helpfully.","The power's out."),
 ("time",1260,"M","How long have I been in here?","Almost inaudible.","How long have I been in here!"),
 ("clock",1320,"G","Thirty-six seconds.","Exact.","Thirty six seconds."),
 ("gus",1493,"M","Gus?","Quiet.","Gus."),
 ("shit",1531,"M","Did that sound like I was taking a shit?","Needs honest feedback.","Did that sound like I was taking a shit."),
 ("second",1680,"O","The second one did.","Professional assessment.","The second one did."),
]
def read(alt,generate=False):
    lines=[(k,w,t,d) for k,_,w,t,d,_ in COPY]
    return sound.schedule("channel",lines,{k:0 for k,*_ in COPY},
        {k:"p15-"+k+"-"+str(alt) for k,*_ in COPY},generate,
        voices=dict(BANK,O=("officer","cosette")) if alt else BANK,
        deliveries={k:altword for k,_,_,_,_,altword in COPY} if alt else {})
PICKS={"need":1,"ten":1,"life":1,"fuck":1,"shit":1,"second":0}
def lock(events):
    return {e["id"]:[e["take"],e["path"],e["sha256"]] for e in events}
def conform(approve=False):
    events=[]
    for k,start,w,text,direction,other in COPY:
        alt=PICKS.get(k,0)
        delivery=other if alt else text
        bank=dict(BANK,O=("officer","cosette")) if alt else BANK
        take="p15-"+k+"-"+str(alt)
        e,=sound.schedule("channel",[(k,w,text,direction)],{k:start},{k:take},
                          voices=bank,deliveries={k:delivery})
        e.update(startSample=start*1600,endSample=start*1600+e["samples"])
        assert not events or events[-1]["end"]<start
        events.append(e)
    dest=HERE/"approved.json"
    if approve:
        opts=json.loads((V/"options.json").read_text())
        assert all(e["sha256"]==opts[PICKS.get(e["id"],0)][i]["sha256"] for i,e in enumerate(events))
        sound.dump(dest,lock(events))
        sound.dump(V/"take-decisions.json",dict(method="Two local ASR passes, lengths and waveform. No speaker monitor.",
          choices=lock(events),notes="Main unless marked. Short need jumps into handoff. Emphatic ten. Longer life and fuck give the turn room. Main water transcribes past tense. Alternate shit retains the article. Use Fantine for the reply. In the full mix Cosette transcribed as dead."))
    assert lock(events)==json.loads(dest.read_text())
    return events
if __name__=="__main__":
    if sys.argv[1]=="voices":
        V.mkdir(exist_ok=True,parents=True)
        sound.dump(V/"options.json",[read(0,True),read(1,True)])
    elif sys.argv[1]=="approve":
        print("PASS voice lock",len(conform(True)))
