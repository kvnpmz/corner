from play import *
import play as p
def project(q,view):
    pos,aim,fov=view
    d=unit(aim-pos);x=unit(np.cross(d,[0,1,0]));y=np.cross(x,d)
    v=A(q)-pos
    z=v@d; h=np.tan(np.radians(fov*.5))
    return np.stack([.5+(v@x)/(z*h*1.125),.5-(v@y)/(z*h*2),z],-1)
if __name__=='__main__':
    setup(180,0);data()
    result={}
    for k,rng in [('nest',range(1323,1404)),('return',range(1575,1644)),('brass',range(150,228)),('fork',range(545,588))]:
        tracks=[]
        for f in rng:
            r=rows_at(f)
            if k=='nest':world=[W+D@[0,.043,0] for w in 'GM' for S,E,W,D,style in targets(w,f,r)]
            if k=='return':world=[specs(f,r)[0]]
            if k=='brass':world=[[x,1.72,z] for x,y,z in poles]
            if k=='fork':
                P,U=fork(f,r["Y"]);world=[P+U@[0,.125,0]]
            tracks.append(project(world,p.lenses[f]))
        q=A(tracks)
        print(k,q[:,:,:2].min((0,1)),q[:,:,:2].max((0,1)))
        if k=='nest' or k=='return':assert np.all((q[:,:,:2]>=0)&(q[:,:,:2]<=1))
        result[k]=q.round(6).tolist()
    print('pole X',A(result['brass'])[::8,:,0])
    dump('out/part13/verification/sightlines.json',result)
