from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,sys
v=Path('out/part13/verification')
base=v/'baseline.sha256'
missing=[]
def verify(line):
    sha,path=line.rstrip('\n').split('  ',1)
    if not Path(path).is_file():
        assert path.endswith('.zip') and path.startswith('./out/')
        missing.append(line)
        return
    with open(path,'rb') as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==sha,path
with ThreadPoolExecutor(5) as pool:
    for i,_ in enumerate(pool.map(verify,base.open(),buffersize=200)):pass
(v/('missing-'+sys.argv[1]+'.sha256')).write_text(''.join(sorted(missing)))
report=str(len(missing))+' missing archives. Verified '+str(i+1-len(missing))+' protected files, list '+hashlib.sha256(base.read_bytes()).hexdigest()
print(report)
(v/('protected-'+sys.argv[1]+'.log')).write_text(report+'\n')
