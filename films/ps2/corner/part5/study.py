import subprocess as sp,glob,os
from PIL import Image
files=sorted(glob.glob('/workspace/ref/profiles/*/*mp4'))+sorted(glob.glob('/workspace/ref/*refstyle*mp4'))
for i,p in enumerate(['out/part4.mp4']+files):
 d=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
 a,b,w=(12,10,110) if not i else (6,2,156)
 dest=f'part5/evidence/ref{i}.jpg'
 sp.run(['ffmpeg','-loglevel','error','-threads','3','-y','-i',p,'-vf',f'fps={a*b/d},scale={w}:{round(w*16/9)},tile={a}x{b}','-frames:v','1',dest],check=True)
for i,t in [(3,5),(5,2.8),(5,7.7),(6,7.3),(12,38)]:
 sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i',files[i-1],'-vf','fps=3,scale=230:-1,tile=5x1','-frames:v','1',f'part5/evidence/m{i}-{t}.jpg'],check=True)
