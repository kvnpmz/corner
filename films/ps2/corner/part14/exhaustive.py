import play as p, preflight as pf, numpy as np,json
from collections import defaultdict
p.setup(180,0);p.data()
pf.clock(p);M=defaultdict(lambda:(0.,0))
def check(k,f,x,limit=None):
    assert np.isfinite(x)
    if limit is not None:assert x<=limit,(k,f,x)
    if x>M[k][0]:M[k]=(float(x),f)
norm=np.linalg.norm
for f in range(p.N):
    r=p.rows_at(f);pf.blocking(p,f)
    for w in p.cut[f]['visible']:
        feet=p.footprints(w,f,r[w]);assert np.min(feet[:,1])>=0
        for s,(S,E,W,D,style) in zip([-1,1],p.targets(w,f,r)):
            check('arm '+w+p.cut[f]['id'],f,norm(S-W),.651)
            if w=='G' and s==-1 and 1669<=f<=1705:check('return pull',f,norm(W+D@[0,.063,.028]-p.secondgrip(f,r['M'])),1e-5)
            if w=='G' and s==-1 and f==855:check('tent',f,norm(W+D@p.fingertip(s)-p.card(f)-[.066,.106,.004]),.005)
            if w=='M' and s==-1 and f>=1718:check('fork',f,norm(W+D@[0,.063,.028]-p.utensil(f,r[w])[1]),1e-5)
            if w in 'MG' and f>=488:
                check('backrest-elbow',f,max(0,-E[2]+.062-.129),.005)
                check('knee',f,max(0,feet[0,1]+.518+.082-.697),.001)
            if w=='G' and s==-1 and (1380<=f<=1431 or 1734<=f):
                check('brace above table',f,max(0,.749+.036-W[1]),1e-6)
                check('resting fingertips',f,max(0,.749-(W+D@[0,.125,.043])[1]),1e-6)
            if w=='M' and s==1 and 1567<=f<1588:check('second point',f,norm(W+D@p.fingertip(s)-[.182,1.079,.324]),1e-5)
            if w=='M' and s==1 and 1139<=f<=1328:check('lapel',f,norm(W+D@[0,.063,.028]-p.slidegrip(f,r['G'])),1e-5)
            if w=='G' and s==1 and (1355<=f<=1427 or 1720<=f<=1763):check('hold photo',f,norm(W+D@[0,.063,.028]-p.pinch(f,r['G'],1 if f<1500 else 2)),1e-5)
            if w=='T' and f in [986,1599]:
                P,Q=p.coronet(f,r['M' if f==986 else 'G'],'M' if f==986 else 'G')
                check('gold',f,norm(W+D@[0,.063,.028]-P-Q@[s*.13,.052,-.012]),1e-5)
    if f>=1750:
        P,R=p.photograph(f,r['G'],2)
        tr=p.rot(*r['G'][3:6]).T
        for side in (-1,1):
            x,y,z=tr@(P+R@[side*.087,-.092,.002]-r['G'][:3])
            assert abs(x-.121)<.094 and -.369<y and z<.140
            if f>=1763:assert y<-.315
    if 197<=f<266:
        for w in 'MG':
            L,R=p.footprints(w,f,r[w])
            assert L[0]>R[0] and min(L[1],R[1])<.0001
    for w,g in [('M',986),('G',1599)]:
        if f>=g:
            P,Q=p.coronet(f,r[w],w)
            check('crown seat',f,norm(P-p.face(r[w],[0,.098,0])),1e-5)
    if 441<=f<=475:check('transfer',f,norm(p.piece(f)-p.tongs(f)[0]),1e-6)
    if 18<=f<=48:
        W=list(p.targets('M',f,r))[1][2]
        check('dodge',f,max(0,p.face(r['G'],[0,.161,0])[1]+.068-W[1]),.001)
    if f in p.shutters:check('cheek',f,norm(r['M'][:3]-r['G'][:3]),.215)
p.dump('out/part14/verification/reach.json',M)
print('maximum reach',sorted(M.items(),key=lambda x:-x[1][0])[:8])
print('PASS all frames',p.N)

from scipy.io import wavfile
hz,x=wavfile.read("audio/part14/foley.wav")
assert hz==48000
def level(f):return float(np.max(abs(x[f*1600:(f+1)*1600])))
anchors={}
for f in [272,279,913,920,1577,1584,986,1599,*p.shutters,1757]:
    target=level(f)
    assert target>.045,(f,target)
    if f<930:
        def gap(t):
            return p.tongs(t)[2] if t<488 else p.clicker(t,p.rows_at(t)['H'])[2]
        assert min(range(f-2,f+3),key=gap)==f
    anchors[f]=dict(sample=f*1600,peak=round(target,5))
p.dump("out/part14/verification/anchors.json",anchors)
