"""Check the prepared edit and dialogue from source, including pauses and the SRT clock."""
import json, re, subprocess as sp
import numpy as np
from scipy.io import wavfile
from readings import HERE, V, OUT, conform, sound
import play
from prepare import tracks, subtitles
from characters.perform import COLUMNS

def verify():
    play.data()
    e=conform()
    assert e==play.events and play.B==json.loads((HERE/"shots.json").read_text())
    art,actors=tracks(e,play.N)
    assert json.loads((HERE/"animation.json").read_text())==dict(columns=COLUMNS,actors=actors)
    assert json.loads((HERE/"articulation.json").read_text())==art
    cams=json.loads((HERE/"cameras.json").read_text())["frames"]
    for f,(pos,aim,v) in enumerate(play.lenses):
        assert [play.cut[f]["id"],*pos,*aim,v]==cams[f]
    srt=(OUT/"night.srt").read_text(encoding="utf-8")
    assert srt==subtitles(e)
    times=[(int(m)*60+int(s))*1000+int(ms) for m,s,ms in re.findall(r'00:(\d\d):(\d\d),(\d\d\d)',srt)]
    exact=[r[k] for r in e for k in ("startSample","endSample")]
    assert np.all(np.diff(times)>0) and np.max(abs(np.array(times)*48-exact))<=24
    folder=HERE.parent/"audio/part16"
    def stem(k):
        sr,x=wavfile.read(folder/(k+".wav"))
        assert sr==48000 and x.shape==(play.N*1600,2) and np.isfinite(x).all()
        assert x.dtype==np.float32
        return x
    stems=[stem(k) for k in ("dialogue","atmosphere","foley","music")]
    assert np.array_equal(sum(stems),stem("premix"))
    assert stems[-1].any() and stems[1].any() and stems[2].any()
    assert sp.check_output(["ffprobe","-v","error","-show_entries","stream=codec_name","-of","csv=p=0",folder/"mix.wav"],text=True).strip()=="pcm_s24le"
    # Keep the opening and the comedy at the door free of score.
    voice,room,foley,music=stems
    assert all(not layer[:96000].any() for layer in (room,foley,music))
    assert not music[round(44.625*48000):].any()
    walk=slice(3*48000,39*48000)
    def rms(x):
        return float(np.sqrt(np.mean(x*x)))
    assert .012 < rms(music[walk]) < .060
    assert .001 < rms(foley[walk]) < .008
    for line in e:
        if line["id"] in ("okay","laugh"):
            continue
        ix=slice(line["startSample"],line["endSample"])
        assert rms(voice[ix])>3*rms(music[ix]+room[ix]+foley[ix])
    active=np.zeros(len(stems[0]),bool)
    for line in e:
        active[line["startSample"]:line["endSample"]]=True
        assert sound.digest(line["path"])==line["sha256"]
        assert np.max(np.abs(stems[0][line["startSample"]:line["endSample"]]))>.1
    assert not stems[0][~active].any()
    lines={r["id"]:r for r in e}
    assert lines["stairs"]["speaker"]=="C" and lines["stairs"]["text"]=="We'll take the stairs."
    assert e[-1]==lines["stairs"] and 1500<=play.N<=1800
    assert 16*1600<=play.N*1600-e[-1]["endSample"]<=25*1600
    assert not voice[lines["elevator"]["endSample"]:lines["stairs"]["startSample"]].any()
    assert np.min(np.array(actors["M"])[:,COLUMNS.index("load")])==1
    assert np.min(np.array(actors["C"])[:,COLUMNS.index("cradle")])==1
    assert not np.array(actors["C"])[:,COLUMNS.index("walk")].any()
    assert all(not shot["offscreen"] for shot in play.shots)
    assert play.shots[-1]["id"]=="stairs"
    print("PASS captions, board, cameras, articulation, four float32 stems, gaps, 24-bit master", play.N)

if __name__=="__main__":
    verify()
