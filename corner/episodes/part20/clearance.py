"""Non-coplanar triangle contacts on the actual costumed meshes, in world metres."""
from itertools import combinations
import numpy as np
import play, staging, blocking as b, life, city
from model import Mesh, ry


def triangles(mesh):
    if hasattr(mesh,'values'):
        mesh=np.vstack(list(mesh.values()))
    return mesh[:,:3].astype(float).reshape(-1,3,3)


def pierces(a,b):
    """Möller–Trumbore test of each of A's three finite edges against B's face."""
    e1=b[:,1]-b[:,0]
    e2=b[:,2]-b[:,0]
    v=np.roll(a,-1,axis=1)-a
    h=np.cross(v,e2[:,None])
    det=(e1[:,None]*h).sum(2)
    delta=a-b[:,0,None]
    q=np.cross(delta,e1[:,None])
    valid=abs(det)>1.e-13
    den=np.where(valid,det,1.)
    u=(delta*h).sum(2)/den
    w=(v*q).sum(2)/den
    t=(q*e2[:,None]).sum(2)/den
    return np.any(valid&(u>=0)&(w>=0)&(u+w<=1)&(t>0)&(t<1))


def separate(a,b,f,label):
    """Prune disjoint bounds before doing the exact edge tests in both directions."""
    def near(x,y):
        return x[((x.max(1)>=y.min((0,1)))&(x.min(1)<=y.max((0,1)))).all(1)]
    a,b=triangles(a),triangles(b)
    a=near(a,b)
    if not a.size:return
    b=near(b,a)
    if not b.size:return
    lo,hi=b.min(1).T,b.max(1).T
    low,high=a.min(1).T[:,:,None],a.max(1).T[:,:,None]
    pairs=(low[0]<=hi[0])&(high[0]>=lo[0])
    for axis in (2,1):
        pairs&=(low[axis]<=hi[axis])&(high[axis]>=lo[axis])
    i,j=np.where(pairs)
    if len(i):
        assert not (pierces(a[i],b[j]) or pierces(b[j],a[i])),(label,f)


def raised(mesh,height):
    # Shadows and the ground are not solid obstacles.
    t=np.vstack(list(mesh.values())).reshape(-1,3,12)
    return t[t[:,:,1].max(1)>height].reshape(-1,12)


def cast():
    def outfit(k,f):
        return play.person(k,f)[1].pack()
    for f in [0,59,*range(64,80),345,364,403,453,*range(1004,1034),1191,1360,*range(1361,1387)]:
        hands=outfit('M',f)['flesh']
        separate(*np.split(hands,2),f,'fingertips')
        m=Mesh()
        staging.phone(m,f,*b.screen(f))
        separate(hands,m.pack(),f,'Marv phone')
    for f in [*range(1375,1384),*range(1406,1420),*range(1450,1511),1544,1714]:
        marv=outfit('M',f)
        separate(marv['Mweave'],marv['flesh'],f,'hands and thighs')
        if 1406<=f<1461:
            right=np.split(marv['flesh'],2)[1]
            wrist=play.pose('M',f)['P']['wrist.R']
            r=np.linalg.norm(right[:,:3]-wrist,axis=1)
            tips=right.reshape(-1,3,12)[r.reshape(-1,3).min(1)>.064].reshape(-1,12)
            separate(tips,marv['Mfront'],f,'tuxedo opening')
            separate(tips,marv['cloth'],f,'jacket lining')
            a,u,v=triangles(marv['Mfront']).transpose(1,0,2)
            assert (np.linalg.norm(np.cross(u-a,v-a),axis=1)>0).all(),('seam',f)
    for f in (110,150,220,250):
        separate(outfit('G',f)['Gfront'],staging.auto(f)['mesh'],f,'sleeve and sill')
    for f in (330,476,659,790):
        p,m=play.person('G',f)
        gus=m.pack()
        separate(gus,staging.auto(f)['mesh'],f,'lean against wing')
        for side,hand in zip('LR',np.split(gus['flesh'],2)):
            # Attached cuffs meet their own wrists. Check the exposed fingers.
            r=np.linalg.norm(hand[:,:3]-p['P']['wrist.'+side],axis=1)
            fingers=hand.reshape(-1,3,12)[r.reshape(-1,3).min(1)>.064]
            separate(fingers.reshape(-1,12),gus['Gfront'],f,'folded arms')
    road=Mesh()
    city.road(road)
    road=raised(road.pack(),.04)
    for f in range(805,819):
        separate(staging.auto(f)['mesh'],road,f,'gantry post')
    for f in (880,916,1125,1375,1599,1646,1714):
        gus=outfit('G',f)
        separate(gus['Gweave'],road,f,'trousers and rail')
        separate(gus['elm'],outfit('M',f)['elm'],f,'boots')
    for f in [880,*range(1565,1646),1714]:
        p,m=play.person('G',f)
        gus=m.pack()
        case=Mesh()
        staging.phone(case,f,*b.reply(p,f),False)
        separate(gus,case.pack(),f,'case, grip, pocket and chin')
        separate(gus['Ghead'],gus['flesh'],f,'draw past chin')


def street():
    ground=Mesh()
    city.market(ground)
    street=raised(ground.pack(),.04)
    for f in range(326):
        crowd=list(life.routes(f))
        camera=play.lenses[f][0][[0,2]]
        for i,x,z,_ in crowd:
            assert np.linalg.norm(camera-[x,z])>.45,('walker near lens',f,i)
        for (i,x,z,_),(j,u,v,_) in combinations(crowd,2):
            assert abs(x-u)>.59 or abs(z-v)>1.,('walkers',f,i,j)
        if 64<=f<91 or 303<=f<326:
            marv=play.person('M',f)[1].pack()
            for i,x,z,angle in crowd:
                if abs(z)>.95 or abs(x)>1.1:continue
                m=Mesh()
                life.walker(m,i,f,x,0,z,angle)
                pedestrian=raised(m.pack(),.01)
                separate(pedestrian,marv,f,'walker and bags')
                separate(pedestrian,street,f,'kerb furniture')
    car=staging.auto(91)['mesh']
    for f in range(81,123):
        bicycle=Mesh()
        city.rider(bicycle,f)
        separate(bicycle.pack(),car,f,'handlebars and open door')
        _,_,x,z,_=list(city.junction(f))[1]
        tram=Mesh()
        life.place(tram,life.vehicle('tram',1),[x,-.15,z])
        separate(bicycle.pack(),tram.pack(),f,'rider and tram')
    for f in range(278,307):
        vehicles=[]
        for k,i,x,z,a in city.junction(f):
            m=Mesh()
            life.place(m,life.vehicle(k,i),[x,-.15,z],ry(a))
            vehicles.append(raised(m.pack(),-.1))
        separate(vehicles[0],street,f,'van turn and signal')
        for one,two in combinations(vehicles,2):
            separate(one,two,f,'junction traffic')
    print('PASS mesh clearances • case and fingers, jacket, draw, boots, wing, rail, post, bags and junction')
