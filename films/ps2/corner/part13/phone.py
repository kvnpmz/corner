from pathlib import Path
import json, sys, numpy as np, cv2, subprocess as sp
from PIL import Image,ImageDraw
from hashlib import sha256
folder=Path('out/part13')
early='early' in sys.argv
file=folder/('early/workprint.mp4' if early else 'candidate.mp4')
out=file.parent/('comparisons')
shots=json.load(open('part13/shots.json'))['shots']
n=shots[-1]['end']
keys=['alarm','brass','round','tip','breakfast','brake','elastic','peel','discovery','nest','thirds','reach','return','check']
g=[{s['id']:s for s in shots}[k] for k in keys]
keep=sorted(set([f for s in shots for f in [s['start'],s['end']-1,(s['start']+s['end'])//2]]+[int(i) for s in g for i in np.linspace(s['start'],s['end']-1,6)]))
clips={};m=[];old=None
with sp.Popen(['ffmpeg','-loglevel','error','-xerror','-i',file,'-vf','scale=180:320','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)as proc:
 for f in range(n):
    data=proc.stdout.read(180*320*3)
    if f in keep:clips[f]=Image.frombytes('RGB',(180,320),data)
    a=np.frombuffer(data,np.uint8).reshape(320,180,3)
    gray=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    if old is not None:
        flow=cv2.calcOpticalFlowFarneback(old,gray,None,.5,3,15,2,5,1.1,0)
        m.append([f,round(float(cv2.absdiff(gray,old).mean()),3),round(float(np.percentile(np.linalg.norm(flow,axis=-1),95)),3)])
    old=gray
 assert proc.stdout.read()==b'' and proc.wait()==0
def page(name,ls,cols,w=135):
 h=w*16//9
 im=Image.new('RGB',(w*cols,h*((len(ls)+cols-1)//cols)))
 for i,f in enumerate(ls):
    pic=clips[f].resize((w,h));ImageDraw.Draw(pic).text((2,2),str(f),fill='white',stroke_width=2,stroke_fill='black')
    im.paste(pic,(w*(i%cols),h*(i//cols)))
 im.save(out/(name+'.jpg'),quality=95)
for i in range(2):page('cuts'+str(i),[f for s in shots[i*16:(i+1)*16] for f in [s['start'],(s['start']+s['end'])//2,s['end']-1]],9,117)
for i in range(2):page('phone'+str(i),[int(f) for s in g[i*7:(i+1)*7]for f in np.linspace(s['start'],s['end']-1,6)],6)
print('Peak movement',sorted([v for v in m if v[0] not in [s['start'] for s in shots]],key=lambda v:-v[2])[:5])
(out/'motion.json').write_text(json.dumps(dict(sha256=sha256(file.read_bytes()).hexdigest(),frames=n,delta_flow=m)))
