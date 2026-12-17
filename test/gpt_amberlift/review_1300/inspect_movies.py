"""Verify the two complete prints, extract proof frames and check neighboring frame changes."""
from pathlib import Path
import json, subprocess as sp, statistics,hashlib
from PIL import Image
import sys, cv2 as cv,numpy as np
cv.setNumThreads(1)
base=Path('old/out/part12')
out=Path('frames')
out.mkdir(exist_ok=True)
b=json.load(open('old/part12/shots.json'))['shots']
cuts=set(s['start'] for s in b)
frames=set([6,10,49,89,97,1133,214,622,802,851,1671,1401,1292])
for s in b:
    frames.add((s['start']+s['end'])//2)
    for frac in (.3,.7):frames.add(s['start']+int(s['duration']*frac))
def metadata(name,file):
    q=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate','-of','json',str(file)]))['streams']
    print(name,q,flush=True)
    assert q[0]['nb_frames']=='1770' and q[0]['width']==720 and q[0]['height']==1280
    assert q[0]['avg_frame_rate']=='30/1' and all(abs(float(s['duration'])-59)<.001 for s in q)
    h=sp.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
    print(name,'audio',h,'mp4',hashlib.file_digest(file.open('rb'),'sha256').hexdigest(),flush=True)
    return h
def decode(name,file):
    cap=cv.VideoCapture(str(file),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    ds=[]
    idx=0
    thumbnails=[]
    while True:
        ok,img=cap.read()
        if not ok:break
        if idx in frames:cv.imwrite(str(out/f'{name}_{idx}.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,96])
        g=cv.cvtColor(cv.resize(img,(45,80),interpolation=cv.INTER_LINEAR),cv.COLOR_BGR2GRAY)
        thumbnails.append(g)
        idx+=1
    cap.release()
    assert idx==1770,idx
    a=np.stack(thumbnails).astype('f')
    avg=a.mean(axis=(1,2))
    diff=np.abs(np.diff(a,axis=0)).mean(axis=(1,2))
    print(name,'frames',idx,'average luma range',avg.min(),avg.max(),'blackout',np.where(avg<10)[0].tolist()[:8], 'consecutive identical thumbnails',int((diff==0).sum()),flush=True)
    print('largest changes in a shot',[(int(i+1),round(float(diff[i]),1)) for i in np.argsort(-diff) if i+1 not in cuts][:6])
    np.save(out/f'{name}.npy',a.astype('uint8'))
    return diff
paths={'old':base/'review.mp4','new':base/'cedar_pilot.mp4'}
h=[metadata(k,v) for k,v in paths.items()]
assert len(set(h))==1
if len(sys.argv)==1:
    vals=[decode(k,v) for k,v in paths.items()]
    print('correlation of motion intensity',round(float(np.corrcoef(*vals)[0,1]),4))
    print('cuts',len(cuts)-1,'camera changes with matched frame deltas over 10 luma',sum(all(row[i-1]>10 for row in vals) for i in cuts if i>0))
    print('draw geometry')
    geo={}
    for f in Path('pilot').glob('full_geometry_*.json'):
        geo.update(json.loads(f.read_text()))
    a=json.load(open('old/part12/animation.json'))
    assert len(geo)==1770 and all(geo[str(i)][0]==len(a['show'][i]) for i in range(1770))
    print('all 1770 recorded actor counts match')
    print('mean dynamic tris',statistics.mean(g[1] for g in geo.values()))
