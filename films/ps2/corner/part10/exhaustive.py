"""Measure prop support, planted shoes and row fit on the production clock."""
import play as p,preflight as pf,numpy as np
from sound import dump
p.setup(180,0);p.data();pf.clock(p)
last={};stats={w:dict(max_step=0,max_reach=0,max_wrist=0) for w in "MGD"}
heights=[]
for f in range(p.N):
    pf.blocking(p,f)
    rows=p.rows_at(f)
    for w in "MGD":
        r=rows[w]
        ft=p.footprints(w,f,r)
        assert np.min(ft[:,1])>=0
        b=p.Batch()
        arms=p.arms(b,w,f,r,rows)
        pf.contacts(p,w,f,arms)
        st=stats[w]
        reach=np.max(np.linalg.norm(arms[:,0]-arms[:,2],axis=1))
        st["max_reach"]=max(st['max_reach'],float(reach))
        if f:
            feet,wr=last[w]
            delta=np.max(np.linalg.norm(wr-arms[:,2],axis=1))
            if delta>st["max_wrist"]:st.update(max_wrist=float(delta),frame=f)
            # Check the locked phase of each alternating gait, away from turns.
            if r[19] and p.curves[w][f-1,19] and r[20]>p.curves[w][f-1,20]:
                for j in [0,1]:
                    if ft[j,1]==feet[j,1]==0:
                        st['max_step']=max(st['max_step'],float(np.linalg.norm(ft[j]-feet[j])))
        last[w]=ft,arms[:,2]
    if f%75==0:
        for w in 'MGDTXS':pf.costume(p,w,f)
    if f in [p.start['almost'],p.start['stand']+33,p.N-1]:
        for w in "MGXS":
            r=rows[w]
            x,z=p.seats[w]
            hip=r[:3]+p.rot(*r[3:6])@[0,-.608,-.026]
            base=p.footprints(w,f,r)
            assert all(base[:,2]-.077>z+.221)
            if r[18]==1:assert .585<hip[1]<.643 and abs(hip[2]-z)<.072
            heights.append(dict(frame=f,actor=w,chair=[x,.5,z],hip=hip.tolist(),feet=base.tolist()))
print(stats,flush=True)
dump("out/part10/verification/contacts.json",dict(stats=stats,poses=heights,frames=p.N))
for w,s in stats.items():
    assert s['max_step']<1e-5,(w,s)
    assert s['max_wrist']<.18,(w,s)
from itertools import combinations
minimum={}
for u,v in combinations(p.cast,2):
    dist=np.linalg.norm((p.curves[u]-p.curves[v])[:,[0,2]],axis=1)
    for f in np.flatnonzero(dist<.50):
        seen=p.drawlist(f,p.lenses[f])
        if u in seen and v in seen:
            assert dist[f]>.47,(f,u,v,dist[f])
            minimum[u+v]=min(minimum.get(u+v,1),float(dist[f]))
print("Closest visible anchor pairs under half a metre",minimum)
print("PASS",p.N)
