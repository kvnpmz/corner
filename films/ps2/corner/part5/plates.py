from pathlib import Path
import subprocess as sp
root=Path('part5/evidence/plates')
root.mkdir(exist_ok=True)
for name,t in [('marv',10.25),('gus',5.55),('destiny',30.94),('car',52.96),('street',48.08),('prop',19.3)]:
 sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i','out/part4.mp4','-frames:v','1','-q:v','1',str(root/(name+'.jpg'))],check=True)
for name,vid,t in [('talk','Dg3MiBPyK3M',8.38),('road','Dg3MiBPyK3M',9.28),('food','DgstsqTSXoO',8.2)]:
 sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i','/workspace/ref/profiles/cornfake_ai/cornfake_ai - '+vid+'.mp4','-frames:v','1','-q:v','1',str(root/(name+'.jpg'))],check=True)
