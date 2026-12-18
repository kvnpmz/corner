"""Measure the alternatives before locking the voices."""
from readings import *
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import correlate
def inspect(e,i):
    x=sound.wav(e['path'])
    clip=V/(str(i)+'-'+e['id']+'.wav')
    write(clip,48000,(np.pad(x,(9600,9600))*32000).astype('<i2'))
    pitch=[]
    for j in range(0,len(x)-2400,480):
        y=x[j:j+2400]
        if np.std(y)<.025:continue
        z=correlate(y,y)[2399:]
        lag=145+z[145:650].argmax()
        if z[lag]>.38*z[0]:pitch.append(48000/lag)
    return dict(path=str(clip),frames=e['end'],db=round(float(20*np.log10(x.std())),1),pitch=np.round(np.percentile(pitch or [0],[10,50,90])).tolist())
opts=json.loads((V/'options.json').read_text())
reviews=[[inspect(e,i) for i,e in enumerate(row)] for row in zip(*opts)]
flat=sum(reviews,[])
for r,txt in zip(flat,sound.hear(*(v["path"] for v in flat))): r["heard"]=txt
sound.dump(V/"takes.json",reviews)
for (w,k,t),pair in zip(LINES,reviews):print(k,*[(r['frames'],r['db'],r['pitch'],r['heard']) for r in pair])
