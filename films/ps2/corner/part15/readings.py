"""The icing. A wardrobe test at the table, independent of the episode story."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import wavfile
import roster
import sound

HERE = Path(__file__).resolve().parent
assert Path(sound.__file__).resolve() == HERE.parent / "engine/sound.py"
OUT = HERE.parent / "out/part15"
V = OUT / "verification"
# Camera starts on both men. Go to Gus as he checks for a reaction. Reverse
# to Marv, back for the excuse, down to the stained lapel with Marv's hand,
# then hold on Gus long enough to let Marv's silence land in the wide.
LINES = [
    ("ask", "G", "Do I look different to you?", "Trying to sound casual. Turn from the cup."),
    ("price", "M", "You look expensive.", "Size him up first. No smile."),
    ("light", "G", "It's the lighting.", "Pleased despite himself. A little shrug."),
    ("cake", "M", "Then why am I still wearing cake?", "Present the ruined lapel."),
    ("pattern", "G", "I thought that was the pattern.", "A second look at the lapel. Entirely sincere."),
]
GAPS = dict(ask=16, price=14, light=10, cake=10, pattern=17)
SECOND = dict(ask="Do I look... different to you?", price="You look, expensive.",
              light="It's the lighting!", cake="Then why am I still wearing cake.",
              pattern="I thought that was the pattern?")

def read(alt, generate=False):
    return sound.schedule("table", LINES, GAPS, {k:alt for k in GAPS}, generate,
                          deliveries=SECOND if alt=="other" else {})

if __name__ == "__main__" and sys.argv[1]=="voices":
    takes = [read(alt, True) for alt in ("main","other")]
    sound.dump(V/"options.json", takes)
    for pair in zip(*takes):
        for e in pair:
            x = sound.wav(e["path"])
            wavfile.write(str(V/(e["id"]+"-"+e["take"]+".wav")),48000,x)
            print(e["id"],e["take"],len(x),round(float(np.std(x)),4),round(float(abs(x).max()),4))

PICKS = dict(ask="main",price="other",light="main",cake="other",pattern="main")
NOTES = {
    "ask":"1.59 s keeps the question together. The alternate stalls for over a second.",
    "price":"1.06 s leaves a beat after look. The .83 s main rushes the appraisal.",
    "light":"The main transcribes as lighting. The alternate transcribes as lying.",
    "cake":"1.32 s gives cake more space with less level compression than the hot main.",
    "pattern":"The slower 1.80 s reading leaves room for a second look before pattern."
}

def conform():
    events = sound.schedule("table", LINES, GAPS, PICKS,
                            deliveries={k:SECOND[k] for k in SECOND if PICKS[k]=="other"})
    options = json.loads((V/"options.json").read_text())
    selected = {}
    for e in events:
        k = e["id"]
        assert any(old["id"] == k and old["sha256"] == e["sha256"] for group in options for old in group)
        e["startSample"] = sound.spf * e["start"]
        e["endSample"] = e["startSample"] + e["samples"]
        selected[k] = [e["take"],e["path"],e["sha256"]]
    lock = HERE/"approved.json"
    if __name__ == "__main__" and sys.argv[1]=="approve":
        sound.dump(V/"take-decisions.json",dict(method="Trimmed waveform, phrasing and local raea hear comparison. No speaker monitoring.", decisions=NOTES, takes=selected))
        if not lock.exists():
            sound.dump(lock, selected)
    assert json.loads(lock.read_text()) == selected
    return events

if __name__=="__main__" and sys.argv[1]=="approve":
    print("PASS voice takes only", [(e["id"],e["start"],e["end"]) for e in conform()])
