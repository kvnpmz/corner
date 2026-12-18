"""Review decoded speech against trimmed recordings and check the stereo pauses."""
import numpy as np
import subprocess as sp
import re,sys,tempfile
from pathlib import Path
from scipy.io import wavfile
from readings import HERE,sound
import play

def rms(x):
    return round(float(10*np.log10(max(1e-12,(x.astype(float)**2).mean()))),2)

def review(path):
    play.data()
    folder=path.parent/"checks"
    folder.mkdir(exist_ok=True)
    x=np.frombuffer(sp.check_output(["ffmpeg","-v","error","-xerror","-i",path,"-vn","-f","f32le","-"]),np.float32).reshape(-1,2)[:play.N*1600]
    assert np.isfinite(x).all() and len(x)==play.N*1600 and np.max(abs(x))<1
    spoken=np.zeros(len(x),bool)
    lines=[]
    reduce=lambda t:re.sub("[^a-z]","",t.lower())
    audio=folder/"decoded.wav"
    wavfile.write(audio,48000,(x.mean(1)*32767).astype("<i2"))
    with tempfile.TemporaryDirectory() as tmp:
        clips=[]
        for e in play.events:
            i,j=e["startSample"],e["endSample"]
            spoken[i:j]=True
            y=x[i:j]
            energy=(y.mean(1).reshape(-1,480)**2).mean(1)
            active=np.where(energy>energy.max()*.001)[0]
            assert active.size>0
            lines.append(dict(id=e["id"],db=rms(y),peak=float(abs(y).max()),attack_ms=int(active[0]*10),
                              release_ms=int((len(energy)-1-active[-1])*10)))
            clips.append(Path(tmp)/(e["id"]+".wav"))
            wavfile.write(clips[-1],48000,(y.mean(1)*32767).astype("<i2"))
        whole,*each=sound.hear(audio,*clips)
    for line,e,text in zip(lines,play.events,each):
        line.update(heard=text,wordsMatch=reduce(text)==reduce(e["text"]))
    matches=reduce(whole)==reduce(" ".join(e["text"] for e in play.events))
    data=dict(sha256=sound.digest(path),lines=lines,spoken=rms(x[spoken]),pauses=rms(x[~spoken]),
              opening=rms(x[:16000]),tail=rms(x[-16000:]),transcript=whole,wordsMatch=matches)
    assert data["spoken"]-data["pauses"]>10
    sound.dump(folder/"audio-review.json",data)
    print("PASS decoded dynamics",data["spoken"],data["pauses"],"word comparison",matches,
          "lines heard",sum(l["wordsMatch"] for l in lines),"of",len(lines))

if __name__=="__main__":
    review(Path(sys.argv[1]))
