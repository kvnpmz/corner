"""Take bank for Four Stars. Schedule on the sample clock after comparing reads."""
import json,re,sys
from pathlib import Path
import sound,roster
import numpy as np
from scipy.io import wavfile
HERE=OUT=Path(__file__).resolve().parent
V=HERE/"checks/night"
BANK=sound.cast
LINES=re.findall(r'^\*\*(\w) / (\w+)\*\* (.+)$',(HERE/'SCRIPT.md').read_text(),re.M)
ALT=["Four!!","Four... what?","Stars, Gus! I got you to the airport in eleven minutes yesterday.","You gave me FOUR stars?","I thought reviews were anonymous?","I found a double agent in Prague, with half a fingerprint.","How many rides did you give... yesterday?","One.","You're a secret agent! Why are you driving ride share?","The agency pays for the car.","I pay for gas!","You really wanna know?","Control. The ambassador's clear. Pull the decoys.","Was it the mints?!","Marv. I picked quiet ride.","Oh God... was it the guy in the trunk?","No, he texted me.","What did he say?","Does this guy EVER shut up?"]
DIRECTIONS=['Wounded exclamation','Check for danger','Brisk case','Personal affront','Caught off guard','Impressive','Simple math','Barely audible concession','Bemused','With pride','Dry','Sympathetic','On duty','Anxious','Patient','Dawns on him','Flat','Eager','Tired quotation']
assert len(LINES)==len(ALT)==len(DIRECTIONS)
PICKS=dict(four=1,stars=1,rating=1,print=1,gas=1,control=1,mints=1,text=1,stop=1)
GAPS=[0,0,9,10,15,19,17,42,26,18,98,19,44,21,28,21,17,15,25]
def onset(voice,text,alt,key,generate):
    """Preserve the quiet /f/ from the uncut Jean recording when applying the shared trim."""
    raw=sound.takepath(voice,text,alt)
    variant=alt+'-attack-'+sound.digest(raw)[:16]
    path=sound.takepath(voice,text,variant)
    if generate:
        x=sound.raw(raw)
        ms=np.arange(len(x))/48
        ramp=np.interp(ms,[0,88,107,185,197,208,210],[0,0,1,1,.62,0,0])
        y=(x+17*ramp*sound.filt(x,1500,'highpass')).astype('f')
        if not path.exists():wavfile.write(path,48000,y)
        sr,stored=wavfile.read(path)
        assert sr==48000 and np.array_equal(y,stored)
        sound.dump(V/'onset.json',dict(source=str(raw),sourceSHA=sound.digest(raw),result=str(path),
            sha256=sound.digest(path),restoredSamples=len(sound.wav(path))-len(sound.wav(raw))))
    return variant

def take(i,alt,generate=False):
    w,k,t=LINES[i]
    read=ALT[i] if alt else t.replace('“','').replace('”','')
    tag=f"p17-{k}-{alt}"
    if k=='four' and alt==1:
        if generate:
            sound.schedule("stars",[(k,w,t,DIRECTIONS[i])],{k:0},{k:tag},True,voices=BANK,deliveries={k:read})
        tag=onset(BANK[w][1],read,tag,k,generate)
    return sound.schedule("stars",[(k,w,t,DIRECTIONS[i])],{k:0},{k:tag},generate,voices=BANK,deliveries={k:read})[0]
def conform(approve=False):
    opts=json.loads((V/'options.json').read_text())
    events=[]
    for i,(w,k,t) in enumerate(LINES):
        a=PICKS.get(k,0)
        e=take(i,a)
        assert e==opts[a][i]
        start=[0,66][i] if i<2 else events[-1]['end']+GAPS[i]
        e.update(start=start,end=start+e['end'],startSample=start*1600,endSample=start*1600+e['samples'])
        assert not events or events[-1]['end']<start
        events.append(e)
    dest=HERE/'approved.json'
    lock={e['id']:[e['take'],e['path'],e['sha256']] for e in events}
    if approve: sound.dump(dest,lock)
    assert lock==json.loads(dest.read_text())
    return events
if __name__=="__main__":
    if sys.argv[1]=="voices":
        V.mkdir(exist_ok=True,parents=True)
        for a in range(2):
            opts=[take(i,a,True) for i in range(len(LINES))]
            sound.dump(V/f'reads-{a}.json',opts)
        sound.dump(V/'options.json',[json.loads((V/f'reads-{a}.json').read_text()) for a in range(2)])
    elif sys.argv[1]=="approve":
        print("PASS voice lock",len(conform(True)))
