"""Paint, upload and exercise every registered operation before a long render."""
import sys
from pathlib import Path
from exhaustive import eyes,examine
from characters import figure,men
import play,registry
import numpy as np
from readings import V,sound

def smoke():
    play.setup(180,0)
    play.data()
    for k in "MGCF":
        assert registry.lookup(k) is not None and play.cast[k].key==k
        eyes(k)
        x=examine(k,dict(M=0,G=361,C=1480,F=839)[k])
        assert not x["zero"] and not x["crossings"] and not x["duplicates"]
    assert not np.array_equal(play.cast["M"].d["base"],play.cast["G"].d["base"])
    assert play.cast["M"].design["head"]=="renzo.npz"
    y,x=np.mgrid[:384,:384]-192
    sclera=np.hypot(x,y)>=.35*192
    assert np.array_equal(men.PLAIN["eyeM"][sclera],men.PLAIN["eyeG"][sclera])
    assert not np.array_equal(men.PLAIN["eyeM"],men.PLAIN["eyeG"])
    assert play.render(0).size==(180,320)
    paths={}
    for f in play.ENGINE.glob("*.py"):
        if f.stem in sys.modules:
            assert Path(sys.modules[f.stem].__file__).resolve()==f
            paths[f.stem]=str(f)
    assert not any(k.startswith("engine.") for k in sys.modules)
    if play.ENGINE == play.HERE.parent / "engine":
        assert not any("/frozen/" in str(getattr(m,"__file__","")) for m in list(sys.modules.values()))
    sound.dump(V/"live-imports.json",paths)
    print("PASS MGCF",paths.keys())

if __name__=="__main__":
    smoke()
