import os,json,sys,subprocess,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
lines=[l.strip().split(' | ') for l in open('part5/SCRIPT.md') if ' | ' in l]
voices=dict(M='jean',G='javert',D='eponine')
names=dict(M='Marv',G='Gus',D='Destiny')
gaps=[2,15,8,9,12,13,10,10,13,10,9,14,10,20,13,8,15,13,16,22,10,10,9,24,36,16,22,36,15,11,14]
cams={
'brake':([-1.69,1.09,-7.08],[0,1.12,-.85],46,'street lock, pan to stop'),
'flag':([-.54,1.58,.85],[-1.101,1.585,-.25],44,'track to stop'),
'M':([.01,1.025,-.04],[-.051,.977,-.69],48,'hold'),
'G':([-.13,1.052,.37],[.374,.966,-.19],43,'hold'),
'pair':([.576,1.23,.74],[.178,.886,-.405],45,'ride'),
'window':([-.22,1.06,-.58],[-1.016,1.208,-.18],45,'drift'),
'over':([-.76,1.08,-.28],[-.063,.96,-.732],43,'reverse'),
'coat':([-.35,1.03,-.54],[-1.03,1.157,-.186],57,'tilt to lapel'),
'D':([-.39,1.08,-.48],[-1.028,1.247,-.178],39,'ease in'),
'shirt':([-.25,1.02,.1],[-.052,.921,-.702],46,'tilt up'),
'drive':([.29,1.02,.47],[.42,.94,-.24],48,'ride'),
'read':([-.38,1.06,-.15],[-.022,.969,-.653],57,'follow hand'),
'ring':([-.14,1.02,-.24],[-.09,1,-.49],23,'macro'),
'turn':([-.32,1.03,.04],[.36,1.023,-.182],38,'slow creep'),
'eyes':([.01,1.04,-.1],[-.05,1.019,-.71],39,'hold')}
edit=[(1,'flag'),(2,'pair'),(3,'G'),(4,'M'),(5,'pair'),(6,'window'),(7,'over'),(8,'D'),(9,'coat'),(10,'shirt'),(11,'window'),(12,'over'),(13,'D'),(14,'shirt'),(15,'drive'),(17,'M'),(18,'G'),(19,'read'),(20,'ring'),(21,'drive'),(22,'read'),(24,'eyes'),(25,'M'),(26,'turn'),(28,'pair'),(29,'G'),(30,'eyes'),(31,'turn')]
def dump(f,d):Path(f).write_text(json.dumps(d,indent=1))
def take(i):
 w,t,a=lines[i-1];return f'audio/vo/part5/{i:02}_{w}_'+hashlib.sha256((t+voices[w]).encode()).hexdigest()[:8]+'.wav'
def gen():
 for i,(w,t,a) in enumerate(lines,1):
  p=take(i)
  if not Path(p).exists():
   dest=p+'.tmp.wav'
   subprocess.run(['/workspace/tools/raea-dist/raea/bin/raea','voice','say',t,'--voice',voices[w],'-o',dest],check=True)
   os.replace(dest,p)
  print(i,p,flush=True)
