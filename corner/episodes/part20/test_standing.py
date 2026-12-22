"""Exhaustive contact, inventory and shot tests using the render poses and lenses."""
import numpy as np
from scipy.spatial import cKDTree
import look,play,staging,business,blocking as b,screening,city,life,craft
from model import Mesh
from scipy.io import wavfile

def crowd():
    # Flat ID pass over the same geometry with depth writes. Count only visible pixels.
    import moderngl as gl
    ctx=gl.create_standalone_context(backend='egl')
    ctx.enable(gl.DEPTH_TEST)
    fb=ctx.simple_framebuffer((360,640),components=1)
    fb.use()
    shader=ctx.program(vertex_shader="""#version 330
    uniform mat4 vp; in vec3 p; in float label;out float id;
    void main(){id=label/255.;gl_Position=vp*vec4(p,1);}""",fragment_shader="""#version 330
    in float id; out float color;void main(){color=id;}""")
    def block(mesh):
        return np.vstack([np.c_[v[:,:3],np.maximum(0,-v[:,11]-80)] for v in mesh.values()]).astype('f')
    def draw(data):
        buf=ctx.buffer(data)
        vao=ctx.vertex_array(shader,[(buf,'3f 1f','p','label')]);vao.render()
        vao.release();buf.release()
    market=Mesh();city.market(market)
    fixed=np.vstack([block(market.pack()),block(staging.auto(64)['mesh'])])
    counts=[]
    for f in [*range(64,91),*range(303,326)]:
        fb.clear()
        shader['vp'].write(look.view(*play.lenses[f],9/16)[0].T.astype('f').tobytes())
        draw(fixed)
        for layer in play.prepare(f):draw(block(layer['mesh']))
        pixels=np.frombuffer(fb.read(components=1),np.uint8)
        visible=np.flatnonzero(np.bincount(pixels)>14)
        counts.append(len(visible[visible>0]))
    print('crowd minimum',min(counts),counts.index(min(counts)))
    assert min(counts)>=6,counts

