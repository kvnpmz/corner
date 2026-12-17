"""Measure prop support, planted shoes, cuffs and hand geometry on the edit clock."""
import play as p, preflight as pf,numpy as np
from sound import dump
from scipy.spatial import cKDTree
p.setup(180,0);p.data();pf.clock(p)
P=p.A([0.,0.,0.])
def verts(batch):
    return np.concatenate([v[:,:3] for vs,_,_ in batch.parts.values() for v in vs]).astype(float)
paper=p.Batch();p.burger(paper,P,True,True,.44)
vs,fs,_=paper.parts['doublePaper',0]
q=np.concatenate(vs)[:,:3][np.concatenate(fs).reshape(-1,3)]
pts=np.concatenate([q[:,0]+(q[:,1]-q[:,0])*u/18+(q[:,2]-q[:,0])*v/18 for u in range(19) for v in range(19-u)])
wrap=cKDTree(pts)
def dist(a,b):return float(a.query(b)[0].min())
records=[];last={};stats={w:dict(reach=0,step=0,wrist=0) for w in "MGDXS"}
for f in range(p.N):
    pf.blocking(p,f)
    rows=p.rows_at(f)
    food=p.parcel(f)
    active=p.touch-32<=f<=p.ready+8
    for w in 'MGDXS':
        row=rows[w]
        ft=p.footprints(w,f,row)
        if w in 'GX' and active:
            b=p.Batch()
            arms=p.person(b,w,f)
            assert np.isfinite(verts(b)).all()
        else:
            arms=p.arms(p.Batch(),w,f,row,rows,getattr(p.cast[w],'shoulder',None))
        pf.contacts(p,w,f,arms)
        st=stats[w]
        st['reach']=max(st['reach'],float(np.linalg.norm(arms[:,0]-arms[:,2],axis=1).max()))
        if f:
            feet,wr=last[w]
            delta=float(np.linalg.norm(wr-arms[:,2],axis=1).max())
            if delta>st['wrist']:st.update(wrist=delta,frame=f)
            if w in p.seats:st['step']=max(st['step'],float(np.linalg.norm(ft-feet)))
        last[w]=ft,arms[:,2]
    if active or f==p.N-1:
        G=p.Batch();X=p.Batch()
        org,v=p.gus_palm(f,food)
        wg=p.support(G,org,p.skin['G'],v,p.settle(f))
        org,v=p.tanner_palm(f,food)
        wx=p.receive(X,org,p.skin['X'],v)
        assert np.allclose(wg,last['G'][1][0]) and np.allclose(wx,last['X'][1][0])
        g,x=verts(G),verts(X)
        hands=np.vstack([g,x])
        knee=np.vstack([last[w][0]+[0,.573,-.003] for w in 'GX'])
        record=dict(f=f,G=dist(wrap,g-food),X=dist(wrap,x-food),separation=dist(cKDTree(g),x),
                    knee=dist(cKDTree(knee),hands)-.082,chair=float(hands[:,2].min()-14.521),
                    cuff=float(np.linalg.norm(wg-wx)-.088),**p.owners(f))
        records.append(record)
    if f%90==0:
        for w in 'MGDXST':pf.costume(p,w,f)
    if f%300==0:print(f,stats,flush=True)
dump("out/part11/verification/contacts.json",dict(stats=stats,frames=p.N,contact=records,first=p.touch,load=p.load,release=p.release,final=p.owners(p.N-1)))
for w,st in stats.items():assert st['step']<.00001 and st['wrist']<.067,(w,st)
for k in ('G','X','knee','separation','chair','cuff'):
 print(k, min((r[k],r['f']) for r in records),max((r[k],r['f']) for r in records))
for r in records:
    assert r['knee']>-.008 and r['chair']>.08 and r['cuff']>.012 and r['separation']>.002,r
    assert r[r['load']]<.005,r
    assert all(r[k]<.006 for k in r['double']),r
print("PASS",p.N,stats)

sweep={r['f']:r for r in records}
assert min(sweep[f]['X'] for f in range(p.touch-32,p.touch))>.002
assert max(sweep[f]['X'] for f in range(p.touch,p.ready+9))<.001
assert max(sweep[f]['G'] for f in range(p.touch-32,p.release))<.001
assert min(sweep[f]['G'] for f in range(p.release,p.ready+9))>.005
still=[]
for f in [p.rest,p.N-1]:
    pose=p.rows_at(f)['G']
    trouser=p.Batch()
    p.legs(trouser,'G',pose[:3],p.rot(),p.footprints('G',f,pose),1,p.rot(*pose[3:6]))
    vs,fs,_=trouser.parts['check',0]
    q=np.concatenate(vs)[:,:3][np.concatenate(fs).reshape(-1,3)]
    edge=cKDTree(np.concatenate([q[:,0]+(q[:,1]-q[:,0])*u/45+(q[:,2]-q[:,0])*v/45
                                 for u in range(46) for v in range(46-u)]))
    hand=p.Batch()
    org,loose=p.gus_palm(f,p.parcel(f))
    p.support(hand,org,p.skin['G'],loose,p.settle(f))
    d=dist(edge,verts(hand))
    assert d<.003,(f,d)
    still.append([f,d,org.tolist()])
assert still[0][2]==still[1][2]
dump("out/part11/verification/knee.json",dict(unit='m',samples=still,still_to=p.N))
print('PASS first touch, load, release and final hand',p.touch,p.load,p.release,still)
