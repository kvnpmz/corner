import play as p
from play import *
import hashlib
setup(180,0);data()
def project(q,f):
    pos,aim,fov=p.lenses[f]
    z=unit(pos-aim);x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
    v=q-pos
    return A([.5,.5])+A([v@x/.5625,-v@y])/(-v@z*2*tan(radians(fov*.5)))
out={}
for f,w,target in [(61,'G','M'),(328,'M','G'),(642,'G','M'),(804,'G','M'),(834,'G','tent'),(883,'G','H'),(898,'H','G'),(1165,'M','G'),(1206,'G','M'),(1253,'M','G'),(1323,'G','lens'),(1384,'G','print'),(1453,'M','H'),(1537,'M','G'),(1568,'M','H'),(1698,'M','lens')]:
    r=rows_at(f);e=eye(r[w])
    goal=eye(r[target]) if target in r else card(f) if target=='tent' else photograph(f,r['G'])[0] if target=='print' else p.lenses[f][0]
    v=rot(*r[w][6:9])@rot(-r[w][17],r[w][16])[:,2]
    angle=float(np.rad2deg(np.arccos(np.clip(unit(goal-e)@v,-1,1))))
    out[f]=dict(actor=w,to=target,degrees=round(angle,2),screen=project(e,f).tolist(),target=project(goal,f).tolist() if target!='lens' else None)
for f in [838,842]:
    for x in [-.168,.168]:
        for y in [-.1,.1]:
            q=project(card(f)+rot(-11)@[x,y,0],f);assert np.all((0<q)&(q<1)),q
photo={}
for i,f in enumerate(shutters,1):
    raw=A(Image.open('media/part14/photo%d.png'%i),float)
    enc=A(Image.open('out/part14/detail/%04d.png'%f),float)[244:964]
    err=float(np.abs(raw-enc).mean());assert err<9,err
    photo[f]=err
movie=Path('out/part14/candidate.mp4')
if not movie.exists():movie=Path('out/part14.mp4')
dump('out/part14/verification/sightlines.json',dict(sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),targets=out,print_error=photo))
print('PASS tent, sightline measurements and shutter matches',photo)
