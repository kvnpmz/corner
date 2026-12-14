from board import *
from sound import *
import sys

from roster import registry
from readings import voices
alternates=dict(places=['PLACES!', 'Places!!','Places! ...','Places.','Places!!!'],
 dance=['Gus... how do you ask a girl to dance?'],
 names=['I watch '+n+' to learn how to pick up women.' for n in ['Clavicular and Heck sum light','Clavicular and Hexum light','Clavicular and Heck-sum-lite','Cluh vick yuh ler and Hecksum light','Clavicular, and Heck sum light,','Clavicular and checksum light']],
 notes=['I take NOTES, Gus.'],
 read=['Then she smiles at me... and I forget how to read.','Then she smiles at me, and I forget how to read!','Then she smiles at me, and I forget how to read.'],
 school=['I skipped school!', 'I skipped school,'],
 saturday=["It's... Saturday."],
 rules=['I just wanna break the rules!', 'I just wanna BREAK the RULES.', 'I just wanna break the rules...', 'I just wanna break, the rules.'],
 rehearse=['May I have the first dance...'],
 sit=['May I have the first... sit?', 'May I have the first SIT?', 'May I have the first sit.'],
 what=['The first WHAT?'],save=['Save it for me...'],
 taken=['Taken.', 'Taken?!', 'Taken??', 'TAKEN?', 'Taken...?', 'Taken?', 'Taken?', 'Taken!', 'Taken ?', 'Taken?'],
 yeah=['Yeah!', 'Yeah.', 'Yeah...', 'Yeah!!', 'Yeah', 'Yeah!', 'Yeah.', 'Yeah,', 'Yeah.', 'Yeah.'],
 are=['Are YOU?', 'Are you...?', 'Are you.'],
 hope=['God... I hope so.', 'God, I hope so!', 'God, I HOPE so.', 'God, I hope so...'])
alternates['taken'] += ['Tayken?', 'Tay-ken?', 'Tay ken?', 'Taken? ...', 'Taken!?', 'Taken... ?', 'taken?', 'Ta-ken?', 'Taken,', 'Taken…?', 'Taken? Yeah.', 'Taken? Ah.', 'Taken? Thanks.', 'Taken? Got it.']
alternates['names'] += ['I watch Clavicular and '+n+' to learn how to pick up women.' for n in ('Heck, sum, light', 'HEX um light', 'Hex-sum light','Heck some lite','Heck sum, lite')]
alternates['notes']+=['I take notes... Gus.','I take notes, Gus!','I take notes. Gus.']
alternates['school']+=['I skipped, school.', 'I skipped school...']
alternates['class']=['Skip the class, just ask her.','Skip the class... just ask her.']
choices=dict(places=5,dance=1,names=1,notes=2,read=1,school=3,rules=1,what=1,hope=4,sit=3,taken=16,yeah=1)
def take(row, i, generate):
    k, w, text, d = row
    read = alternates[k][i - 1] if i else text
    event=schedule("part10", [row], {k: 0}, {k: "p10-" + k + "-" + str(i)}, generate, voices=voices, deliveries={k: read})[0]


    event["delivery"]=read
    return event

if "voices" in sys.argv:
    takes = [take(row, i, True) for row in lines for i in range(len(alternates.get(row[0], [])) + 1)]
    dump("out/part10/audition.json", takes)
    wavfile.write(
        "out/part10/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    events = []
    clock = 0
    for row in lines:
        k = row[0]
        e = take(row, choices.get(k, 0), False)
        a = clock + gaps[k]
        clock = a + e["end"]
        e.update(start=a, end=clock, startSample=a * spf, endSample=a * spf + e["samples"])
        events.append(e)
        print(k, a, clock)
    board = compose(events)
    print(board["frames"], board["frames"] / 30)
    lock = root / "approved.json"
    manifest = {r["id"]: [r["take"], r["path"], r["sha256"]] for r in events}
    if "approve" in sys.argv:
        dump(lock, manifest)
    if manifest != json.loads(lock.read_text()):
        raise ValueError("Take mismatch. Audition before approving.")
    write(board, "STORYBOARD")
    dump(root / "shots.json", board)
    dump(root / "performance.json", events)
