"""trim TTS lines: windowed-RMS lead/tail trim, internal pauses capped at 0.15 s; measures f0."""
import json,subprocess,numpy as np
SR=48000; W=int(.01*SR); GATE=-55; MINGAP=0.35; PAUSE=0.15
L=json.load(open('audio/vo/part2/lines.json'))
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).copy()
def f0(y):
    n=int(.04*SR); lo,hi=SR//260,SR//65; out=[]
    for i in range(0,len(y)-n,n//2):
        s=y[i:i+n]-y[i:i+n].mean()
        if np.sqrt((s*s).mean())<10**(-30/20): continue
        d=np.array([((s[:-t]-s[t:])**2).sum() for t in range(1,hi+1)])
        c=d*np.arange(1,hi+1)/np.maximum(np.cumsum(d),1e-9)
        t=lo+np.argmin(c[lo-1:hi])
        if c[t-1]<0.25: out.append(SR/t)
    return float(np.median(out)) if out else 0
for l in L:
    x=load(l['file']+'.raw.wav'); x[:int(.02*SR)]=0
    n=len(x)//W; rms=20*np.log10(np.sqrt((x[:n*W].reshape(n,W)**2).mean(1))+1e-9); on=rms>GATE
    i=np.where(on)[0]; on[i[0]:i[-1]+1]|=False
    segs=[];s=None
    for k in range(i[0],i[-1]+2):
        v=k<=i[-1] and on[k]
        if v and s is None: s=k
        if not v and s is not None: segs.append([s,k]); s=None
    merged=[segs[0]]
    for a,b in segs[1:]:
        if (a-merged[-1][1])*W/SR<MINGAP: merged[-1][1]=b
        else: merged.append([a,b])
    total=sum((min(len(x),b*W+int(.04*SR))-max(0,a*W-int(.05*SR))) for a,b in merged)/SR
    room=l['dur_s']-0.2; pause=PAUSE
    if total+PAUSE*(len(merged)-1)>room: pause=0.08
    gap=np.zeros(int(pause*SR),np.float32); parts=[]
    for j,(a,b) in enumerate(merged):
        seg=x[max(0,a*W-int(.05*SR)):min(len(x),b*W+int(.04*SR))].copy()
        f=int(.008*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        if j: parts.append(gap)
        parts.append(seg)
    y=np.concatenate(parts); l['tempo']=1.0
    if len(y)/SR>room:
        l['tempo']=round(len(y)/SR/room,3)
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-af','atempo=%.4f'%l['tempo'],'-f','f32le','-'],input=y.tobytes(),capture_output=True,check=True).stdout,np.float32).copy()
    l['pause_s']=pause
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','pcm_s24le',l['file']],input=y.astype(np.float32).tobytes(),check=True)
    l['raw_s']=round(len(x)/SR,3); l['lead_trimmed_s']=round(max(0,merged[0][0]*W/SR-.05),3)
    l['pauses_shortened']=len(merged)-1; l['speech_s']=round(len(y)/SR,3); l['f0_hz']=round(f0(y),1)
    print(l['shot'],l['speaker'],'%.2f/%.1f'%(l['speech_s'],l['dur_s']),'gaps',l['pauses_shortened'],'pause',pause,'tempo',l['tempo'],'f0',l['f0_hz'],l['text'])
json.dump(L,open('audio/vo/part2/lines.json','w'),indent=1)
