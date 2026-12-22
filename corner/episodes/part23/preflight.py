"""Properties measured from live joints, samples and the two end rails."""
from scipy.io import wavfile
import numpy as np
import blocking as b

def inputs():
    return ['episodes/part23/audio/foley.wav']
def knock():
    rate,x=wavfile.read(inputs()[0])
    assert rate==48000
    a=b.edit(894)*1600
    return a+int(np.where(abs(x[a:a+4800]).max(1)>.045)[0][0])
def oak(f):
    o,Q,_=b.load(f)
    return min(max(b.JAMB-abs(x),abs(z)-b.DEPTH)
               for s in (-1,1) for t in (-1,1)
               for x,_,z in [o+Q@[s*.456,-b.RAIL,t*1.032]])
def constraints(play,c):
    import screening
    from board import compose
    def grip(k,side,f):
        p=play.pose(k,f)
        return p['P']['wrist.'+side],p['arms'][side]['wrist']
    for k in 'MG':
        for side in 'LR':
            c.contact(k+side,(b.edit(548),play.N),lambda f,k=k,side=side:grip(k,side,f),tolerance=.00001)
    def sight(f):
        g=screening.landmarks('G',f,play.pose('G',f))
        return g['centre'],g['ray'],screening.landmarks('R',f,play.pose('R',f))['centre']
    c.eyeline('tail',(b.edit(1565),b.edit(1603)),sight,degrees=6)
    c.foley('knock',b.edit(896),knock,tolerance_samples=100)
    c.continuity('sofa',lambda f:b.load(b.action(f))[0],max_jump=.065)
    c.clearance('oak',(b.edit(720),b.edit(1280)),lambda f:oak(b.action(f)),minimum=0,every=True)
    c.dialogue('retime',compose,duration_frames=(-2,4),check=lambda board,events:board['frames']==play.N)
def properties(play,st):
    def rigid(f):
        a,b0=[b.rail(b.action(f),k,1)[0] for k in 'MG']
        assert abs(np.linalg.norm(a-b0)-2*np.hypot(.246,b.END))<1e-8
    return {'rail.rigid':(st.integers(b.edit(480),play.N-1),rigid)}
def frames(play):
    return list(map(b.edit,[1,59,60,65,169,414,415,548,581,896,978,1155,1196,1293,1341,1498,1584,1728]))+[165,232,496,531,852,1130]
