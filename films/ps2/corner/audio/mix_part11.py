"""Seduction. An acoustic waltz for struck and plucked strings, with a processional bell."""
from readings import voices
from sound import *
from foley import effects
p=json.load(open("part11/performance.json"))
edit=json.load(open("part11/shots.json"))
n=edit['frames']
a={s['id']:s['start']/30 for s in edit['shots']}
folder=Path('audio/part11')
count=n*spf
vo=np.zeros((count,2))
act={w:np.zeros((n,4)) for w in voices}
for e in p:
    k,w=e['id'],e['speaker']
    x=speech(wav(e['path']))
    assert len(x)==e['samples']
    shape=shapes(x)
    private=k in ('christmas','sidepieces','his')
    shape[:,0]=np.minimum(1,shape[:,0]*(.93 if private else 1.08))
    act[w][e['start']:e['end']]=shape
    gain=dict(seduction=2.76,lunch=-1.35,sharing=-.66,why=-.84,christmas=-1.69,sidepieces=-.55,his=-.91).get(k,0)
    add(vo,x,e['start']/30,-17.55+gain,dict(G=-.042,X=.055,M=-.105,S=.158)[w],.0025)
dump('part11/articulation.json',{k:v.round(6).tolist() for k,v in act.items()})
music=np.zeros_like(vo)
room=wavfile.read('part11/reference/garden.wav')[1]
atmos=np.zeros_like(vo)
t={e['id']:e['start'] for e in p}
end={e['id']:e['end'] for e in p}
start=(end['seduction']+64)*spf
if count-start>len(room):
    # Join two beds from the same garden across a one-second equal-power fade.
    a0=len(room)-rate
    phase=np.linspace(0,np.pi/2,rate)[:,None]
    room=np.concatenate([room[:a0],room[a0:]*np.cos(phase)+room[2*rate:3*rate]*np.sin(phase),room[3*rate:]])
atmos[start:]=room[:count-start]*.82
atmos[start:start+9600]*=np.linspace(0,1,9600)[:,None]

def note(at,key,db,pan,style=0,length=1.6):
    if at>=n/30:return
    t=np.arange(round(rate*length))/rate
    f=440*2**((key-69)/12)
    tau=(.49,.32,.89)[style]
    env=np.exp(-t/tau)*(-np.expm1(-t/.003))
    sound=np.zeros_like(t)
    for i,mag in enumerate([(1,.41,.26,.12,.086,.038), (1,.23,.13,.066), (1,.51,.38,.16,.081,.05)][style],1):
        h=i*np.sqrt(1+.00022*i*i) if style!=2 else (1,2.01,2.71,4.1,5.32,6.52)[i-1]
        sound+=mag*np.cos(2*pi*h*f*t+.44*i)*np.exp(-.79*t*i)
    x=sound*env*(.81+.19*np.cos(t*5))
    add(music,x,at,db,pan,.005)
    if at+.09<n/30:add(music,x,at+.086,db-16,-pan,.003)
from math import pi
# Inverted F major, minor sixth, Bb, suspension over C. 
chords=[(41,57,60,65),(45,57,60,64),(38,57,62,65),(36,55,60,64),
        (34,53,58,62),(33,53,57,60),(31,53,58,62),(36,52,55,62)]
def bar(t,beat,chord,level,melody=()):
    root,*upper=chord
    note(t,root,level,-.23,1,1.12)
    for j in [1,2]:
        for i,k in enumerate(upper):
            note(t+beat*j+.019*(i if j==1 else 2-i),k,level-7.5-(j-1)*2,.1+i*.12,0,1.28)
    for off,key in melody:note(t+beat*off,key,level-2,-.18,0,1.84)

# Let the accompaniment run out as Marv leans in. Only the garden hears his advice.
for i in range(12):
    bar(a['reveal']+.34+1.86*i,.62,chords[(5+i)%8],-38.2,
        {1:[(.5,67)],3:[(.5,69),(2,67)],6:[(1,65)],7:[(1,69),(2,70)],10:[(.5,64)]}.get(i,[]))
# Two tentative plucks on the retreat, then the cadence as the hands part.
for i,key in enumerate((55,62)):
    note(a['withdraw']+.32+i*.29,key,-39,-.13,1)
for i in range(3):
    bar(a['weight']+.34+1.79*i,1.79/3,chords[(5+i)%8],-38.3,[(1,67)] if i==2 else [])
note(a['rest']+.18,65,-40,.18,2,2.4)
for i,key in enumerate((41,57,60,65,69)):note(a['rest']+.72+.099*i,key,-34-1.25*i,-.19+.078*i,0,3.2)
music[-11040:]*=np.linspace(1,.32,11040)[:,None]
stems=dict(dialogue=vo.astype('f'),atmos=atmos.astype('f'),foley=effects(count,t,end),music=music.astype('f'))
master(folder,stems,1.5)
