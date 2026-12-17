from play import *
from snapshot import export
from pathlib import Path
setup(180,0);data()
d=Path('media/cast_part14')
counts={}
for w in order:
    if w=='D':continue
    b=Batch()
    person(b,w,dict(G=1323,M=1323,H=1084,T=985).get(w,967))
    counts[w]=export(b,w,d)
dump(d/'triangles.json',counts)
d=Path('media/part14')
extras={}
for k,f in [('door',18),('transfer',460),('gold',986),('pull',1286),('portrait',1392),('pocket',1766)]:
    b=Batch()
    for w in cut[f]['visible']:person(b,w,f)
    props(b,f,rows_at(f),cut[f]['visible'])
    extras[k]=export(b,k,d)
dump(d/'triangles.json',extras)