def wav(p):
 x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-']),np.float32)
 e=np.sqrt(np.mean(x[:len(x)//480*480].reshape(-1,480)**2,axis=1))
 ix=np.where(e>e.max()*.036)[0]
 return x[max(0,ix[0]-2)*480:(ix[-1]+5)*480]
responses=[
 "Gus brakes. Marv anticipates good news.",
 "Gus turns just enough to catch Marv in the mirror.",
 "Marv takes the question as encouragement.",
 "Gus waits out the closed eyes.",
 "Marv looks away toward the passenger window.",
 "Marv perks up at her concern.",
 "Destiny looks down at the shirt.",
 "Marv lets his hand fall. Destiny reaches down.",
 "Marv registers the provenance of the jacket.",
 "Destiny watches him worry.",
 "Marv takes a beat to parse the implication.",
 "Destiny allows the smile to show.",
 "Marv beams. Jump forward to him already wearing the jacket.",
 "Gus checks the mirror.",
 "Marv waits for a verdict.",
 "Marv looks down at the breast pocket.",
 "Gus keeps looking ahead.",
 "Marv brings his pinched fingers up from the pocket.",
 "Gus hears the break in Marv's voice.",
 "Gus looks across, suddenly alert.",
 "Marv keeps the ring raised.",
 "Gus falls quiet.",
 "Marv stops smiling at the signature.",
 "Gus brakes hard. Hold the car after the rebound.",
 "Gus stares through the windshield before answering.",
 "Marv waits for the rest of the answer.",
 "Marv holds the ring away from himself. Leave air for the bird.",
 "Gus turns to face the road again.",
 "Marv leans forward, unsure.",
 "Gus decides.",
 "Hold on Gus through the brass cadence."
]
def board(temp=False):
 perf=[];at=0
 for i,(w,t,a) in enumerate(lines,1):
  n=int((len(t.split())*.29+.25)*48000) if temp else len(wav(take(i)))
  at+=gaps[i-1]
  perf.append(dict(id=i,speaker=w,voice=voices[w],line=t,take=take(i),start=at,samples=n,endSample=1600*at+n,end=at+(n+1599)//1600,pauseBefore=gaps[i-1],pauseAfter=gaps[i] if i<len(lines) else 38,overlap=False,intent=a,face='envelope + articulation',body=a,listener=responses[i-1]))
  at=perf[-1]['end']
 total=at+38
 shots=[];im=Image.new('RGB',(7*210,((len(edit)+6)//7)*375),'#15202d');draw=ImageDraw.Draw(im)
 font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',14)
 doc=['# Something Borrowed  /  shooting board',f'{total} frames · 30 fps · ends exclusive. Camera coordinates in metres, +Z forward.','']
 for j,(i,k) in enumerate(edit):
  start=perf[i-1]['start']-min(5,gaps[i-1]//2)
  if i==1:start=0
  if i==14:start-=6
  if i==20:start-=10
  if i==25:start+=0
  if shots:shots[-1]['end']=start;shots[-1]['frames']=start-shots[-1]['start']
  p=perf[i-1:edit[j+1][0]-1 if j+1<len(edit) else len(lines)]
  for e in p:e['camera']=j+1
  w=p[0]['speaker'];cam,tgt,fov,motion=cams[k]
  cast='MG' if k=='pair' else '' if k=='ring' else w
  focus='diamond and pinch' if k=='ring' else names[w]
  act=' '.join(e['intent'] for e in p)
  sound={1:'brakes',9:'cloth',14:'accelerate',17:'pocket',20:'chime',24:'tire chirp',26:'bird',31:'march'}.get(i,'')
  gaze=('back at Marv' if i>=26 else 'road / mirror') if w=='G' else 'rear seat' if w=='D' else 'passenger window' if i<14 else 'ring / driver' if i>=17 else 'driver'
  pose='wave' if i==1 else 'lean at sill' if w=='D' else 'seated at wheel' if w=='G' else 'rear bench lean'
  shots.append(dict(id=j+1,start=start,end=total,frames=total-start,location='curb' if i<14 else 'coupe',setup=k,cam=cam,target=tgt,vFov=fov,motion=motion,visible=list(cast),speaker=w,listeners=[x for x in ('MDG' if i<14 else 'MG') if x!=w],pose=pose,gesture=act,expression=act,gaze=gaze,dialogue=p,reaction=p[-1]['listener'],reactionFrame=p[-1]['end'],props='ring, tux' if i>=19 else 'jacket' if i>=9 else 'coupe',sfx=sound,ambient='street' if i<14 or i>=25 else 'drive',music='radio' if 14<=i<19 else 'sting' if i==31 else 'off',transition='hard cut',focus=focus,purpose=act))
  x,y=j%7*210,j//7*375
  def rect(a,b,c,d,col):draw.rectangle((x+a,y+b,x+c,y+d),col)
  rect(3,4,205,291,'#81b6c5');rect(3,92,205,291,'#bf855f');rect(3,170,205,291,'#543f4a')
  if i!=1:rect(3,4,205,32,'#383141')
  if k=='ring':
   draw.ellipse((x+57,y+115,x+150,y+212),outline='gold',width=13);draw.regular_polygon((x+105,y+104,29),6,fill='white')
  for c in cast:
   cx,cy,r=((55,123,31) if c=='M' else (147,130,43)) if len(cast)>1 else (105,123,{'eyes':83,'D':64,'flag':37,'shirt':43,'turn':73}.get(k,54))
   col='#272437' if c=='M' else '#faf1ce' if c=='G' else '#782745'
   rect(max(4,cx-2*r),cy+r,min(204,cx+2*r),290,col)
   draw.ellipse((x+cx-r,y+cy-r*1.32,x+cx+r,y+cy+r),fill='#e4a678',outline='#271818',width=3)
   draw.arc((x+cx-r,y+cy-r*1.32,x+cx+r,y+cy+r),186,354,fill='#ffcc68' if c=='G' else '#362129',width=16)
   for u in (-1,1):rect(cx+r*.38*u-4,cy-5,cx+r*.38*u+4,cy,'#622822')
   rect(cx-13,cy+r*.5,cx+13,cy+r*.5+(7 if c==w else 2),'#812c31')
   draw.text((x+cx-10,y+249),c,font=font,fill='#ee6542')
  if k in ('coat','read','flag'):rect(25,66 if i==1 else 177,48,264,'#de9860')
  if k=='coat':rect(40,162,111,286,'#203859')
  if k=='drive':draw.arc((x+23,y+226,x+180,y+340),190,350,fill='black',width=9)
  draw.text((x+8,y+300),f'{j+1:02}  {start:04}   {k}\n'+p[0]['line'][:23]+'\n'+p[0]['line'][23:46],font=font,fill='#ffda89')
 q=shots[21];start=perf[23]['end'];stop=q['end'];q.update(end=start,frames=start-q['start'])
 cam,tgt,vFov,motion=cams['brake']
 shots.insert(22,dict(q,id=23,start=start,end=stop,frames=stop-start,setup='brake',cam=cam,target=tgt,vFov=vFov,motion=motion,location='Sunrise Cafe',visible=[],dialogue=[],speaker=None,pose='stop',expression='brake lights',gaze='straight',gesture='nose dips, springs settle',sfx='skid',focus='NO PLNS plate',purpose='Give the name time to land.'))
 for num,s in enumerate(shots,1):
  s['id']=num
  s['reactionFrame']=min(s['end']-1,s['reactionFrame'])
  if s['setup']=='ring':s['visible']=['M']
  if num==23:s['props']='coupe, signal, taxi'
  if num==1:s.update(gaze='departing coupe',listeners=['M','G'])
  if num in (2,4):s.update(gaze='driver')
  if num in (3,5):s.update(gaze='rear view')
  if num==16:s.update(gaze='breast pocket')
  if num==19:s.update(gaze='diamond')
  if num in (3,4,5):s['listeners']=[k for k in 'MG' if k!=s['speaker']]
  if num==26:s['sfx']='bird in the pause'
  if num!=23:
   s['lineIntents']=[e['intent'] for e in s['dialogue']]
   s['reaction']=s['dialogue'][-1]['listener']
  s['bodyKeys']='part5/animation.json'
  s['cameraPath']='part5/cameras.json'
  if num==23:s.update(listeners=[],reaction='Hold the sudden stop',reactionFrame=s['start']+16,expression='brake lights')
  if num==12:s['pose']='lean up to jacket'
  if num in [11,12]:
   s.update(visible=['M','D'],vFov=30,motion='track across shoulder',space='live relative to listener head',cam=[-.33,-.148 if num==11 else .187,0],target=[0,-.063,.04 if num==11 else -.022])
  for e in s['dialogue']:e['camera']=num
  if s['setup']=='ring':
   s['cam']=[.06,-.012,.293];s['target']=[0,-.009,0];s['space']='offsets from tracked ring pivot and target'
  if s['setup']=='brake':s['ambient']='exterior'
  if s['setup']=='eyes' and s['dialogue'][0]['id']==24:s['sfx']='anticipate braking'
  doc.extend([f"## {s['id']:02}   {s['start']}–{s['end']}   {s['setup']} / {s['focus']}",f"{s['cam']} → {s['target']} · {s['vFov']}° · {s['motion']} · {s['pose']} · {s['gaze']} · {s.get('space','coupe space')} · {s['ambient']} {s['sfx']} {s['music']}",*['- '+str(e['start'])+' '+names[e['speaker']]+' — '+e['line']+'  *'+e['intent']+'*' for e in s['dialogue']],f"- Reaction at {s['reactionFrame']}  {s['reaction']}",f"- In frame  {', '.join(names[w] for w in s['visible']) or 'exterior insert'} · {s['props']} · {s['transition']}",''])
 data=dict(fps=30,rate=48000,frames=total,shots=shots)
 dump('part5/shots.json',data);dump('part5/performance.json',perf);dump('part5/storyboard/storyboard.json',data)
 im2=Image.new('RGB',(1470,1875),'#15202d')
 for i,s in enumerate(shots):
  x,y=i%7*210,i//7*375
  if i!=22:
   j=i-(i>22);a,b=j%7*210,j//7*375
   im2.paste(im.crop((a,b,a+210,b+375)),(x,y))
  else:
   rect2=ImageDraw.Draw(im2)
   rect2.rectangle((x+3,y+4,x+206,y+292),fill='#93b6cf')
   rect2.rectangle((x+3,y+175,x+206,y+292),fill='#826258')
   rect2.polygon([(x+43,y+121),(x+158,y+121),(x+192,y+172),(x+192,y+238),(x+17,y+238),(x+17,y+173)],fill='#f49587')
   rect2.rectangle((x+38,y+132,x+164,y+165),fill='#27384a')
   for a in [26,144]:rect2.rectangle((x+a,y+182,x+a+35,y+201),fill='red')
   rect2.text((x+69,y+186),'NO PLNS',font=font,fill='black')
   rect2.text((x+8,y+319),'Brake chirp / hold',font=font)
  r=ImageDraw.Draw(im2);r.rectangle((x+3,y+295,x+206,y+318),fill='#15202d')
  r.text((x+8,y+300),f"{i+1:02}  {s['start']:04}   {s['setup']}",font=font,fill='#ffda89')
 im=im2
 Path('part5/storyboard/STORYBOARD.md').write_text('\n'.join(doc));im.save('part5/storyboard/storyboard-part5.png')
 print(total,total/30)
if __name__=='__main__':
 if 'gen' in sys.argv:gen()
 else:board('temp' in sys.argv)
