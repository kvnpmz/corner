"""Recompute from live transforms and the actual stem, independent of the cue sheet."""
import numpy as np
from scipy.io import wavfile
from ensemble import hands
import screening,blocking as b
def inputs():
    return ['episodes/part24/audio/foley.wav']

def constraints(play,c):
    sr,x=wavfile.read(inputs()[0])
    assert sr==48000
    def onset(f):
        a=f*1600-300
        hits=np.flatnonzero(np.abs(x[a:a+750]).max(axis=1)>.013)
        return int(a+hits[0]) if len(hits) else None
    for f in [64,764,876,1636,1661,1686]:
        c.foley('impact'+str(f),f,lambda f=f:onset(f),tolerance_samples=160)
    assert not np.any(x[623*1600:764*1600])
    assert not np.any(x[1557*1600:1636*1600])
    def gap(f):
        pose=play.pose('M',f)
        return np.linalg.norm(hands.grip(pose,'R')-hands.grip(pose,'L'))
    c.clearance('hands-apart',(1530,1626),gap,minimum=.08,every=True)
    c.ownership('folded-wallet',[(1529,1556,'hand'),(1556,1687,'lapel')],
                lambda f:'hand' if b.wallet_visible(f) else 'lapel')
    c.contact('same-lapel',(1556,1583),lambda f:(b.wallet(f)[0],b.wallet(1242)[0]),tolerance=.001,every=True)
    c.clearance('glass',(782,814),lambda f: b.glass(f)[0][1]-b.card(f)[0][1]-.004,minimum=.09,every=True)
    c.contact('pass',(783,847),lambda f:(hands.grip(play.pose('G',f),'R',(2,3)),b.card(f)[0]+b.card(f)[1]@[.031,.009,.004]),tolerance=.004,every=True)
    c.clearance('cuff',(828,864),lambda f:play.pose('G',f)['P']['wrist.R'][2]-.225,minimum=.01,every=True)
    c.contact('sip',(807,835),lambda f:(screening.landmarks('I',f,play.pose('I',f))['mouth'],b.glass(f)[0]+b.glass(f)[1]@[0,.11,-.043]),tolerance=.014,every=True)
    c.contact('pole',(641,772),lambda f:(hands.grip(play.pose('D',f),'L'),b.POLE+b.Y*(1.8-.49*play.row('D',f)[play.columns.index('finish')]+.07*play.row('D',f)[play.columns.index('arc')])),tolerance=.01,every=True)
    c.continuity('drink',lambda f:b.glass(f)[0],max_jump=.022)
    c.continuity('bifold',lambda f:b.wallet(f)[0],max_jump=.031)
    def marks(k,t):
        def sight(f):
            a=screening.landmarks(k,f,play.pose(k,f))
            target=screening.landmarks(t,f,play.pose(t,f))['centre'] if type(t)==str else t(f)
            return a['centre'],a['ray'],target
        return sight
    c.eyeline('confide',(1139,1199),marks('M','G'),degrees=10)
    c.eyeline('bill',(1340,1416),marks('M',lambda f:b.wallet(f)[0]),degrees=13)
    c.eyeline('return',(1540,1558),marks('G',lambda f:b.wallet(f)[0]),degrees=14)
    c.eyeline('tuition',(1575,1606),marks('M','G'),degrees=10,every=True)
    c.eyeline('reaction',(1577,1606),marks('G','M'),degrees=10,every=True)
