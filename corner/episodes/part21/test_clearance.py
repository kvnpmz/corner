"""Check moving mesh surfaces in world coordinates, including edges between skinned vertices."""
import numpy as np
from model import Mesh
import play, stalls

def tris(g):
    return np.concatenate(g)[:,:3].reshape(-1,3,3).astype(float)

def hits(a,b):
    """Cull disjoint bounds, then test edges against opposing triangles both ways.
    Strict crossings only. Touching and coplanar surfaces are allowed.
    """
    if not len(a) or not len(b):return 0
    for j in range(2):
        a=a[((a.max(1)>=b.min((0,1)))&(a.min(1)<=b.max((0,1)))).all(1)]
        if not len(a):return 0
        a,b=b,a
    hi=b.max(1);lo=b.min(1)
    mask=np.ones([len(a),len(b)],bool)
    for x,y,r,s in zip(a.min(1).T,a.max(1).T,lo.T,hi.T):
        mask&=(x[:,None]<=s)&(y[:,None]>=r)
    i,j=np.where(mask)
    if not len(i):return 0
    def pierce(t,k):
        u,v,w=t.transpose(1,0,2)
        normal=np.cross(v-u,w-u)
        d=np.einsum('ij,ikj->ik',normal,k-u[:,None])
        far=np.roll(d,1,axis=1)
        rows,cols=np.where(d*far<0)
        if not len(rows):return 0
        start=k[rows,cols]
        p=start+(k[rows,cols-1]-start)*(d[rows,cols]/(d-far)[rows,cols])[:,None]
        e=t[rows]-p[:,None]
        side=np.cross(e,np.roll(e,1,axis=1))
        return np.count_nonzero((np.einsum('ij,ikj->ik',normal[rows],side)<0).all(1))
    return pierce(a[i],b[j])+pierce(b[j],a[i])

def check(play,f,k):
    p,mesh=play.person(k,f)
    g=mesh.batches
    def clear(name,a,b):
        assert len(a) and len(b) and not hits(a,b),(name,f)
    left=tris(g['flesh'][:1])
    right=tris(g['flesh'][1:2])
    if k=='F':
        # Two stocking tubes between the sleeves, followed by the skirt and hem.
        cloth=g['cloth']
        skirt=tris(cloth[-1:]+g['rib'][-1:])
        clear('stockings',tris(cloth[3:6:2]),skirt)
        clear('guest hands',tris(g['flesh']),skirt)
    elif k=='B':
        clear('handle',right,tris(g['metal']))
        clear('case',tris(g['Bweave']),tris(g['elm'][2:]+g['metal']+g['cloth'][-2:]))
        soles=tris(g['elm'][:2]).reshape(-1,3)
        assert (soles[:,1]>=np.where(soles[:,0]>1.249,.0855,0)-1e-5).all(),('curb',f)
    elif k=='G':
        clear('cup',left,tris(g['rib'][1:4]+g['metal'][3:7]))
    else:
        c=p['c']
        legs,face,suit=[tris(g[name]) for name in ('Mweave','head','Mfront')]
        tool=Mesh()
        stalls.applicator(tool,c)
        wand=tris(list(tool.pack().values()))
        paper=Mesh()
        stalls.paper(paper,c['clock'])
        sheet=tris(list(paper.pack().values()))
        clear('fingers',left,wand)
        clear('lowering',legs,wand)
        clear('sleeve',wand,suit)
        clear('nose',right,face)
        clear('knees',legs,tris(g['flesh']))
        clear('paper and face',sheet,face)
        clear('paper and hand',sheet,right)
        clear('paper and coat',sheet,suit)
        if play.cut[f]['camera']=='foot':
            case=Mesh()
            with case.at(stalls.case_origin(c['clock'])):stalls.luggage(case)
            clear('clip and foot',wand,tris(list(case.pack().values())))

def run():
    barrier=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
    spike=np.array([[[.2,.2,-1],[.2,.2,1],[.5,.6,1]]])
    assert hits(barrier,spike) and not hits(barrier,spike+2)
    play.data()
    play.make_cast(reuse_maps=True)
    for k in 'FBGM':
        frames=[f for f,s in enumerate(play.cut) if k in s['visible'] and
                (k!='B' or s['set']=='street') and (k!='G' or s['id']=='monitor')]
        for f in frames:check(play,f,k)
        print('PASS',k,len(frames),'mesh frames',flush=True)

if __name__=='__main__':run()
