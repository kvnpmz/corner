"""Frame-clock tests using live geometry, including skinning and actual windshield triangles."""
import numpy as np
from pink_coupe.clearance import triangles, _intersect
import play, screening, blocking as b
from ensemble.perform import rig

def shell():
    return {k:triangles(k) for k in ('body','glass_fixed','headliner','dash','door_L','steering')}

def obstructions(scene,f,k,balcony):
    eye=screening.landmarks(k,f,play.pose(k,f))['centre']
    v=np.array([eye,balcony,eye])
    return {name for name,tris in scene.items() if next(_intersect(np.broadcast_to(v,tris.shape),tris),None) is not None}

def skin(p,side):
    d=rig.hands
    q,_=rig.skin(p['R'],p['P'],d[side+'xyz'],d[side+'weight'])
    w=p['P']['wrist.'+side]
    q=w+.84*(q-w)
    p['touch'](side,q)
    return q

def run():
    play.data()
    scene=shell()
    for f in (8,199,1625,1655):
        for k in (('M',) if f==199 else 'MG'):
            path=obstructions(scene,f,k,b.BAL-[0,0,b.road(f)])
            assert path=={'glass_fixed'},(f,k,path)
    assert 'dash' in obstructions(scene,205,'G',b.BAL)
    assert 'body' in obstructions(scene,1655,'M',[2.32,12,8])
    for f in (0,29,152,224,536,711,965,1010,1029,1077,1123,1199,1277,1650):
        p=play.pose('M',f)
        q=skin(p,'L')
        hub,r=b.rim(1)
        assert np.linalg.norm(q-hub,axis=1).min()<.025,f
        assert np.linalg.norm(q-b.A([.35,.75,.382]),axis=1).min()>.08
    for f in range(151,215,3):
        p=play.pose('M',f);at,r,grip=b.gunframe(p)
        q=skin(p,'R')
        assert np.linalg.norm(q-grip,axis=1).min()<.031
        assert ((q-at)@r)[:,0].max()<.001
        assert np.linalg.norm(at+r@[.108,.1197,0]-grip)>.17
    for f in range(982,1203):
        k='L' if f<1029 else 'M';p=play.pose(k,f)
        q=skin(p,'L' if k=='L' else 'R')
        nib,d=b.pen(p['c'],p if k=='M' else None)
        axis=np.clip((q-nib)@d,.02,.173)
        gap=np.linalg.norm(q-nib-axis[:,None]*d,axis=1).min()
        assert gap<.023,(f,gap)
        if 1054<=f<1120:
            l=play.pose('L',f);o,R=b.orderpad(l['c'])
            end=o+R@b.autograph((f-1054)/65)
            assert np.linalg.norm(nib-end)<.0005
            assert np.linalg.norm(nib-(end+[0,.006,0]))>.005
            assert np.linalg.norm(o-l['P']['wrist.R'])<.24
    line=next(e for e in play.events if e['id']=='backup')
    for f in range(line['start'],line['end']):
        driver=screening.landmarks('M',f,play.pose('M',f))
        gus=screening.landmarks('G',f,play.pose('G',f))
        assert screening.sightline(driver,gus['centre'])<12,f
    assert len([e for e in play.events if e['speaker']=='K'])==4
    assert not any(e['speaker']=='P' for e in play.events)
    print('PASS glass sightlines, belt cast, rim contact, holstered pistol, handoff and growing ink')
if __name__=='__main__':run()
