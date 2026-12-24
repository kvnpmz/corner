"""Company Time. Work from the painted series figures and the live coupe."""
from pathlib import Path
import numpy as np
from model import A, X, Y, Z, O, Mesh, rx, ry, rz, mix
from ensemble import hands, men, tux, perform
import pink_coupe as car
from pink_coupe import fittings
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

def marv(p,f):
    arms={}
    for side,s in (('L',1),('R',-1)):
        other=s==-1
        let=e(f,44,81) if other else e(f,107,144)
        target=at(f,[.08,.178,0],other)
        tip=hands.touching(side,target,[.1,-1,.62*s],TILT@A([-1,.25,0]),TILT@rx(13*s)@(-Y),'flat','palm')
        arms[side]=hands.blend(tip,(let,hands.hang(p,s),[.035,.16,.02*s]))
    return hands.repose(p,arms)

def gus(p,f):
    l,r=hands.hang(p,1),hands.hang(p,-1)
    g=[-.85,-.2,.8]
    def tap(point,fwd=[.38,-.72,-1]):
        return hands.touching('L',at(f,point),g,TILT@fwd,-Y,'two','index')
    if f<142:
        land=bump(f,24,42,50)+bump(f,50,56,70)
        l=hands.blend(l,(bump(f,8,36,134) if f<36 else 1-e(f,74,134),
                         tap([-.118,.22-.064*land,.051]),[-.05,.23,0]))
    if 140<f<541:
        weight=e(f,142,188)-e(f,470,488)
        trail=sum(bump(f,t-5,t,t+4) for t in c.TICKS)-bump(f,c.BACK-6,c.BACK,c.BACK+5)
        roll=hands.touching('L',at(f,[-.03,.068-.019*trail,.194]),[-1.,.55,-.9],
                            [.87,-.39,-.66],[0,-1,-.2],'two','index')
        l=hands.blend(l,(weight,roll,[-.06,.128,0]))
        flick=c.catch(f,1) if f<461 else 0
        nose=A([.153,.113,.163])+rx(-flick)@[0,-.071,.012]
        t=hands.touching('R',at(f,nose),[.96,-.28,.54],[-.35,.22,-1],[-1,.05,0],'two','index')
        r=hands.blend(r,(e(f,410,430)-e(f,445,466),t,[.11,.045,.05]))
    if f>=538:
        angle=rx(-c.lid(f))
        pos=A([0,.093,-.15])+angle@[-.218,.031,.303]
        lift=hands.touching('L',at(f,pos),g, [.4,.12,-1.], [.95,-.28,.18],'hold','pinch')
        l=hands.blend(l,(e(f,540,574)-e(f,615,656),lift,[-.063,.153,0]))
        grab=hands.spec(at(f,c.vial(f)+[-.047,.079,.057]),[-.75,-.18,.71],TILT@A([.04,-.08,-1]),-Y,'hold')
        l=hands.blend(l,(e(f,1070,1091)-e(f,1210,1224),grab,[-.066,.136,0]))
        shut=hands.touching('R',at(f,A([0,.093,-.15])+angle@[.143,.087,.261]),[1.,.28,.42],
                           TILT@angle@A([-.406,.248,-1.]),TILT@angle@(-Y),'flat','palm')
        r=hands.blend(r,(e(f,1188,1228),shut,[.2,.215,0]))
    return hands.repose(p,{'L':l,'R':r})

def contact(k,f,side,q):
    # The flattened pad of a finger is the contact point, not its last bone.
    if f>=b.DRIVER:
        return
    other=k=='M' and side=='R'
    origin=at(f,O,other)
    h=(q-origin)@TILT
    if k=='M' and f<=(62 if other else 120):
        h[:,1]=np.maximum(.148,h[:,1])
    elif k=='G' and side=='L' and 26<=f<=83:
        h[:,1]=np.maximum(.150,h[:,1])
    elif k=='G' and side=='L' and 545<=f<=651:
        pivot=A([0,.093,-.15])
        R=rx(-c.lid(f))
        lid=(h-pivot)@R
        # Curl over the leather-bound left end of the lid.
        edge=(lid[:,2]>.0)&(lid[:,2]<.305)&(lid[:,1]<.059)&(lid[:,1]>-.015)
        lid[edge,0]=np.minimum(lid[edge,0],-.217)
        h=pivot+lid@R.T
    elif k=='G' and side=='L' and 1072<=f<=1226:
        # Thumb opposes the fingers across the diameter. Lift together.
        thumb,faces=hands.hand_data(side)
        w=e(f,1076,1091)-e(f,1208,1220)
        h[:,2]+=.046*thumb*w
        h[:,1]=np.maximum(.091,h[:,1])
        offset=c.vial(f)
        yz=h[:,1:]-offset[1:]
        h[:,1:]=hands.wrap(yz,faces,.0348)+offset[1:]
    elif k=='G' and side=='R' and 1219<=f<1247:
        R=rx(-c.lid(f))
        pivot=A([0,.093,-.15])
        lid=(h-pivot)@R
        mask=(lid[:,2]<.307)&(lid[:,0]<.22)
        lid[mask,1]=np.maximum(.057,lid[mask,1])
        h=pivot+lid@R.T
    else:
        return
    q[:]=origin+h@TILT.T

def pose(k,f):
    row=dict(zip(play.columns,play.row(k,f)))
    if f>=b.DRIVER:
        p=fittings.ride(f,driver=k=='M',pos=A([0,0,b.travel(f)]),
                       channels={name:row[name] for name in
                       ('bx','by','yaw','pitch','roll','smile','brow','blink','gazeX','gazeY','jaw','fric','wide','round')})
        if k=='M' and f>=b.PLATE:
            p['arch']=.91*(e(f,1465,1482)-e(f,1504,1525))
        return p
    p=hands.body(row,f)
    p['touch']=lambda side,q:contact(k,f,side,q)
    return (marv if k=='M' else gus)(p,f)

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
