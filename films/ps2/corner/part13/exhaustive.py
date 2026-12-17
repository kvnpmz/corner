import play as p,preflight as pf
from play import *
setup(180,0);data()
pf.clock(p)
norm=np.linalg.norm
stats={}
def check(name,f,m,limit):
    if name not in stats or m>stats[name][0]:stats[name]=[float(m),f]
    assert m<=limit,(name,m,f)
for f in range(N):
    pf.blocking(p,f)
    r=rows_at(f)
    for w in drawlist(f,p.lenses[f]):
        for s,(S,E,W,D,style) in zip([-1,1],targets(w,f,r)):
            check('shoulder-wrist '+w,f,norm(S-W),.707)
            if w in 'MG' and (881 if w=='G' else 926)<=f<=1392:
                i=(w=='M')*2+int((w=='M')==(s>0))
                check('pocket '+w+str(s),f,norm(W+D@[0,.111,.024]-corners(f)[i]),.001)
            if s==1 and (w=='G' and 1571<=f<=1609 or w=='Q' and 1606<=f<=1640):
                P,U=specs(f,r)
                check('temple '+w,f,norm(W+D@[-.032,.118,.037]-P-U@[.067 if w=='G' else -.067,.012,0]),.001)
    if 870<=f<1464:
        q=grid(f)
        check('clearance deficit',f,max(0,top-q[:,:,1].min()),.00001)
        check('elastic length',f,sum(norm(np.diff(edge,axis=0),axis=1).sum()for edge in (q[0],q[-1],q[:,0],q[:,-1])),8.)
    if 881<=f<=981:
        for k in (0,-1):
            for j,edge in enumerate([q[k],q[:,k]]):
                h=seam(f,edge,k,j)
                index=([0,2] if k==0 else [1,3]) if j==0 else ([0,1] if k==0 else [2,3])
                check("sewn edge",f,max(norm(h[[0,-1]]-corners(f)[index],axis=1)),.0002)
    if f==0:old=specs(f,r)[0]
    P,U=specs(f,r)
    check('glasses travel',f,norm(P-old),.32)
    old=P
print(stats)
dump('out/part13/verification/contacts.json',stats)
print('PASS',N,'frames')
