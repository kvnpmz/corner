"""Sunday service. The tongs set the tempo."""
from readings import voices
from sound import *
from foley import effects
events=json.load(open("part14/performance.json"))
edit=json.load(open("part14/shots.json"))
n=edit['frames'];count=n*spf
folder=Path('audio/part14')
t={e['id']:e['start']/30 for e in events}
end={e['id']:e['endSample']/rate for e in events}
a={s['id']:s['start']/30 for s in edit['shots']}
atmos=np.zeros((count,2),'f')
solo={w:np.zeros_like(atmos) for w in 'MGH'}
act={w:np.zeros((n,4)) for w in solo}
duck=np.zeros(count)

for e in events:
    k,w=e['id'],e['speaker']
    x=speech(wav(e['path']))
    assert len(x)==e['samples']
    shape=shapes(x)
    shape[:,0]=np.minimum(1,shape[:,0]*1.09)
    act[w][e['start']:e['end']]=shape
    gain=dict(duck=.88,christ=-.5,hang=-.6,seconds=-.75,squeeze=1.1,heard=-1.4,policy=-.55,happy=-1.25).get(k,0)
    add(solo[w],x,t[k],-17.25+gain,dict(M=-.045,G=.052,H=.018)[w],.0012)
    duck[e['startSample']:e['endSample']]=1
dump('part14/articulation.json',{k:v.round(6).tolist() for k,v in act.items()})
# A breathy double chuckle from the open vowel of his own "yeah".
rng=np.random.default_rng(314)
origin=next(e['startSample'] for e in events if e['id']=='seconds')
vowel=solo['M'][origin+4800:origin+15360,0].copy()
for when,span,level in [(685,8770,-24),(692,6250,-28)]:
    u=np.arange(span)/span
    airflow=filt(rng.normal(size=span),[600,3700])
    phase=np.minimum(len(vowel)-1,np.cumsum(1.37-.31*u))
    ha=np.interp(phase,np.arange(len(vowel)),vowel)*np.sin(np.pi*u)**1.7
    ha+=airflow*.27*np.exp(-10*(u-.28)**2)
    add(solo['M'],ha,when/30,level,-.045,.019)
for k,v in solo.items():wavfile.write(folder/(k+'.wav'),rate,v)
vo=sum(solo.values())
music=np.zeros_like(vo)
guard=99200
rng=np.random.default_rng(137)
clock=np.arange(count)/rate
for j in range(2):
    x=rng.normal(size=count)
    air=norm(filt(x,[180,1400]),-48)+norm(filt(x,[38,232]),-46)
    air+=norm(filt(x,[1200,4100]),-54)
    atmos[:,j]=air*np.interp(clock,[guard/rate,2.35,a['snap'],a['snap']+.21,a['heard']-.35,a['heard'],a['feed'],a['feed']+.22],[0,1,1,1.7,1.5,.36,.4,1.3])
# A cheap electric piano and walking bass over the house speakers.
for i,at in enumerate(np.arange(a['snap']+.1,a['family'],.57)):
    u=np.arange(30400)/rate
    note=[43,50,47,45,40,47,50,51,45,52,48,47,38,45,48,42][i%16]
    q=2*np.pi*440*2**((note-69)/12)*u
    add(music,(np.sin(q)+.42*np.sin(2*q)+.2*np.sin(3*q))*np.exp(-5*u),at,-36,-.06)
    if i%4==1:
        for j,z in enumerate(([59,62,66],[59,62,67],[60,64,67],[60,64,66])[(i//4)%4]):
            q=2*np.pi*440*2**((z-69)/12)*u
            add(music,np.sin(q+.55*np.sin(2.001*q)*np.exp(-8*u))*np.exp(-6*u),at+.21+.02*j,-43,.18)
duck=np.interp(np.arange(count),np.arange(0,count,480),gaussian_filter1d(duck[::480],6))
music*=(1-.44*duck)[:,None]
music*=np.interp(clock,[t['son']-.3,t['son']+.3,end['son']+.12,end['son']+.41],[1,.15,.15,1])[:,None]
fx=effects(count,t,end,a,guard)
fx*=(1-.51*duck)[:,None]
master(folder,dict(dialogue=vo,atmos=atmos,foley=fx,music=music),0)
