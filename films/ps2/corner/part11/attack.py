"""Measure the AAC boundary at both ends of the first word. Times are per-channel sample indexes."""
from pathlib import Path
import numpy as np,subprocess as sp, json,hashlib
from scipy.io import wavfile
from PIL import Image,ImageDraw,ImageFont
v=Path('out/part11/verification')
p=v.parent/'candidate.mp4'
aac=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-vn','-t','3.65','-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
rate,mix=wavfile.read('audio/part11/mix.wav')
pcm=mix[:len(aac)]/2147483648
e=json.load(open('part11/performance.json'))[0]
assert e['startSample']==0 and rate==48000
start=e['endSample']
im=Image.new('RGB',(1500,740),'#182938')
d=ImageDraw.Draw(im)
def text(at,value,size=20):
 d.text(at,value,font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans.ttf',size),fill='#ffd2aa')
text((14,8),'SEDUCTION!    /    PCM and decoded AAC, same vertical scale within each pair',26)
res={}
for j,(name,x) in enumerate([('PCM',pcm),('AAC',aac)]):
    L=np.max(abs(x),axis=1)
    end=int(np.nonzero(L[:96000]>1.e-6)[0][-1])+1
    nxt=int(np.nonzero(L[96000:]>1.e-6)[0][0])+96000
    f=lambda q:int(np.argmax(L>q))
    res[name]=dict(first=L[0].item(),maximum=float(L[:96000].max()),over_minus60=f(.001),over_minus40=f(.01),over_minus20=f(.1),sample_of_max=int(np.argmax(L[:96000])),end_below_minus120=end,next_above_minus120=nxt,quiet_samples=nxt-end,boundary_6000=float(max(L[93000:99000])))
    assert nxt>96000 and end-start<2304 and res[name]['maximum']<.88
    res[name]['reveal_sample']=144000
    res[name]['reveal_guard']=nxt-144000
    assert nxt>=144000 and nxt-end>=96000 and not np.any(L[start+2304:144000])
    res[name]['silent_to_boundary']=float(max(L[start+2304:96000]))
    res[name]['guard_to_minus120_samples']=nxt-96000
    assert (L[start+2304:96000]==0).all() and nxt>=96000+1600
    for k,(a,b,scale,label) in enumerate([(0,7200,1,'Attack    /    first 150 ms'),(start-4000,start+4000,1,'Tail    /    last 4,000 + next 4,000   (1×)'),(141900,154500,8,'Other stems enter    /    141,900 – 154,499   (8×)')]):
        y=131+j*83+k*226
        if not j:text((13,y-78),label)
        text((32,y-17),name)
        d.line((140,y,1480,y),fill='#697789')
        for i,col in enumerate(np.array_split(x[a:b],1340)):
            c=col[:,0]
            d.line((140+i,y-38*min(1,c.max()*scale),140+i,y-38*max(-1,c.min()*scale)),fill=('#afd1ff','#92e0d1')[j])
        if k:
            bar=140+1340*((start if k==1 else 144000)-a)/(b-a)
            d.line((bar,y-39,bar,y+39),fill='#f79970',width=2)
res['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(v/'attack.json').write_text(json.dumps(res,indent=2))
im.save(v/'attack.png')
print(res)
