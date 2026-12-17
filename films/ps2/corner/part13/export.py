from play import *
from snapshot import export
from pathlib import Path
setup(180,0);data()
d=Path('media/cast_part13')
counts={}
for w,f in dict(G=1367,M=1367,Y=553,Q=1703,I=1488,C=1488,R=1488,F=1496,W=1409,K=261,V=261,S=261).items():
    b=Batch()
    person(b,w,f)
    counts[w]=export(b,w,d)
dump(d/'triangles.json',counts)
d=Path('media/part13')
extras={}
for k,f in [('bed',17),('peel',979),('tuck',1386),('thirds',1457),('fold',1480),('glasses',1608),('fork',805)]:
    b=Batch()
    if k=='glasses':glasses(b,*specs(f,rows_at(f)))
    elif k=='fork':props(b,f,rows_at(f),'Y')
    else:bed(b,f)
    extras[k]=export(b,k,d)
dump(d/'triangles.json',extras)
