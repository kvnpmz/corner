import sys,json,subprocess as sp
sys.path.insert(0,'part5')
from cut import wav,dump
import numpy as np
import scipy.signal as sig
from scipy.ndimage import gaussian_filter1d
from scipy.io.wavfile import write
np.random.seed(5)
S=48000
base='audio/part5/'
P=json.load(open('part5/performance.json'))
B=json.load(open('part5/shots.json'))
N=B['frames']*1600
def T(i):return P[i-1]['start']/30
def norm(x,db):return x*(10**(db/20)/max(1e-6,np.sqrt((x*x).mean())))
def filt(x,f,typ='bandpass'):return sig.sosfilt(sig.butter(2,f,typ,fs=S,output='sos'),x,axis=0)
def add(b,x,t,db,pan=0,fade=.01):
 start=round(t*S);n=min(len(x),len(b)-start)
 x=norm(x[:n],db);u=np.arange(n)
 if x.ndim==1:x=x[:,None]
 b[start:start+n]+=x*np.clip(np.minimum(u,n-1-u)/(S*fade),0,1)[:,None]*[1-pan,1+pan]
def save(n,x):write(base+n+'.wav',S,x.astype('f'))
def bus():return np.zeros((N,2))
vo=bus();room=bus();fx=bus();music=bus()
act={k:np.zeros((N//1600,2)) for k in 'MGD'}
for p in P:
 x=wav(p['take']);assert len(x)==p['samples']
 x=filt(x,80,'highpass')
 x+=.16*filt(x,[1500,4300])
 x=np.tanh(norm(x,-14)*1.55)
 add(vo,x,p['start']/30,-18 if p['id']!=1 else -15,{'G':-.045,'M':.035,'D':.07}[p['speaker']],.004)
 def energy(x):
  a=np.pad(x,(0,(-len(x))%1600)).reshape(-1,1600)
  return np.sqrt((a*a).mean(1))
 e=energy(x)
 a=gaussian_filter1d(np.clip((e/np.percentile(e,90))**.82,0,1),.55)
 hi=energy(filt(x,3200,'highpass'))
 act[p['speaker']][p['start']:p['end']]=np.stack((a,np.clip(hi/(e+.06)*3,0,1)),axis=1)
save('dialogue',vo)
dump('part5/articulation.json',{k:v.round(4).tolist() for k,v in act.items()})
def bed(name,b,st,end,db,eq,skip=0):
 x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(skip),'-i','audio/'+name,'-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
 x=filt(x,eq);n=int((end-st)*S)
 y=np.zeros((n,2));step=len(x)-S
 for a in range(0,n,step):
  u=np.arange(min(n-a,len(x)));y[a:a+len(u)]+=x[:len(u)]*np.minimum(1,np.minimum((u if a else S),len(x)-u)/S)[:,None]**.5
 add(b,y,st,db,fade=.1)
end=N/S;drive=T(14)-.4;brake=T(24)+.41
bed('sfx/street.wav',room,0,end,-40,[160,6800])
bed('sfx/engine.wav',room,0,end,-36,[65,1100])
add(room,filt(np.random.randn(round((brake-drive)*S)),[95,640]),drive,-39,fade=.26)
bed('music/skyline_car_song.mp3',music,drive,T(19)-.07,-35,[310,4400],50)
def tone(t,d,f,g,db,pan=0,kind='sin'):
 u=np.arange(int(d*S))/S
 a=2*np.pi*(u*f+u*u*(g-f)/2/d)
 y=np.sin(a)
 if kind=='horn':y+=.54*np.sin(a*2)+.32*np.sin(a*3)+.2*np.sin(4*a)
 if kind=='bell':y=(y+.39*np.sin(2.61*a)+.26*np.sin(4.1*a))*np.exp(-6*u/d)
 if kind=='skid':y=np.sin(a+2*np.sin(87*u))*.48+filt(np.random.randn(len(u)),[620,4100])
 add(music if kind=='horn' else fx,y,t,db,pan,min(.055,d*.16))
for t in [.53,brake]:
 tone(t,.39,1360,680,-27,.08,'skid');tone(t+.28,.17,131,49,-25)
for t in [1.1,6.1,T(9)-.06,T(9)+.68,drive,T(17)-.06,T(19)-.27,brake+.32]:
 add(fx,filt(np.random.randn(14200),[370,3500]),t,-39,.13,.13)
for t,ratio in [(2.1,.84),(T(8)+1.98,.95),(T(13)+1.94,.82),(T(27)+1.29,1)]:
 tone(t,.13,2060*ratio,2890*ratio,-45,.39);tone(t+.155,.15,2640*ratio,1780*ratio,-46,.39)
for f in (55,110,165):tone(drive,1.3,f,2.2*f,-37)
for k in range(3):tone(T(20)-.41+.057*k,.52,[1320,1980,2640][k],[1320,1980,2640][k],-34,.12,'bell')
for t,d,f in [(0,.18,392),(.19,.32,523.25),(.52,.105,523.25),(.64,.47,523.25)]:
 for ratio in [1,.5,.752]:tone(end-1.14+t,d,f*ratio,f*ratio,-25,0,'horn')
duck=gaussian_filter1d(np.max([v[:,0] for v in act.values()],axis=0),4)
music*=np.repeat(1-.44*duck,1600)[:,None]
for delay,g in [(720,.072),(1180,.052),(2350,.031)]:
 room[delay:]+=vo[:-delay,::-1]*g
save('atmos',room);save('foley',fx);save('music',music)
mix=room+vo+music+fx
save('premix',mix)
sp.run(['ffmpeg','-y','-loglevel','error','-i',base+'premix.wav','-af','volume=0.8dB,alimiter=limit=0.82:attack=4:release=80:level=false:latency=true','-ar','48000','-c:a','pcm_s24le',base+'mix.wav'],check=True)
