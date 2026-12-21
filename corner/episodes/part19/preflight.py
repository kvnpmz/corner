"""Geometric rules on the dressed, compiled poses. All spans are half open."""
import numpy as np
from functools import lru_cache
import blocking as b

def constraints(play,c):
    from screening import landmarks
    from board import compose
    @lru_cache(32)
    def driver(f):
        return play.pose('M',f)
    def hub(f):
        p=driver(f)
        q,r=b.rim(1)
        finger=b.norm(b.A([0,.29,1.]))
        return p['P']['wrist.L']+.084*finger-.037*r,q
    def barrel(f):
        p=driver(f)
        h,R,g=b.gunframe(p)
        return np.linalg.norm((p['P']['wrist.R']-h)[:2])-.055
    def ink(f):
        p=driver(f)
        o,R=b.orderpad(play.pose('L',f)['c'])
        mark=(f-1054)/65
        return b.pen(p['c'],p)[0],o+R@b.autograph(mark)
    def penowner(f):
        p=driver(f); c=p['c']
        o,r=b.orderpad(play.pose('L',f)['c'])
        v,axis=b.pen(c,p)
        if np.linalg.norm(v-(o+r@[.061,.03,.079]))<1e-7:return 'clip'
        if np.linalg.norm(v-(p['S']+p['C']@[.012,-.224,.215]))<1e-7:return 'jacket'
        if c['reach']>=.999 and c['signing']>=18:return 'M'
        return 'L'
    def subject(f):
        who=landmarks('G',f,play.pose('G',f))
        return who['centre'],who['ray'],landmarks('L',f,play.pose('L',f))['centre']
    c.contact('wheel',(0,play.N),hub,tolerance=.002)
    c.contact('signature',(1054,1120),ink,tolerance=.0005,every=True)
    c.clearance('wrist-holster',(123,240),barrel,minimum=.006,every=True)
    c.ownership('pen',[(960,982,'clip'),(982,1029,'L'),(1029,1202,'M'),(1202,1240,'jacket')],penowner)
    c.eyeline('seconds',(1527,1589),subject,degrees=9)
    c.dialogue('retime',compose,duration_frames=(-2,4))
    c.continuity('nib',lambda f:b.pen(driver(f)['c'],driver(f))[0],cuts=[995,1051,1118,1170],max_jump=.026)

def properties(play,st):
    def duck(f):
        p=play.pose('G',f)
        assert p['H'][1]<.83 and play.pose('M',f)['H'][1]>1.11
        length=np.linalg.norm(np.diff(b.belt(p,-1),axis=0),axis=1).sum()
        assert 1.30<length<1.45
    def seated(f):
        for k,s in [('M',1),('G',-1)]:
            r=play.row(k,f)
            assert r[play.columns.index('seat')]==1 and r[0]==s*.37
    return {'cover.fold':(st.integers(29,519),duck),'cover.seats':(st.integers(0,play.N-1),seated)}

def frames(play):
    return [4,15,27,59,60,64,150,197,223,549,818,849,996,1028,1078,1114,1194,1222,1641,1654]
