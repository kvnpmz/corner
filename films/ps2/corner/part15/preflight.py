"""Include every source painting and the actual voice bytes in both forced probes."""
from pathlib import Path
import json

def inputs():
    assets=[f for f in Path("media/cast_part15").rglob("*") if f.is_file()]
    assets.extend(e["path"] for e in json.loads(Path("part15/performance.json").read_text()))
    return assets+["audio/mix_part15.py","audio/part15/mix.wav","out/part15/look/table.srt"]

def frames(play):
    return [s["start"] for s in play.shots]+[180,215]

def properties(play,st):
    import numpy as np
    from characters.perform import INDEX
    def channels(f):
        for r in play.rows(f).values():
            for field in ("blink","jaw","lopen","ropen"):
                assert 0 <= r[INDEX[field]] <= 1
            assert np.isfinite(r).all()
    return {"table.channels":(st.integers(0,play.N-1),channels)}