def run():
    play.data();play.make_cast();craft.check(play)
    assert play.N in range(1500,1801)
    for t in (64,303,326,880):
        assert all(np.array_equal(x,y) for x,y in zip(play.lenses[64],play.lenses[t]))
    limits=[(0,805),(880,play.N)]
    err=0
    for a,z in limits:
        for f in range(a,z):
            p=play.pose('M',f)
            for s,d in business.SIDES:
                foot=p['P']['foot.'+d]
                assert np.linalg.norm(foot-b.ry(4)@[s*.435,.092,.057])<1e-5,(f,d,foot)
                if f<1361 or (d=='R' and f<=b.THROW):
                    x,R=b.screen(f)
                    err=max(err,np.linalg.norm((business.pad(p,d)-x)@R-business.thumb(f,s)))
            if f in (32,432,912):assert screening.landmarks('M',f,p)['ray'][1]>.52
            if f in (0,59,78,333,377,452,949,1208):
                assert screening.sightline(screening.landmarks('M',f,p),b.screen(f)[0])<5
    print('pad error',err)
    assert err<.001
    for s,d in business.SIDES:
        for a,z in [(64,303),(929,1016)]:
            assert max(b.tapping(f,s) for f in range(a,z))>.99
    for f in range(0,326):
        p=play.pose('G',f)
        assert np.linalg.norm(p['P']['lowerarm01.R']-b.coupe(f)[0]-[-.822,1.069,-.169])<.003
    for f in range(805,842):
        assert b.moving(f) and b.owner(f)==('stowed','pocket')
        for k in 'MG':
            p=play.person(k,f)[0]; assert 'strap' in p
            x=(p['origin']-b.coupe(f)[0])@b.coupe(f)[1]
            assert abs(x[0]-(.37 if k=='M' else -.37))<1e-5
    for f in (340,525,673,776,918,1126,1621):
        p,m=play.person('G',f)
        v=np.vstack(list(m.pack().values()))[:,:3]
        if f<805:
            car=np.vstack(list(staging.auto(f)['mesh'].values()))
            wing=car[(car[:,11]==40)&(car[:,1]>.59)&(car[:,2]>-1.6),:3]
            gap=cKDTree(wing).query(v[(v[:,1]>.59)&(v[:,1]<1.03)])[0].min()
            print('wing',f,gap);assert gap<.05
            assert p['P']['wrist.R'][1]<p['P']['wrist.L'][1] and p['c']['bx']<0
        else:
            seat=v[(abs(v[:,0]-b.RAIL[0])<.123)&(abs(v[:,2]-b.RAIL[2])<.17)&(v[:,1]>.57)]
            assert abs(seat[:,1].min()-.715)<.046
    for f in [*range(1123,1138),*range(1565,1586),*range(1612,1623)]:
        g=play.pose('G',f)
        target=g['P']['wrist.L']+[0,.047,0] if f<1400 else b.reply(g,f)[0]
        for k in ('MG' if 1565<=f<1586 else 'G'):
            error=screening.sightline(screening.landmarks(k,f,play.pose(k,f)),target)
            assert error<5,(k,f,error)
    for f in range(1586,play.N):
        p=play.pose('G',f);x,R=b.reply(p,f)
        grip=np.mean([business.pad(p,'R',n) for n in (1,2,3)],0)
        assert np.linalg.norm(x-grip)<.043
        if f==1586:assert np.allclose(b.pocket(p),x)
        if f>=1644:assert x[0]<.5 and x[1]>1.21
    x,R=b.screen(b.LAND)
    assert np.allclose(x,b.BANK) and R[1,2]<-.999 and np.linalg.norm(x)>2.4
    for f in range(1418,1420):
        p=play.pose('M',f);grip=np.mean([business.pad(p,'R',n) for n in (1,2,3)],0)
        assert (grip-p['S'])[2]<.105 and grip[0]>.05
    for f in range(1420,1432):
        m,d=b.ray(f)
        assert d[1]<-.25 and d[0]<-.73 and m[0]<-1
        if f==b.FLASH:assert np.linalg.norm(m+d*((x[1]-m[1])/d[1])-x)<.001
        # Slabs on the other side of x=0 have at least the required metre.
        assert min(b.coupe(f)[0][0]-1.16,b.RAIL[0]-.85,*[q[2]-1.32 for q in city.traffic(f)])>0
        lens=play.lenses[f][0]
        assert np.linalg.norm(np.cross(lens-m,d))>1
    for f in range(1418,1436):
        actual=any(t.startswith('marv_pistol/') for l in play.prepare(f) for t in l['mesh'])
        assert actual==(play.cut[f]['id']=='barrel')
    assert [b.owner(f)[0] for f in [b.FLASH-1,b.FLASH]]==['gravel','shards']
    for k,target,frames,limit in craft.SIGHTS:
        for f in frames:
            face=screening.landmarks(k,f,play.pose(k,f))
            point=screening.landmarks(target,f,play.pose(target,f))['centre'] if isinstance(target,str) else target
            angle=screening.sightline(face,point)
            assert angle<limit,(k,f,angle)
    for i in range(58):
        for s in (-1,1):
            for f in range(325):
                u,h,_,v=life.step(i,f,s);w,g,*_=life.step(i,f+1,s)
                if h==g==0:assert abs(w-u+v)<1.e-6
    planted={}
    for f in range(326):
        for i,x,z,angle in life.routes(f):
            scale=.935+.034*(i%5)
            for s in (-1,1):
                dz,h,*_=life.step(i,f,s)
                key=i,s
                if h>0:
                    planted.pop(key,None)
                    continue
                dx=life.shoe_offset(i,f,s,z)
                sole=np.array([x,0,z])+scale*(b.ry(angle)@[s*.091+dx,0,dz])
                if key in planted and planted[key][0]==f-1:
                    assert np.linalg.norm(sole-planted[key][1])<1.e-6,(i,f)
                planted[key]=f,sole
    # Both sides of the actual cut to and from the moving car.
    for f in range(b.ARRIVE,b.SHOES):
        assert not any(k.startswith('letter') for l in play.prepare(f) for k in l['mesh'])
    for f in range(b.SHOES,880):
        feet=[play.pose('M',f)['P']['foot.'+side][1] for side in 'LR']
        assert min(feet)<.093
    for f in range(1644,play.N):
        p=play.pose('G',f)
        x,R=b.reply(p,f)
        assert (play.lenses[f][0]-x)@R[:,2]>0
    crowd()
    import clearance
    clearance.cast()
    clearance.street()
    print('PASS 20 • locked feet and thumb targets, seats, wing, pocket, both phones, gaze and ray')
if __name__=='__main__':run()
