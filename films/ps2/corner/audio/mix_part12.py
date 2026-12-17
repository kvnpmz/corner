"""A four-on-the-floor bolero, a cut to tango and a missed step."""
from readings import voices
from sound import *
from foley import effects
events=json.load(open("part12/performance.json"))
edit=json.load(open("part12/shots.json"))
n=edit['frames'];count=n*spf
folder=Path('audio/part12')
t={e['id']:e['start']/30 for e in events}
end={e['id']:e['endSample']/rate for e in events}
a={s['id']:s['start']/30 for s in edit['shots']}
atmos=np.zeros((count,2),'f')
solo={w:np.zeros_like(atmos) for w in 'MGDYQ'}
act={w:np.zeros((n,4)) for w in solo}
duck=np.zeros(count)
dad=np.zeros(count)
for e in events:
    k,w=e['id'],e['speaker']
    x=speech(wav(e['path']))
    assert len(x)==e['samples']
    shape=shapes(x)
    shape[:,0]=np.minimum(1,shape[:,0]*1.09)
    act[w][e['start']:e['end']]=shape
    gain=dict(kiss=-.21,car=-.65,toast=.65,son=.27,called=-.7,cake=.4).get(k,0)
    if w=='Q':
        # Leave space for the five answers. Keep 'son' intimate.
        dad[e['startSample']:e['endSample']]=1
        gain=dict(driving=1.6,wish=1.55,knees=1.7,son=1.3,quote=1.3)[k]
    if k=='quote':
        # Isolate the pronoun, preserving the original consonants.
        x*=1+.34*np.exp(-((np.arange(len(x))/rate-2.78)/.19)**4)
    if k in ('toast','sit'):
        x+=.095*np.r_[np.zeros(2021),x[:-2021]]
    add(solo[w],x,t[k],-17.35+gain,dict(G=-.09,M=-.03,D=.086,Q=.016,Y=.04)[w],.0012)
    duck[e['startSample']:e['endSample']]=1
dump('part12/articulation.json',{k:v.round(6).tolist() for k,v in act.items()})
for k,v in solo.items():wavfile.write(folder/(k+'.wav'),rate,v)
vo=sum(solo.values())
music=np.zeros_like(vo)
room=wavfile.read('part12/reference/garden.wav')[1]
guard=99200
atmos[guard:]=np.resize(room,(count-guard,2))*.93
atmos[guard:guard+4800]*=np.linspace(0,1,4800)[:,None]
rng=np.random.default_rng(12804)
def hit(at,d,db,pan,kind,pitch=0):
    if at>=n/30 or at<guard/rate:return
    u=np.arange(round(d*rate))/rate
    f=440*2**((pitch-69)/12);q=2*np.pi*f*u
    if kind=='kick':x=np.sin(2*np.pi*(56*u+2.7*(1-np.exp(-43*u))))*np.exp(-15*u)
    elif kind=='clap':x=filt(rng.normal(size=len(u)),[900,6300])*np.exp(-24*u)*(1+.67*np.cos(448*u))
    elif kind=='hat':x=filt(rng.normal(size=len(u)),[6100,11800])*np.exp(-38*u)
    elif kind=='bass':x=(np.sin(q)+.41*np.sin(2*q)+.17*np.sin(3*q))*np.exp(-4*u)
    elif kind=='brass':x=(np.sin(q)+.37*np.sin(2*q)+.23*np.sin(3*q)+.12*np.sin(4*q))*np.minimum(1,u*65)*np.exp(-6*u)
    else:x=(np.sin(q)+.52*np.sin(2.003*q)+.24*np.sin(3.008*q))*np.exp(-10*u)
    add(music,x,at,db,pan,.003)
for i in range(112):
    at=4+.5*i
    root,third,fifth,seventh=[(38,53,57,60),(43,55,59,65),(36,52,55,59),(41,52,57,60),(35,50,53,57),(40,56,59,62),(33,52,57,60),(45,55,60,64)][(i//4)%8]
    tango=a['switch']<=at<a['lane']
    sparse=t['son']-.17<at<end['called']+.12
    hit(at,.37,-29 if not sparse else -43,0,'kick')
    if not sparse:
        hit(at,.42,-27,-.06,'bass',root+(7 if i%4==2 else 0))
        hit(at+.25,.13,-38,.33,'hat')
        if i%2:hit(at,.2,-33,-.26,'clap')
        if i%4!=3 or tango:
            for j,key in enumerate([third,fifth,seventh]):
                hit(at+(.003 if tango else .247)+.012*j,.152 if tango else .31,-34,-.21+.19*j,'brass' if tango else 'keys',key)
        if i%4==3:
            for j,key in enumerate([fifth+12,third+12,seventh]):
                hit(at+j*.135,.163,-33,.25,'brass',key)
    else:hit(at,.49,-39,-.06,'bass',root)
duck=np.interp(np.arange(count),np.arange(0,count,480),gaussian_filter1d(duck[::480],7))
dad=np.interp(np.arange(count),np.arange(0,count,480),gaussian_filter1d(dad[::480],5))
music*=((1-.48*duck)*(1-.39*dad))[:,None]
atmos*=(1-.23*dad)[:,None]
fx=effects(count,t,end,a,guard)
fx*=((1-.28*duck)*(1-.23*dad))[:,None]
master(folder,dict(dialogue=vo,atmos=atmos,foley=fx,music=music),-.23)
