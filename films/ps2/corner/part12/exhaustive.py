"""Recompute the live curves, full clock and prop contacts independently of rendering."""
import play as p,preflight as pf,numpy as np,json
from sound import dump
p.setup(180,0);p.data();pf.clock(p)
arm={}
def hand(w,f,s):
    if (w,f) not in arm:
        rows=p.rows_at(f)
        arm[w,f]=p.arm_targets(w,f,rows[w],rows)
    S,E,W,R,style=arm[w,f][int(s>0)]
    return W+R@[0,.049,0]
def norm(a):return float(np.linalg.norm(a))
cases={}
def test(k,a,b,fn,lim):
    errors=[norm(fn(f)) for f in range(a,b)]
    cases[k]=dict(start=a,end=b,distances=errors,worstFrame=a+int(np.argmax(errors)),max=max(errors),limit=lim)
    print(k,round(max(errors),4),cases[k]['worstFrame'],flush=True)
for f in range(p.N):
    pf.blocking(p,f)
    assert p.positions(f,p.rows_at(f))[2].shape==(3,)
    assert p.cut[f]['start']<=f<p.cut[f]['end']
    assert set(p.cut[f]['visible'])<=set(p.drawlist(f,p.lenses[f]))
    if f<116:continue
    for w in set(p.cut[f]['visible']):
        feet=p.footprints(w,f,p.curves[w][f])
        assert feet[:,1].min()>-.003 and np.isfinite(feet).all(),(f,w,feet)
for w in p.cast:
    pf.cast_eyes(w)
    assert np.isfinite(p.curves[w]).all()
test('lips',47,64,lambda f:p.lip(p.curves['B'][f],'B')-p.lip(p.curves['H'][f],'H'),.001)
test('seat',155,1044,lambda f:p.local(p.curves['D'][f],[0,-.61,0])-p.chair_at(f)-[0,.607,.04],.012)
test('mother',347,772,lambda f:hand('M',f,-1)-hand('Y',f,1),.065)
test('father',786,912,lambda f:hand('M',f,-1)-hand('Q',f,1),.065)
for i,s in enumerate([-1,1]):
    test(['back','knees'][i],1217,1395,lambda f:hand('M',f,s)-p.pads(f,p.rows_at(f),'Q')[i],.091)
    test('lapel'+str(s),40,68,lambda f:hand('B',f,s)-p.local(p.curves['H'][f],[-s*.118,-.192,.134]),.068)
test('plate',1457,p.N,lambda f:p.tier(f,2)[0]-p.dish(f)-[0,.018,0],.001)
test('knee-to-parquet',1438,1634,lambda f:p.floor_knee(p.footprints('M',f,p.curves['M'][f])[1])-[.88,.082,.065],.0001)
def fingertip(f):
    r=p.rows_at(f)
    _,_,W,R,style=p.arm_targets('D',f,r['D'],r)[1]
    assert style=='touch'
    return W+R@p.middle
test('icing',1609,1630,lambda f:fingertip(f)-p.wipe(f,p.rows_at(f))[0],.004)
test('glass',286,323,lambda f:hand('B',f,1)-p.flute(f,p.rows_at(f))-[0,.05,0],.037)
test('sweep',1081,1107,lambda f:hand('D',f,-1)-p.chair_at(f)-[-.041+.248*p.ease(f,1081,1095),.986,-.145],.053)
test('fork',1462,1473,lambda f:hand('B',f,1)-p.fork(f),.046)
test('forearm',1448,1473,lambda f:hand('P',f,-1)-p.dish(f)-[.048,-.022,-.091],.042)
for i,s in enumerate((-1,1)):
    test('newlyweds'+str(s),852,961,lambda f:hand('H',f,s)-p.pads(f,p.rows_at(f),'B')[i],.066)
dump('out/part12/verification/contacts.json',cases)
assert all(v['max']<=v['limit'] for v in cases.values())
assert p.curves['M'][-1,1]<p.curves['M'][-4,1]<p.curves['M'][-16,1]
assert p.curves['D'][-1,2]<p.curves['D'][-44,2]-.5
print('PASS',p.N,'frames',len(p.cast),'actors',len(cases),'constraints')
