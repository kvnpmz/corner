"""Exact dialog handoffs, expression peaks and quiet frames from the final encode."""
from pathlib import Path
import numpy as np, subprocess as sp
from PIL import Image,ImageDraw,ImageFont
import json
p=Path('out/part5/verification')
perf=json.load(open('part5/performance.json'))
curves=json.load(open('part5/articulation.json'))
frames=[]
for i,e in enumerate(perf):
 a,b=e['start'],e['end']
 x=np.array(curves[e['speaker']])[a:b,0]
 last=perf[i+1]['start'] if i+1<len(perf) else json.load(open('part5/shots.json'))['frames']-1
 frames.append([a,a+int(x.argmax()),b-1,(b+last)//2,last])
data=np.loadtxt(p/'master.csv',delimiter=',')
check=[0,9,30,139,245,248,275,397,661,894,896,1026,1038,1039,1062,1198,1199,1200,1201,1213,1229,1439,1560,len(data)-1]
fs=sorted(set([k for row in frames for k in row]+check))
w,h=288,512
cmd=['ffmpeg','-v','error','-xerror','-i','out/part5.mp4','-vf',f'scale={w}:{h}','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
proc=sp.Popen(cmd,stdout=sp.PIPE)
tiles={}
for k in range(len(data)):
 buf=proc.stdout.read(w*h*3)
 if k not in fs:continue
 t=Image.frombytes('RGB',(w,h),buf)
 ImageDraw.Draw(t).text((5,4),str(k),font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',17),stroke_width=2,stroke_fill='black',fill='white')
 tiles[k]=t
assert not proc.stdout.read() and not proc.wait()
for i in range(4):
 rows=frames[i*8:i*8+8]
 W=156;H=277
 im=Image.new('RGB',(5*W,H*len(rows)))
 for j,row in enumerate(rows):
  for col,f in enumerate(row):im.paste(tiles[f].resize((W,H)),(W*col,H*j))
 im.save(p/f'lines_{i+1}.jpg',quality=94)
for k in [0,1]:
 im=Image.new('RGB',(4*w,3*h))
 for i,f in enumerate(check[k*12:k*12+12]):im.paste(tiles[f],(w*(i%4),h*(i//4)))
 im.save(p/f'detail_{k+1}.jpg',quality=96)
for f in [0,544,573,666,1040,1200,1465,len(data)-1]:
 sp.run(['ffmpeg','-loglevel','error','-y','-ss','%.7f'%(f/30),'-i','out/part5.mp4','-frames:v','1','-q:v','1',str(p/f'full_{f}.jpg')],check=True)
def stamp(ss):
 m=round(ss*1000/48000)
 return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
breaks={8:'to a strip club.',11:'on my bedroom floor.',13:'if you play this right.',14:"I'm gonna get laid.",28:'getting some sleep?',31:'that fucking wedding.'}
def caption(e):
 line=e['line'];end=breaks.get(e['id'])
 return line[:-len(end)].rstrip()+'\n'+end if end and line.endswith(end) else line
Path('out/part5/captions.srt').write_text('\n\n'.join(str(e['id'])+'\n'+stamp(e['start']*1600)+' --> '+stamp(e['endSample'])+'\n'+caption(e) for e in perf)+'\n')
