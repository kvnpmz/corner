"""Taken? An acoustic waltz for struck and plucked strings, with a processional bell."""
from readings import voices
from sound import *
from foley import effects
p=json.load(open("part10/performance.json"))
edit=json.load(open("part10/shots.json"))
n=edit['frames']
a={s['id']:s['start']/30 for s in edit['shots']}
folder=Path('audio/part10')
count=n*spf
vo=np.zeros((count,2))
act={w:np.zeros((n,4)) for w in voices}
for e in p:
    k,w=e['id'],e['speaker']
    x=speech(wav(e['path']))
    assert len(x)==e['samples']
    # The short, rising question needs a little more consonant energy.
    # Work on the isolated read to keep the garden and the following reply intact.
    if k=='taken':
        presence=sig.butter(2,[1200,5700],btype='bandpass',fs=rate,output='sos')
        x=x+.65*sig.sosfiltfilt(presence,x)
    shape=shapes(x)
    shape[:,0]=np.minimum(1,shape[:,0]*1.18)
    act[w][e['start']:e['end']]=shape
    gain=dict(places=3.45,rehearse=-1.52,hope=-.75,are=-1,save=-.82,taken=2.6,yeah=1.5).get(k,0)
    add(vo,x,e['start']/30,-18+gain,dict(M=-.046,G=.056,T=.07,D=-.05)[w],.0025)
dump('part10/articulation.json',{k:v.round(6).tolist() for k,v in act.items()})
music=np.zeros_like(vo)
room=wavfile.read('part10/reference/garden.wav')[1]
atmos=np.zeros_like(vo)
start=62*spf
atmos[start:]=room[0:count-start]*.82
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
# Inverted F major, minor sixth, Bb, suspension over C. Leave the guest a hole.
chords=[(41,57,60,65),(45,57,60,64),(38,57,62,65),(36,55,60,64),
        (34,53,58,62),(33,53,57,60),(31,53,58,62),(36,52,55,62)]
def bar(t,beat,chord,level,melody=()):
    root,*upper=chord
    note(t,root,level,-.23,1,1.12)
    for j in [1,2]:
        for i,k in enumerate(upper):
            note(t+beat*j+.019*(i if j==1 else 2-i),k,level-7.5-(j-1)*2,.1+i*.12,0,1.28)
    for off,key in melody:note(t+beat*off,key,level-2,-.18,0,1.84)
for i in range(13):
    bar(2.1+i*1.53,.51,chords[i%8],-36 if i<11 else -38, {0:[(0,72),(1.5,69),(2,67)],2:[(.5,65)],4:[(0,70),(1.5,69)],7:[(.5,67),(2,64)],9:[(0,72)]}.get(i,[]))
note(a["denim"]+.22,38,-36,-.24,1)
note(a['rules']+1.87,57,-38,.33,1)
t=a['row']
for i in range(3):bar(t+i*1.38,.46,chords[5+i],-36.5)
t=a['rise']+.28
for j in (0,1,2):note(t+j*.071,[53,60,69][j],-34-j,.11*j,2,3.8)
for i in range(12):
    bar(t+1.86*i,.62,chords[i%8],-34 if i in (0,1,2,7) else -37.5,
        {0:[(.5,72),(1.5,69),(2,67)],1:[(0,69),(2.5,67)],2:[(0,65)],4:[(1,65),(2,70)],6:[(0,67)],7:[(1,64),(1.5,65),(2,67)],8:[(0,69)]}.get(i,[]))
note(a['hope']+2.18,41,-33,-.21,0,3)
for j,k in enumerate([57,60,67,72]):note(a['hope']+2.22+.103*j,k,-36-j*.9,.08*j,0,2.5)
music[-11040:]*=np.linspace(1,.32,11040)[:,None]
stems=dict(dialogue=vo.astype('f'),atmos=atmos.astype('f'),foley=effects(count,a),music=music.astype('f'))
master(folder,stems,1.15)
