"""Follow the mouth through the encoded edit and match it to the rig and sound."""
from pathlib import Path
import sys
from PIL import Image
from scipy.io import wavfile
import numpy as np
import play
from readings import OUT, sound
from sightlines import landmarks
from opening import decode
from eye_review import project


def check(movie):
    play.data()
    folder=OUT/"checks"
    import subprocess as sp
    rate=48000
    audio=np.frombuffer(sp.check_output(["ffmpeg","-v","error","-i",movie,"-vn","-ac","1","-f","f32le","-"]),np.float32)[:play.N*1600]
    assert rate==48000 and len(audio)==play.N*1600
    rms=np.sqrt((audio.astype(float).reshape(-1,1600)**2).mean(1))
    traces={e["id"]:[] for e in play.events}
    panels=[]
    page=None
    study=movie.resolve().parents[1] if movie.parent.name=="look" else OUT/"work"
    before=dict((f,im) for f,im in decode(study/"early/night/workprint.mp4",360,count=play.N)
                if f in (0,156,489,817,1040,1210,1490,1540))
    comparison=Image.new("RGB",(1080,1920))
    for f,im in decode(movie):
        shot=play.cut[f]
        i=f-shot["start"]
        if i==0:
            page=Image.new("RGB",(10*144,256*((shot["end"]-f+9)//10)))
        page.paste(im.resize((144,256)), (144*(i%10),256*(i//10)))
        if f==shot["end"]-1:
            page.save(folder/("sequence-"+shot["id"]+".jpg"),quality=94)
        if f in before:
            j=list(before).index(f)
            for col,frame in enumerate([before[f],im]):
                comparison.paste(frame.resize((270,480)), (540*(j%2)+270*col,480*(j//2)))
        for e in play.events:
            if not e["start"]<=f<e["end"]:
                continue
            k=e["speaker"]
            if k not in shot["visible"] or shot["id"]=="rim": continue
            row=play.curves[k][f]
            _,_,p=landmarks(k,f,row)
            centre=p["H"]+p["R"]["head"] @ [0,-.076,.101]
            x,y=project(f,centre)
            w=62 if len(shot["visible"])==2 else 66
            h=w//2
            assert 0<x<720 and 0<y<1280,(f,x,y)
            mouth=im.crop((x-w,y-h,x+w,y+h))
            if k in shot["visible"]:
                panels.append(mouth)
                dark=int(np.sum(np.asarray(mouth.convert("L"))<39))
                traces[e["id"]].append([f,p["talk"],float(rms[f]),dark])
    (study/"comparisons").mkdir(exist_ok=True)
    comparison.save(study/"comparisons/workprint-look.jpg",quality=94)
    grid=Image.new("RGB",(10*132,68*((len(panels)+9)//10)))
    for i,im in enumerate(panels):
        grid.paste(im,(i%10*132,i//10*68))
    grid.save(folder/"mouths.jpg",quality=96)
    stats={}
    for key,rows in traces.items():
        if not rows:
            raise AssertionError(key)
        frames,opening,volume,area=np.array(rows).T
        assert len(frames)>=8 and np.ptp(opening)>.1 and np.ptp(area)>5,(key,len(frames),np.ptp(opening),np.ptp(area))
        stats[key]=dict(samples=len(rows),jawVsDarkPixels=float(np.corrcoef(opening,area)[0,1]),
                        jawVsAudio=float(np.corrcoef(opening,volume)[0,1]))
    sound.dump(folder/"performance.json", dict(sha256=sound.digest(movie),lines=stats,
               columns=["frame","talk","decodedRMS","darkPixels"],measurements=traces))
    print("PASS dialogue performances",len(stats))


if __name__=="__main__":
    check(Path(sys.argv[1]))
