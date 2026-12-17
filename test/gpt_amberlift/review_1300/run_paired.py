from pathlib import Path
import subprocess,time
t=time.perf_counter()
with open('pair.log','w') as out:
    r=subprocess.run(['sh','pair.sh'],stdout=out,stderr=subprocess.STDOUT,env=dict(__import__('os').environ,PYTHONUNBUFFERED='1'))
print('ABBA runtime and exit',time.perf_counter()-t,r.returncode,flush=True)
if not r.returncode:
    with open('pair_summary.txt','w') as out:
        subprocess.run(['python3','pair_stats.py'],stdout=out,check=True)
    print(Path('pair_summary.txt').read_text())
raise SystemExit(r.returncode)
