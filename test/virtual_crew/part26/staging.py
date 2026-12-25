"""Company Time. Work from the painted series figures and the live coupe."""
from pathlib import Path
import numpy as np
from model import A, X, Y, Z, O, Mesh, rx, ry, rz, mix
from ensemble import hands, men, tux, perform
import pink_coupe as car
from pink_coupe import fittings
import business
import look
import play
import cases as c
from cases import at, e, bump, TILT
import blocking as b
import rue
import street_life

palette=men
ROOT=Path(__file__).parent

def fit(k,man):
    man.design.update(crown=None,tie=None,ring=False)
    man.design['band']=dict(man.design['band'],colour='262231' if k=='M' else 'f3ecde')
    from ensemble import suit
    man.design['cuffs']=suit.cuffs('20202c' if k=='M' else 'f8eee2')

def pose(k,f):
    row=dict(zip(play.columns,play.row(k,f)))
    if f>=b.DRIVER:
        p=fittings.ride(f,driver=k=='M',pos=A([0,0,b.travel(f)]),
                       channels={name:row[name] for name in
                       ('bx','by','yaw','pitch','roll','smile','brow','blink','gazeX','gazeY','jaw','fric','wide','round')})
        if k=='M' and f>=b.PLATE:
            p['arch']=.91*(e(f,1465,1482)-e(f,1504,1525))
        return p
    return business.pose(k,f)

def details(k,m,p):
    if p['frame']>=b.DRIVER:
        fittings.belt(m,p,1 if k=='M' else -1,pos=[0,0,b.travel(p['frame'])])
    if k=='M':
        tux.earpiece(m,p)
        a=p['H']+p['R']['head']@[-.09,-.027,-.008]
        d=p['S']+p['C']@[-.124,-.006,-.032]
        pts=[]
        for t in np.linspace(0,1,66):
            pts.append(mix(a,d,t)+p['R']['head']@[-.006*np.sin(t*65),0,.006*np.cos(t*65)])
        m.tube(pts,.0026,'bca98b','metal',5,spec=44)

def clothes(k,p,m):
    pack=m.pack()
    # The macro camera is just above his wrists. Photograph the hands and sleeves
    # separately so the camera can occupy his eyeline.
    if play.cut[p['frame']]['id'] in ('spin','miss','last','lift','seat'):
        v=pack[k+'front'].reshape(-1,3,12)
        sleeve=v[v[:,:,11].min(1)>17.2]
        if play.cut[p['frame']]['id'] in ('spin','miss','last'):
            # Stay on the lock side of the elbows in the extreme close shots.
            mid=sleeve[:,:,:3].mean(1)
            mask=np.zeros(len(mid),bool)
            for side in ('L',):
                w=p['P']['wrist.'+side]
                d=p['P']['lowerarm01.'+side]-w
                param=(mid-w)@d/(d@d)
                on_axis=w+param[:,None]*d
                mask |= (np.linalg.norm(mid-on_axis,axis=1)<.092)&(param<1.12)&(param>-.22)
            sleeve=sleeve[mask]
            pack['cloth']=min(m.batches['cloth'][-2:],key=lambda v:v[:,0].mean()).copy()
            if play.cut[p['frame']]['id']!='miss':
                pack['flesh']=min(m.batches['flesh'],key=lambda v:v[:,0].mean()).copy()
        pack={'flesh':pack['flesh'],'cloth':pack['cloth'][pack['cloth'][:,11]==8],
              k+'front':sleeve.reshape(-1,12)}
    for v in pack.values():
        tags=v[:,11]
        tags[(tags>=0)&(tags<10)]+=20
    v=pack.pop(k+'front')
    local=(v[:,:3]-p['S'])@p['C']
    v[:,6:8]=local[:,:2]/[.296,.148]+[.5,1.41]
    v[:,8]=np.where(v[:,11]<17.2,local[:,2]-.074,-.08)
    v[:,9]=local[:,1]
    v[:,11]=-23
    pack['jersey'+k]=v
    return pack

def foot_traffic(m,f):
    # Separate the shopping bags from the faster walker's arm as he passes
    # just beyond the flower stand. Keep each planted foot on the pavement.
    if f<617:
        street_life.walker(m,0,f,[3.21,.0105,-1.88],0,period=39,
                           sideways=lambda t:.93*e(t,337,416)-.38*e(t,518,578))
        if f>=53:
            street_life.walker(m,2,f-170,[3.115,.0105,-.28],0,period=35)
    if f<173:
        street_life.walker(m,17,f,[4.165,.0105,-1.30],180,period=32)
    elif f>=1216:
        # The teal coat comes back the other way as the lid comes down.
        street_life.walker(m,17,f-1216,[4.085,.0105,-2.135],0,period=33)

