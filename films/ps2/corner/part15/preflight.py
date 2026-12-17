"""Include every source painting and the actual voice bytes in both forced probes."""
from pathlib import Path
import json

def inputs():
    assets=[f for f in Path("media/cast_part15").rglob("*") if f.is_file()]
    assets.extend(e["path"] for e in json.loads(Path("part15/performance.json").read_text()))
    return assets+["audio/mix_part15.py","audio/part15/mix.wav","audio/part15/foley.wav","out/part15/channel.srt"]

def frames(play):
    return [s["start"] for s in play.shots]+[154,249,352,524,610,1068,1116,1395,1456,1644,1696]

def properties(play,st):
    import numpy as np
    from characters.perform import INDEX
    def channels(f):
        for r in play.rows(f).values():
            for field in ("blink","jaw","lopen","ropen"):
                assert 0 <= r[INDEX[field]] <= 1
            assert np.isfinite(r).all()
    return {"channel.channels":(st.integers(0,play.N-1),channels)}

def constraints(play,c):
    from board import CLICKS
    from scipy.io import wavfile
    import numpy as np
    _,fx=wavfile.read("audio/part15/foley.wav")
    for j,f in enumerate(CLICKS):
        def onset(f=f):
            a=f*1600-700
            return a+int(np.flatnonzero(abs(fx[a:a+1400,0])>.01)[0])
        c.foley("tongue"+str(j),f,onset,tolerance_samples=100)
    assert next(e["start"] for e in play.events if e["id"]=="clock")-240==36*30
