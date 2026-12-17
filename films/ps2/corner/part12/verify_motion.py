"""Measure blocking in camera space and the shared points in each actor's local space."""
import play as p,numpy as np
from sound import dump
def project(P,cam):
    pos,aim,angle=cam
    z=p.unit(aim-pos);x=p.unit(np.cross(z,[0,1,0]));y=p.unit(np.cross(x,z))
    d=P-pos
    return np.array([.5,.5])+np.array([d@x*16/9,-d@y])*.5/((d@z)*np.tan(np.radians(angle/2)))
def checks():
    for s in p.shots:
        fs=range(s['start'],s['end'])
        print(s['id'], ''.join('%s %d%% '%(w,100*np.mean([np.all(np.abs(project(p.eye(p.curves[w][f]),p.lenses[f])-.5)<.51) for f in fs])) for w in s['visible']))
    for f in [51,151,358,377,519,606,707,799,812,1010,1177,1227,1291,1395,1420,1441,1465,1617,1750]:
        rows=p.rows_at(f)
        print(f,[(w,np.round(rows[w][:3],2).tolist(),np.round(project(p.eye(rows[w]),p.lenses[f]),2).tolist()) for w in p.cut[f]['visible']])
if __name__=='__main__':
    p.setup(180,0);p.data();checks()
