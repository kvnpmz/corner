"""Direct skin and landmark tests, with misses as negative controls."""
import numpy as np
from ensemble.perform import rig
import play, blocking as b,stalls
from preflight import click

def skin(p,side):
    d=rig.hands
    q,_=rig.skin(p['R'],p['P'],d[side+'xyz'],d[side+'weight'])
    q=b.mix(p['P']['wrist.'+side],q,.84)
    p['touch'](side,q)
    return q

def run():
    play.data()
    z=play.events[-1]['end']
    contact=z+568
    assert abs(click(z)-contact*1600)<1600 and abs(click(z)-(contact-2)*1600)>1600
    for f in list(range(z+139,z+625,6))+[contact,contact-1,contact+1]:
        p=play.pose('M',f)
        for s in ['L','R']:
            ankle=p['P']['foot.'+s]
            assert ankle[1]-.095>.193 and p['P']['lowerleg01.'+s][1]>.732
        q=skin(p,'L')
        o,a,t=b.tool(p['c'])
        axis=b.norm(a-o)
        def grip(c):
            along=np.clip((q-c)@axis,-.076,.083)
            return np.min(np.linalg.norm(q-c-along[:,None]*axis,axis=1))
        assert grip(o)<.024 and grip(o-[.16,0,0])>.06,(f,grip(o))
        if z+223<=f<=contact:
            assert np.linalg.norm(t+[.025,0,0]-b.FOOT)<.001
        if f>=z+612: assert np.linalg.norm(t-b.FOOT)>.2
    def height(t):
        p=play.pose('M',t+z)
        return (skin(p,'L')-b.tool(p['c'])[0])[:,1].max()
    assert height(247)>height(263)+.005 and abs(height(264)-height(280))<.0001
    assert height(263)>height(568)+.006
    for t in range(669,743):
        p=play.pose('G',t+z)
        h=(skin(p,'L')-p['H'])@p['R']['head']-b.cup(p['c'])
        assert np.linalg.norm(h-[.049,0,0],axis=1).min()<.004
        assert np.linalg.norm(h-[-.065,0,0],axis=1).min()>.04
    for t in (224,861,945,1016):
        assert np.allclose(stalls.case_origin(t)+[-.056,.024,.175],b.FOOT)
    assert stalls.shoe(1024,1)[0][0]-stalls.shoe(1024,-1)[0][0]>.48
    assert b.sheet(310)[-1,0]>.41 and b.sheet(400)[-1,0]<.36
    assert b.sheet(1225)[-1,0]>.46 and b.sheet(1304)[-1,0]<.29
    p=play.pose('M',z+1304)
    nose=p['H']+p['R']['head']@[0,-.041,.111]
    assert np.linalg.norm(nose-b.sheet(1304)[-1])<.024
    assert np.linalg.norm(nose-b.sheet(1250)[-1])>.15
    print('PASS seated reach, lifted shoes, skinned grip and thumb, earcup, transfer, Foley, roll and nose')

if __name__=='__main__':run()
