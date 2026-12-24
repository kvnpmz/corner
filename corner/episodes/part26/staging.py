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
        target=at(f,[.08,.174,0],other)
        tip=hands.touching(side,target,[.1,-1,.62*s],TILT@A([-1,.29,0]),-Y,'flat','palm')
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
                         tap([-.118,.22-.058*land,.051]),[-.05,.23,0]))
    if 140<f<541:
        weight=e(f,142,188)-e(f,470,488)
        trail=sum(bump(f,t-5,t,t+4) for t in c.TICKS)-bump(f,c.BACK-6,c.BACK,c.BACK+5)
        roll=hands.touching('L',at(f,[-.03,.068-.019*trail,.192]),[-1.,.55,-.9],
                            [.87,-.39,-.66],[0,-1,-.2],'two','index')
        l=hands.blend(l,(weight,roll,[-.06,.128,0]))
        flick=c.catch(f,1) if f<461 else 0
        nose=A([.153,.113,.163])+rx(-flick)@[0,-.071,.012]
        t=hands.touching('R',at(f,nose),[.96,-.28,.54],[-.35,.22,-1],[-1,.05,0],'two','index')
        r=hands.blend(r,(e(f,410,430)-e(f,445,466),t,[.11,.045,.05]))
    if f>=538:
        angle=rx(-c.lid(f))
        pos=A([0,.093,-.15])+angle@[-.17,.026,.297]
        lift=hands.touching('L',at(f,pos),g, [.4,.12,-1.], [.95,-.28,.18],'hold','pinch')
        l=hands.blend(l,(e(f,540,574)-e(f,615,656),lift,[-.063,.153,0]))
        grab=hands.spec(at(f,c.vial(f)+[-.052,.062,.080]),[-.75,-.18,.71],TILT@A([.04,-.08,-1]),-Y,'hold')
        l=hands.blend(l,(e(f,978,999)-e(f,1118,1132),grab,[-.066,.136,0]))
        shut=hands.touching('R',at(f,A([0,.093,-.15])+angle@[.158,.076,.264]),[.99,-.12,.51],
                           TILT@angle@A([-.46,0.,-1.]),TILT@angle@(-Y),'flat','palm')
        r=hands.blend(r,(e(f,1095,1136),shut,[.14,.16,0]))
    return hands.repose(p,{'L':l,'R':r})

def pose(k,f):
    row=dict(zip(play.columns,play.row(k,f)))
    if f>=b.DRIVER:
        return fittings.ride(f,driver=k=='M',channels={name:row[name] for name in
                       ('bx','yaw','pitch','blink','gazeX','gazeY','jaw','fric','wide','round')})
    p=hands.body(row,f)
    return (marv if k=='M' else gus)(p,f)

def details(k,m,p):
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

def prepare(f,batch_type=Mesh):
    layers=[]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=clothes(k,p,m),bind=play.cast[k].bind,
               uniforms=dict(cabin=2,artist='MG'.index(k),anchor=tuple(p['S']),speech=float(p['talk']))))
    if f<b.DRIVER:
        m=batch_type()
        c.luggage(m,f)
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    return layers

def stage(width,samples):
    global scope, town, coupe, seat, second
    shader='\n'.join(q.read_text() for q in [car.HERE/'coupe.glsl',car.HERE/'actors.glsl',ROOT/'street.glsl'])
    scope=look.Look(width,samples=samples,samplers=car.SAMPLERS,episode=shader,once=samples==4)
    car.upload(scope)
    men.upload(scope)
    c.ink(scope)
    rue.textures(scope)
    def static(m):
        return dict(draws=scope.upload(m.pack()),uniforms=dict(cabin=0,coupeTransmission=0.))
    town=static(rue.set_mesh())
    coupe=static(car.make())
    seat=static(car.make(glass=False))
    m=Mesh()
    c.luggage(m,42,True)
    second=static(m)
    return scope

def draw(f,layers,*,readback=None):
    z=b.travel(f)
    scene=[town]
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
    elif z>0:
        scene.extend(car.layers(car.Controls(travel=z),cast='',pos=[0,0,z]))
    else:
        scene.append(coupe)
    common=dict(distanceZ=float(z),brake=1.-e(f,b.AWAY-2,b.AWAY+1),casesOn=e(f,6,27) if f<b.DRIVER else 0.)
    return scope.render(scene+layers,play.lenses[f],common,clear=(.86,.761,.686),readback=readback)
