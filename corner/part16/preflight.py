"""Include every source painting and the actual voice bytes in both forced probes."""
from pathlib import Path
import json

def inputs():
    assets=[f for f in Path("media/cast_part16").rglob("*") if f.is_file()]
    assets.extend(e["path"] for e in json.loads(Path("part16/performance.json").read_text()))
    return assets+["audio/mix_part16.py","audio/part16/mix.wav","audio/part16/foley.wav",
                   "audio/part16/music.wav","audio/part16/atmosphere.wav",
                   "audio/part16/dialogue.wav","out/part16/night.srt"]

def frames(play):
    return [s["start"] for s in play.shots]+[10,66,81,144,185,265,359,429,494,559,620,682,721,751,817,877,895,940,996,1034,1072,1101,1125,1154,1183,1212,1238,1302,1379,1416,1438,1461,1495,1518,1544,play.N-1]

def properties(play,st):
    import numpy as np
    from characters.perform import INDEX
    def channels(f):
        for r in play.rows(f).values():
            for field in ("blink","jaw","lopen","ropen"):
                assert 0 <= r[INDEX[field]] <= 1
            assert np.isfinite(r).all()
    return {"night.channels":(st.integers(0,play.N-1),channels)}

def constraints(play,c):
    from board import compose
    from scipy.io import wavfile
    from sightlines import landmarks
    import numpy as np
    from characters.perform import INDEX
    _,fx=wavfile.read("audio/part16/foley.wav")
    def onset():
        a=1416*1600-700
        return a+int(np.flatnonzero(abs(fx[a:a+1400,0])>.0012)[0])
    c.foley("lift_bell",1416,onset,tolerance_samples=100)
    # Use the actual sole contact from the rig for the wide shots as they walk and arrive.
    # The smooth pressure envelope becomes audible within 14 ms of the plant.
    from characters.perform import INDEX
    for actor,f in (("M",559),("M",579),("M",1183)):
        before=play.rows(f-1)[actor][INDEX["walk"]]
        after=play.rows(f)[actor][INDEX["walk"]]
        assert before*after<=0 and before!=after
        offset=round(1600*(before/(before-after)-1))
        def contact_sample(start=f*1600+offset):
            heard=np.flatnonzero(np.max(abs(fx[start-96:start+720]),axis=1)>.0012)
            assert len(heard)>0
            return start-96+int(heard[0])
        c.foley("shoe_"+str(f),f,contact_sample,tolerance_samples=672,offset_samples=offset)
    c.continuity("walk",lambda f:play.rows(f)["M"][:3].tolist(),max_jump=.048)
    c.dialogue("takes",compose,duration_frames=(-2,3))
    def eyes(k,f):return landmarks(k,f,play.rows(f)[k])
    # Each hold includes independent jaw and head motion on the speaking side.
    for label,k,d,span in [
        ("aside","M","G",(122,157)), ("mile","G","M",(258,289)),
        ("counting","M","C",(484,506)), ("heard","C","M",(412,443)),
        ("date","M","C",(752,777)), ("hand","G","M",(924,947)),
        ("challenge","C","M",(1023,1053)), ("campus","M","C",(1095,1162)),
        ("fourth","C","M",(1303,1324)), ("nod","M","C",(1446,1476)),
        ("listen","C","M",(1446,1472)), ("stairs","C","M",(1493,1542)),
        ("hold","M","C",(1493,1531))]:
        def glance(f,k=k,d=d):
            return *eyes(k,f)[:2],eyes(d,f)[0]
        c.eyeline(label,span,glance,degrees=13 if label=="challenge" else 11)
    c.continuity("carry",lambda f:play.rows(f)["C"][:3].tolist(),max_jump=.051)
    c.clearance("heads",(0,play.N),lambda f:float(np.linalg.norm(eyes("M",f)[2]["H"]-eyes("C",f)[2]["H"])-.221),minimum=.004)
    for name,side in (("back","R"),("knees","L")):
        def grip(f,side=side):
            m=play.rows(f)["M"]
            start=INDEX[side.lower()+"x"]
            return eyes("M",f)[2]["P"]["wrist."+side],m[start:start+3]
        c.contact(name+"_support",(0,play.N),grip,tolerance=.009)
