from pathlib import Path
import zipfile
with zipfile.ZipFile('Cedar_Pass_source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for pattern in ['README.md','requirements.txt','run','prepare.py','src/*.py','src/*.glsl','data/*']:
  for p in sorted(Path('.').glob(pattern)):
   z.write(p,'Cedar_Pass/'+str(p))
with zipfile.ZipFile('Cedar_Pass_source.zip') as z:
 assert z.testzip() is None
 z.extractall('research/unpacked')
 print('Files in source archive',len(z.namelist()))
