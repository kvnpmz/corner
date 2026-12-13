from PIL import Image,ImageDraw
import sys,subprocess as sp,numpy as np,json,os
B=json.load(open('part5/shots.json'))
cuts=[s['start'] for s in B['shots']];F=B['frames']
folder='out/part5/verification/'
def scan(path,tag):
 W=180;H=320
 process=sp.Popen(['ffmpeg','-v','error','-xerror','-i',path,'-vf',f'scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 data=[];tiles=[];prev=None
 for f in range(F):
  buf=process.stdout.read(W*H*3)
  a=np.frombuffer(buf,np.uint8).reshape(H,W,3);y=a.mean(2)
  im=Image.fromarray(a);tiles.append(im)
  data.append([f,y.mean(),y.std(),np.mean(abs(y-prev)) if f else 0,np.mean(y<8),np.mean(y>245)])
  prev=y
 assert process.stdout.read()==b'' and not process.wait()
 np.savetxt(folder+tag+'.csv',data,fmt='%.5f',delimiter=',',header='frame,mean,sd,delta,black,white')
 for l in [1,2,3,4,5]:
  nums=np.argsort([r[l] if r[0] not in cuts else np.nan for r in data])
  print(l,[(int(i),round(data[i][l],3)) for i in [*nums[:3],*nums[-len(cuts)-3:-len(cuts)]]])
 def grid(fs,col,width,name):
  h=width*16//9;sheet=Image.new('RGB',(col*width,h*((len(fs)+col-1)//col)))
  for i,f in enumerate(fs):
   t=tiles[f].resize((width,h));ImageDraw.Draw(t).text((1,1),str(f),fill='white',stroke_width=1,stroke_fill='black')
   sheet.paste(t,(i%col*width,i//col*h))
  sheet.save(folder+tag+name+'.jpg',quality=94)
 grid([i for k in cuts+[F] for i in (k-1,k) if i>=0 and i<F],8,153,'_joins')
 for j in range(3):grid(list(range(j*540,min(F,(j+1)*540),8)),10,115,'_motion%d'%j)
 grid([(s['start']+s['end'])//2 for s in B['shots']],7,180,'_contact')
if __name__=='__main__':scan(*sys.argv[1:])
