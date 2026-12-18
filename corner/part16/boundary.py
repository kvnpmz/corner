"""Check the first word in sources, PCM and decode, preserving stereo headroom."""
import numpy as np
import sys,json,subprocess as sp,re
from scipy.io import wavfile
from pathlib import Path
from readings import sound,OUT,HERE,conform

def decode(path):
    return np.frombuffer(sp.check_output(["ffmpeg","-v","error","-xerror","-i",path,"-vn","-f","f32le","-"]),np.float32).reshape(-1,2)
def db(x):
    return round(10*np.log10(max(1.e-16,np.mean(x.astype(float)**2))),3)
def report(path):
    e=conform()
    q=e[0]
    assert q["speaker"]=="M" and q["text"]=="Okay!" and q["startSample"]==0
    assert q["endSample"]<96000<e[1]["startSample"]
    assert (OUT/"night.srt").read_text().splitlines()[2]=="Okay!"
    assert "**M / okay** Okay!" in (HERE/"SCRIPT.md").read_text()
    x=sound.wav(q["path"]);assert len(x)==q["samples"]
    folder=HERE.parent/"audio/part16"
    stems={}
    for k in ["dialogue","atmosphere","foley","music","premix"]:
        sr,y=wavfile.read(folder/(k+".wav"))
        assert sr==48000
        stems[k]=y
    assert np.array_equal(sum(list(stems.values())[:4]),stems["premix"])
    assert np.array_equal(stems["dialogue"][:96000],stems["premix"][:96000])
    assert not any(stems[k][:96000].any() for k in ["music","atmosphere","foley"])
    assert not stems["dialogue"][len(x):96000].any()
    master=decode(folder/"mix.wav")
    aac=decode(path)
    result=dict(movie=sound.digest(path),rawRMS=db(x),takeSamples=len(x),otherStemsZero=True)
    for name,y in [("float",stems["premix"]),("pcm",master),("aac",aac)]:
        guard=y[len(x)+2048:96000]
        assert not guard.any(),name
        assert db(y[:2400])>-55 and abs(y).max()<1
        level=db(y[:len(x)])
        speech=db(y[e[1]["startSample"]:e[1]["endSample"]])
        assert level>speech
        result[name]=dict(hook=level,normal=speech,peak=float(abs(y).max()),zeroSamples=len(guard),
          attack=db(y[:480]),tail=db(y[len(x)-1920:len(x)]),before=db(y[94400:96000]),after=db(y[96000:97600]))
    sound.dump(OUT/"candidate/boundary.json",result)
    print("PASS one word, stereo guard through sample 95999",result["aac"])
if __name__=="__main__":report(Path(sys.argv[1]))
