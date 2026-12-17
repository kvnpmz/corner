"""Conform the test to the locked voices. Record all render inputs."""
import numpy as np
import sound
from readings import HERE, OUT, conform
from acting import performance, camera
from board import compose
from characters.perform import COLUMNS

def stamp(s):
    s, ms = divmod(round(s/48),1000)
    return f"00:{s//60:02d}:{s%60:02d},{ms:03d}"

def subtitles(events):
    return "\n".join(f'{i}\n{stamp(e["startSample"])} --> {stamp(e["endSample"])}\n{e["text"]}\n' for i,e in enumerate(events,1))

def tracks(events, n):
    art = {k:np.zeros((n,4)) for k in "MGO"}
    for e in events:
        art[e["speaker"]][e["start"]:e["end"]] = sound.shapes(sound.wav(e["path"]))
    from board import CLICKS
    for f in CLICKS:
        art["M"][f-4:f+4,2]=[.1,.4,.7,1.,1.,.6,.25,0.]
    actors = {k:[performance(k,f,events,v).tolist() for f,v in enumerate(track)] for k,track in art.items()}
    return {k:v.tolist() for k,v in art.items()}, actors

if __name__=="__main__":
    events=conform()
    board=compose(events)
    art,actors=tracks(events,board["frames"])
    cams=[]
    for shot in board["shots"]:
        for f in range(shot["start"],shot["end"]):
            p,t,v=camera(f,shot)
            cams.append([shot["id"],*p,*t,v])
    for name,value in dict(performance=events,shots=board,articulation=art,
                           animation=dict(columns=COLUMNS,actors=actors),cameras=dict(frames=cams)).items():
        sound.dump(HERE/(name+".json"),value)
    (OUT/"channel.srt").write_text(subtitles(events),encoding="utf-8")
    print("PASS conform", len(cams), "frames")
