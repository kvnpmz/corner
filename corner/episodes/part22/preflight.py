"""Independent cut, contact and measured Foley onsets for Part 22."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile

def inputs():
    return ['episodes/part22/audio/foley.wav']

def constraints(play,c):
    import blocking as b
    from board import compose
    from model import A
    from tabby import track
    from screening import landmarks
    events={e['id']:e for e in play.events}
    r=events['insist']['end']+80
    final=events['test']['end']+60
    rate,stem=wavfile.read(Path(__file__).parent/'audio/foley.wav')
    assert rate==48000
    def onset(f):
        def sample():
            start=(f-1)*1600
            a=np.flatnonzero(np.abs(stem[start:start+3200]).max(1)>.00015)
            return int(a[0])+start if len(a) else None
        return sample
    c.foley('seal',r-4,onset(r-4),tolerance_samples=240)
    c.foley('second',final,onset(final),tolerance_samples=240)
    def ear(f):
        p=play.pose('M',f)
        return p['H']+p['R']['head']@[.083,-.018,0],b.GRILLE
    c.contact('vent',(r-735,r-672),ear,tolerance=.001,every=True)
    def plant(f):
        q=track(f-r)[3][0][0]
        return q-A([0,.017,0]),A([q[0],0,q[2]])
    c.contact('front-sock',(r+11,play.N),plant,tolerance=.0001,every=True)
    def sight(f):
        a=landmarks('M',f,play.pose('M',f))
        return a['centre'],a['ray'],track(f-r)[2]
    c.eyeline('kitty',(events['test']['start'],events['test']['end']),sight,degrees=9)
    c.dialogue('waits',compose,duration_frames=(-2,4),lines=['meat','insist','test'])
