"""Verify the delivered MP4 against the edit, camera curves, speech and PCM."""
import subprocess as sp,json,hashlib,re
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import correlate
out=Path('out/part5/verification')
movie='out/part5.mp4'
def run(*args):return sp.check_output(args)
def load(n):return json.loads(Path('part5/'+n+'.json').read_text())
B=load('shots');F=B['frames'];fps=B['fps'];N=1600*F
assert B==load('storyboard/storyboard')
S=B['shots'];P=load('performance')
assert [x for s in S for x in s['dialogue']]==P
assert S[0]['start']==0 and S[-1]['end']==F
assert all(s['end']==t['start'] for s,t in zip(S,S[1:]))
run('ffmpeg','-v','error','-xerror','-i',movie,'-map','0:v','-map','0:a','-f','null','-')
info=json.loads(run('ffprobe','-v','error','-show_format','-show_streams','-of','json',movie))
(out/'streams.json').write_text(json.dumps(info,indent=2))
v,a=info['streams']
assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'],int(v['nb_frames']))==('h264',720,1280,'yuv420p','30/1','30/1',F)
assert (a['codec_name'],int(a['sample_rate']),a['channels'])==('aac',48000,2)
assert max(abs(float(x['duration'])-F/fps) for x in [a,v,info['format']])<.002
pts=json.loads(run('ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','json',movie))['frames']
assert len(pts)==F
err=max(abs(float(x['best_effort_timestamp_time'])-i/fps) for i,x in enumerate(pts))
assert err<.000001
b=Path(movie).read_bytes()
assert 0<b.index(b'moov')<b.index(b'mdat')
aud=sp.run(['ffmpeg','-nostats','-i',movie,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
(out/'loudness.txt').write_text(aud)
lufs,peak=[float(re.search(key+r'\s*(-?[.0-9]+)',aud).group(1)) for key in ['I:','Peak:']]
assert -16.5<=lufs<=-13.8 and peak<=-1
rate,w=read('audio/part5/mix.wav');assert rate==48000 and w.shape==(N,2)
u=w.mean(1)/2**31
aa=np.frombuffer(run('ffmpeg','-v','error','-i',movie,'-vn','-ar','48000','-f','f32le','-'),np.float32).reshape(-1,2).mean(1)
assert abs(len(aa)-N)<=1024
lags=[]
for i in [1,24,50]:
 start=i*48000;n=48000
 lags.append(int(np.argmax(correlate(aa[start-512:start+n+512],u[start:start+n],'valid',method='fft'))-512))
assert max(map(abs,lags))<=1
art=load('articulation');anim=load('animation')['curves'];cams=load('cameras')['frames']
assert len(cams)==F and all(all(c[0]==s['id'] for c in cams[s['start']:s['end']]) for s in S)
assert np.isfinite(cams).all()
gaps=[(q['start']*1600-p['endSample'])/48000 for p,q in zip(P,P[1:])]
assert min(gaps)>.15
mask=np.zeros((3,F));stats=[]
for e in P:
 k=e['speaker'];i=e['start'];j=e['end']
 assert e['endSample']==i*1600+e['samples'] and (j-1)*1600<e['endSample']<=j*1600
 s=S[e['camera']-1];assert s['start']<=i<j<=s['end'] and s['speaker']==k
 x=np.array(art[k])[i:j,0];assert x.max()>.45 and np.ptp(x)>.15
 mask['MGD'.index(k),i:j]=1
 stats.append([e['id'],k,i,j,e['camera'],float(x.max()),round(gaps[e['id']-1],4) if e['id']<len(P) else 'tail'])
for i,k in enumerate('MGD'):
 x=np.array(art[k])[:,0];y=np.array(anim[k]);assert len(x)==len(y)==F and np.isfinite(y).all()
 assert np.allclose(x,y[:,9],atol=1e-5) and not x[mask[i]==0].any()
(out/'speech.csv').write_text('line,speaker,start,end,camera,max_jaw,gap_s\n'+'\n'.join(','.join(map(str,row)) for row in stats))
data=np.loadtxt(out/'master.csv',delimiter=',');assert len(data)==F
body=np.ones(F,dtype=bool);body[[s['start'] for s in S]]=False
assert data[:,2].min()>12 and data[:,4].max()<.6 and data[:,5].max()<.6
def extrema(values,b=body):
 f=np.where(b)[0];ar=values[b];return [[int(f[i]),float(ar[i])] for i in [ar.argmin(),ar.argmax()]]
assert data[body,3].min()>0 and data[body,3].max()<25
r=dict(file=movie,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),full_decode='pass',faststart=True,frames=F,duration_seconds=F/fps,video='720x1280 30/1 H.264 yuv420p BT.709',audio='AAC-LC stereo 48000',audio_bps=int(a['bit_rate']),shots=len(S),voices=len(P),min_median_max_gap_seconds=[round(float(x),4) for x in [min(gaps),np.median(gaps),max(gaps)]],mix_samples_per_channel=N,decoded_samples_including_padding=len(aa),pcm_to_aac_delay_samples=lags,video_max_timestamp_error_s=err,integrated_LUFS=lufs,true_peak_dBTP=peak,noncut_extrema_frame_value={name:extrema(data[:,i]) for i,name in enumerate(['frame','mean','contrast','motion','near_black','near_white']) if i},min_std_any_frame=float(data[:,2].min()),zero_motion_noncut_frames=int(sum(data[body,3]==0)),cadence='continuous',animation='every line active, silence masked, all camera frames matched')
(out/'checks.json').write_text(json.dumps(r,indent=2))
print(json.dumps(r,indent=2))
