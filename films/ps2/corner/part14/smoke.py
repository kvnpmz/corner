import play as p,preflight as pf
p.setup(180,0);p.data()
for k in p.cast:
    pf.cast_eyes(k)
    if k=='D':continue
    b=p.Batch()
    p.person(b,k,968 if k not in 'MGHT' else dict(M=517,G=1176,H=1081,T=986)[k])
    count=sum(sum(len(f) for f in fs)//3 for v,fs,n in b.parts.values())
    print(k,count)
    assert count<10000 and count>2000 and all(p.np.isfinite(p.np.concatenate(v)).all() for v,fs,n in b.parts.values())
pf.clock(p)
print('PASS rig, roster, eyes, clock')
