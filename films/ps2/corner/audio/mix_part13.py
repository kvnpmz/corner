"""After-hours. A muted bass waits for two hands to find each other."""
from readings import voices
from sound import *
from foley import effects
events=json.load(open("part13/performance.json"))
edit=json.load(open("part13/shots.json"))
n=edit['frames'];count=n*spf
folder=Path('audio/part13')
t={e['id']:e['start']/30 for e in events}
end={e['id']:e['endSample']/rate for e in events}
a={s['id']:s['start']/30 for s in edit['shots']}
atmos=np.zeros((count,2),'f')
solo={w:np.zeros_like(atmos) for w in 'MGYQ'}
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
    gain=dict(gus=2.4,hair=-3,spin=-.65,off=1,know=-1.6,mom=-1.25,inside=-1.35,call=1.35,specs=1,twice=1,once=1.35).get(k,0)
    if k=='once': x*=1+.25*np.clip((np.arange(len(x))/rate-.49)/.14,0,1)
    add(solo[w],x,t[k],-17.25+gain,dict(M=.022,G=-.055,Q=-.015,Y=.035)[w],.0012)
    duck[e['startSample']:e['endSample']]=1
dump('part13/articulation.json',{k:v.round(6).tolist() for k,v in act.items()})
for k,v in solo.items():wavfile.write(folder/(k+'.wav'),rate,v)
vo=sum(solo.values())
music=np.zeros_like(vo)
guard=99200
rng=np.random.default_rng(137)
clock=np.arange(count)/rate
for j in range(2):
    x=rng.normal(size=count)
    air=norm(filt(x,[180,1400]),-48)+norm(filt(x,[38,232]),-46)
    motor=.0027*np.sin(2*np.pi*61*clock+.83*np.sin(clock*3))*(1-np.clip((clock-a['brake'])*2,0,1))
    atmos[:,j]=(air+motor)*np.interp(clock,[guard/rate,2.57,a['round']-.1,a['round']+.1,end['twice']-.15,end['twice'],t['once'],t['once']+.15],[0,.6,.6,1.45,1,0,0,1])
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
drop=a['cheer']-.29
beat=21/30
for i in range(16):
    at=drop-(16-i)*beat
    root=[38,38,41,45,36,36,43,45,38,38,41,45,36,36,43,37][i]
    hit(at,.59,-26,-.035,'bass',root)
    if i%2==0:hit(at+.52,.17,-32,.04,'bass',root+12)
    hit(at,.27,-30,0,'kick')
    hit(at+.35,.2,-39,.4,'hat')
    if i%2:
        hit(at,.23,-35,-.28,'clap')
        for j,key in enumerate([53,60,64] if i%4==1 else [55,61,64]):
            hit(at+.012*j,.38,-38,-.23+.16*j,'keys',key)
duck=np.interp(np.arange(count),np.arange(0,count,480),gaussian_filter1d(duck[::480],6))
music*=(1-.44*duck)[:,None]
fx=effects(count,t,end,a,guard)
fx*=(1-.37*duck)[:,None]
master(folder,dict(dialogue=vo,atmos=atmos,foley=fx,music=music),0)
