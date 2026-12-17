import json,re,hashlib,os,statistics
from pathlib import Path
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
times=[json.loads(l) for l in open('timing.jsonl')]
t={x['name']:x['wall_s'] for x in times if not x['exit']}
print(t)
for f in ['candidate','restore','p12full']:
    log=Path('/workspace/films/ps2/corner/out/part12/verification/'+f+'.log') if f!='p12full' else Path('p12full.log')
    lines=log.read_text()
    m=re.search(r'^Encoded .*candidate.mp4 ([0-9.]+)$',lines,re.M) if f!='p12full' else None
    if f=='p12full' and f not in t:continue
    total=float(m.group(1)) if m else t['p12full']
    first=float(re.search(r'^0 ([0-9.]+)$',lines,re.M).group(1))
    speed=(total-first)/1769
    print(f, total, 'measured first',first,'plus 30 frames =',round(total+30*speed,2),'approximate 60s, ms per incremental frame',round(speed*1000,2))
for p in ['old/out/part12/review.mp4','12x1800.mp4','fast/Cedar_Pass_7500.mp4','base/Cedar_Pass_7500.mp4']:
    if Path(p).exists() and (p!='12x1800.mp4' or '12x1800' in t): print(sha(p),p)