def prepare(f,batch_type=Mesh):
    layers=[]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=clothes(k,p,m),bind=play.cast[k].bind,
               uniforms=dict(cabin=2,artist='MG'.index(k),anchor=tuple(p['S']),speech=float(p['talk']))))
    if f<b.DRIVER:
        m=batch_type()
        c.luggage(m,f)
        foot_traffic(m,f)
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    if f>=b.PLATE:
        m=batch_type()
        street_life.walker(m,2,f-b.AWAY,[3.05,.01,17.4],180,period=34)
        street_life.walker(m,4,f-b.AWAY,[2.65,.01,19.6],180,period=36)
        street_life.walker(m,6,f-b.AWAY,[-4.14,.01,13.8],0,period=29)
        street_life.walker(m,1,f-b.AWAY,[2.86,.01,47.8],180,period=31)
        street_life.walker(m,3,f-b.AWAY,[3.52,.01,48.2],180,period=34)
        street_life.walker(m,5,f-b.AWAY,[-4.59,.01,33.4],0,period=33)
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    return layers

class RoadLook(look.Look):
    """Exposure for the wheel insert. Integrate light before the series finish."""
    accumulating=False
    def open_shutter(self,count):
        # Linear light in a separate floating point buffer. The tyre and
        # street share a shutter, so the road also blurs under the contact.
        if not hasattr(self,'exposure'):
            ctx=self.ctx
            acc=ctx.texture((self.w,self.h),4,dtype='f4')
            self.exposure=ctx.framebuffer([acc])
            self.plate=ctx.buffer(reserve=self.w*self.h*4)
            self.integrate=ctx.program(vertex_shader=look.PLANE,fragment_shader="""#version 330
                uniform sampler2D sampleLight;
                uniform float weight;
                out vec4 ray;
                void main(){ray=weight*texelFetch(sampleLight,ivec2(gl_FragCoord.xy),0);}
            """)
            self.integrate['sampleLight']=2
            self.integrator=ctx.vertex_array(self.integrate,[])
        self.exposure.clear()
        self.integrate['weight']=1./count
        self.accumulating=count

    def finish(self):
        if self.accumulating:
            gl=look.gl
            self.exposure.use()
            self.lit.use(2)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=gl.ONE,gl.ONE
            self.integrator.render(vertices=3)
            self.ctx.disable(gl.BLEND)
            self.accumulating-=1
            if self.accumulating:
                return
            self.ctx.copy_framebuffer(self.out,self.exposure)
        super().finish()

def stage(width,samples):
    global scope, town, moving, coupe, seat, second
    shader='\n'.join(q.read_text() for q in [car.HERE/'coupe.glsl',car.HERE/'actors.glsl',ROOT/'street.glsl'])
    scope=RoadLook(width,samples=samples,samplers=car.SAMPLERS,episode=shader,once=samples==4)
    car.upload(scope)
    men.upload(scope)
    c.ink(scope)
    rue.textures(scope)
    street_life.upload(scope)
    def static(m):
        return dict(draws=scope.upload(m.pack()),uniforms=dict(cabin=0,coupeTransmission=0.))
    town=static(rue.set_mesh())
    moving=static(rue.set_mesh(drive=True))
    coupe=static(car.make())
    seat=static(car.make(glass=False))
    m=Mesh()
    c.luggage(m,42,True)
    second=static(m)
    return scope

def draw(f,layers,*,readback=None):
    z=b.travel(f)
    scene=[moving if f>=b.PLATE else town]
    if f<b.DRIVER:
        scene.append(coupe)
        if f<20:
            m=Mesh()
            c.luggage(m,f,True)
            scene.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
        else:
            scene.append(second)
    elif f<b.PLATE:
        scene.append(seat)
    elif b.GEAR<=f<b.GRIN:
        # Eleven positions across a 300-degree shutter. Render the centre
        # last, using the compiled lens and the movie pipeline's readback.
        scope.open_shutter(11)
        for j in (-5,-4,-3,-2,-1,1,2,3,4,5):
            moment=f+j*5/66.
            track=b.travel(moment)
            body=car.layers(car.Controls(travel=track),cast='',pos=[0,0,track])
            scope.render(scene+body+layers,b.camera(moment,play.cut[f]),
                         dict(distanceZ=track,brake=0.,casesOn=0.),
                         clear=(.86,.761,.686),readback=scope.plate)
        scene.extend(car.layers(car.Controls(travel=z),cast='',pos=[0,0,z]))
    elif b.GRIN<=f<b.WIDE:
        scene.extend(car.layers(car.Controls(travel=z),cast='',pos=[0,0,z],glass=False))
    elif z>0:
        scene.extend(car.layers(car.Controls(travel=z),cast='',pos=[0,0,z]))
    else:
        scene.append(coupe)
    common=dict(distanceZ=float(z),brake=1.-e(f,b.AWAY,b.AWAY+4),casesOn=e(f,6,27) if f<b.DRIVER else 0.)
    return scope.render(scene+layers,play.lenses[f],common,clear=(.86,.761,.686),readback=readback)
