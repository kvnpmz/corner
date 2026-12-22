"""All four hands against the drawn rails, soles and transfers at 30 Hz."""
import numpy as np
import play, blocking as b, furniture as sofa, mesh_checks as mc, sound
from ensemble import hands
from model import Mesh
from preflight import oak

def finger(p,k,s,side,f):
    d=hands.rig.hands
    q=hands.drawn(p,side,hands.rig.skin(p['R'],p['P'],d[side+'xyz'],d[side+'weight'])[0])
    p['touch'](side,q)
    o,Q=b.rail(f,k,s)
    v=(q-o)@Q
    radius=np.linalg.norm(v[:,1:],axis=1)
    lower=radius[(v[:,1]<-.008)&(abs(v[:,0])<.085)]
    assert len(lower) and lower.min()<.019,(k,f,side,lower)
    assert min(radius)>.01599
    return min(radius)-b.RADIUS

def casing(f):
    o,Q,_=b.load(f)
    return o+Q@[b.TOUCH_X,-b.RAIL,1.032]

def tests():
    play.data()
    play.make_cast(reuse_maps=True)
    assert np.allclose(casing(896)[[0,2]],[b.JAMB,-b.DEPTH],atol=1e-8)
    assert np.isclose(casing(896)[2]-casing(778)[2],.0254)
    assert np.allclose(casing(778)[[0,2]],casing(982)[[0,2]])
    assert casing(1128)[2]<casing(978)[2]-.15
    assert min(oak(f) for f in range(1170,1280))>.012
    assert b.load(1295)[0][2]>1.65 and b.body('M',1295)[2]>.14
    assert b.floor(b.boot('G',1,1739)[0][2])==-9*b.DROP
    assert b.floor(b.boot('M',1,1739)[0][2])==-2*b.DROP
    # Negative control for the clearance probe.
    a=Mesh()
    a.box([0,0,0],[1,1,1],'ffffff')
    a2=Mesh()
    a2.box([.49,.48,0],[.5,.5,.5],'ffffff')
    assert mc.hits(mc.triangles(a),mc.triangles(a2))>0
    def pairs(f,people):
        if f>=b.edit(530):
            h=sofa.sofa(b.action(f))
            for k,(p,m) in people.items():
                yield k,'carry',m,h
    samples=sorted(set([0,6,53,98,163,328,412,423,469,481,519,535,548,559,575,581,594,599,615,634,
        750,896,1023,1115,1147,1186,1204,1253,1292,1314,1345,1422,1490,1587,1596,1636,1640,1643,1661,1685,1705,1721,1739]))
    samples=sorted(set(map(b.edit,samples))|{143,165,206,215,231,250,313,492,501,522,537,848,1130})
    report=mc.audit(play,samples,pairs=pairs,include_edges=True,floor=lambda k,f,v:b.floor(v[:,2]))
    contacts=[]
    last={}
    soles={}
    for k in 'MG':
        for s,side in b.SIDES:
            m=Mesh()
            play.cast[k].shoe(m,np.arange(10)*np.pi/5,s)
            soles[k,s]=np.unique(mc.triangles(m).reshape(-1,3),axis=0)
    for frame in range(b.edit(548),play.N):
        f=b.action(frame)
        wrist=ankle=gap=support=slide=0.
        for k in 'MG':
            p=play.pose(k,frame)
            levels=[]
            for s,side in b.SIDES:
                P=p['P']
                wrist=max(wrist,np.linalg.norm(P['wrist.'+side]-p['arms'][side]['wrist']))
                ankle=max(ankle,np.linalg.norm(P['foot.'+side]-b.boot(k,s,f)[0]))
                gap=max(gap,finger(p,k,s,side,f))
                pts=soles[k,s]@p['R']['foot.'+side].T+P['foot.'+side]
                level=min(pts[:,1]-b.floor(pts[:,2]))
                assert level>-.00001,(k,f,level)
                levels.append(level)
                prev=last.get((k,s))
                if prev is not None and level<.0001 and prev[0]<.0001:
                    slide=max(slide,abs(prev[1]-pts).max())
                last[k,s]=(level,pts)
            support=max(support,abs(min(levels)))
        assert max(wrist,ankle,support,slide)<.00001,(f,wrist,ankle,support,slide)
        contacts.append([frame,*b.load(f)[0],*casing(f),wrist,ankle,gap,support,slide])
    worst=dict(zip(('wrist','ankle','fingerToRail','support','slide'),np.max(np.array(contacts)[:,-5:],axis=0).tolist()))
    sound.dump(play.HERE/'checks/carry.json',dict(worst=worst,meshes=report,units='m',timeline=sound.digest(play.HERE/'animation.json'),
        columns='frame x y z snagX snagY snagZ wrist ankle fingerToRail support slide',trace=contacts))
    print('PASS carry',len(contacts),'frames',len(samples),'mesh audits',worst)

if __name__=='__main__':tests()
