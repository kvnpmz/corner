"""Pack just the working production, evidence and all inputs to the locked edit."""
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import sys
P=Path
def beneath(n):
 return [k for k in P(n).rglob('*') if k.is_file() and '__pycache__' not in k.parts and k.suffix!='.pyc']
paths=[]
for folder in ['part5','audio/vo/part5','media/cast_part5','media/part5','media/tex/p4','out/part5/wp_source']:
 paths+=beneath(folder)
for f in ['build_part5.sh','kit/glb.py','audio/mix_part5.py','audio/music/skyline_car_song.mp3','audio/sfx/street.wav','audio/sfx/engine.wav','media/part4/car_cut_uv.glb','media/part4/car_door_w_uv.glb','media/set.glb','media/cards.glb','media/cast_sh2/gus.glb','media/cast_sh2/marv.glb','media/cast_sh2/destiny.glb','out/part5/workprint.mp4']:
 paths.append(P(f))
if 'proof' not in sys.argv:
 for folder in ['out/part5/verification','out/part5/comparisons','audio/part5','out/part5/v1_sources','out/part5/v2_sources']:
  paths+=beneath(folder)
 paths+=[P('out/part5')/f for f in ['build.log','production_report.md','production_report.pdf','captions.srt','contact_sheet.jpg']]
with ZipFile(sys.argv[1],'w',ZIP_DEFLATED,compresslevel=3) as z:
 for k in sorted(set(paths)):
  z.write(k)
print(len(paths),sys.argv[1])
