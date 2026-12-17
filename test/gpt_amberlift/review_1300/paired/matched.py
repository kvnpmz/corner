"""Compare equivalent frames on five independent EGL contexts with a single ordered x264 encoder.

Run through the frozen launcher from the scratch copy. Control and treatment run
in ABBA order, with one duration weighted block from each shot for each half.
"""
from pathlib import Path
import sys,os,subprocess as sp,json,hashlib,math
from time import perf_counter as clock
from concurrent.futures import ThreadPoolExecutor
where=Path(__file__).resolve().parent
sys.path.insert(0,str(where))
M=5
N=int(os.environ.get('PAIR_HALF','90'))
shots=json.load(open('part12/shots.json'))['shots']
fractions=[N*s['duration']/1770 for s in shots]
qty=[max(1,int(q)) for q in fractions]
while sum(qty)<N:
    i=max(range(len(qty)),key=lambda i:fractions[i]-qty[i])
    qty[i]+=1
while sum(qty)>N:
    i=max((i for i in range(len(qty)) if qty[i]>1),key=lambda i:qty[i]-fractions[i])
    qty[i]-=1
def selection(frac):
    return [f for s,n in zip(shots,qty) for f in range(s['start']+int(s['duration']*frac)-n//2,s['start']+int(s['duration']*frac)-n//2+n)]
def test(plan):
    return [('old',plan[0]),('new',plan[0]),('new',plan[1]),('old',plan[1])]
def worker(idx):
    with os.fdopen(os.dup(1),'wb') as out:
        os.dup2(2,1)
        import bridge as b
        def path(f):
            return b.draws['opening' if f<116 else 'hall']
        for f in [10,214]:
            g=path(f)
            b.resize(g,g.raw(f/30))
            b.p.render(f)
        out.write(b'!');out.flush()
        with ThreadPoolExecutor(max_workers=1) as pool:
            while True:
                cmd=sys.stdin.readline().strip()
                if not cmd:break
                name,allframes=json.loads(cmd)
                frames=allframes[idx::M]
                if name=='old':
                    for f in frames:out.write(b.p.render(f).tobytes())
                else:
                    def emit(g,job):
                        out.write(b.resize(g,job).tobytes())
                    jobs=[]
                    for f in frames:
                        g=path(f)
                        jobs.append(pool.submit(emit,g,g.raw(f/30)))
                        if len(jobs)>=2:jobs.pop(0).result()
                    for job in jobs:job.result()
                out.flush()
        (where/f'geo{idx}.json').write_text(json.dumps(b.per_frame))
def master():
    from PIL import Image
    start=clock()
    pool=[]
    result=[]
    a=json.load(open('part12/animation.json'))
    frames=[selection(.30),selection(.70)]
    assert len(set(frames[0]+frames[1]))==2*N
    print('A and B each cover',len(shots),'shots across',2*N,'frames on',M,'workers.',flush=True)
    print('Average actors',sum(len(a['show'][f]) for f in frames[0]+frames[1])/(2*N),flush=True)
    try:
        pool=[sp.Popen([sys.executable,'-B','-S','-P',__file__,str(i)],stdin=sp.PIPE,stdout=sp.PIPE) for i in range(M)]
        for p in pool:assert p.stdout.read(1)==b'!'
        warm=clock()-start
        print('Both paths ready',round(warm,3),flush=True)
        for idx,(name,seq) in enumerate(test(frames)):
            pics={}
            for s in shots:
                group=[f for f in seq if s['start']<=f<s['end']]
                assert group
                pics[group[len(group)//2]]=None
            path=where/f'{idx}_{name}.mp4'
            cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-framerate','30','-i','pipe:0','-i','audio/part12/mix.wav','-t',str(len(seq)/30),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','fast','-crf','15','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(path)]
            t=clock()
            with sp.Popen(cmd,stdin=sp.PIPE) as proc:
                for p in pool:
                    p.stdin.write((json.dumps([name,seq])+'\n').encode())
                    p.stdin.flush()
                for i,f in enumerate(seq):
                    raw=pool[i%M].stdout.read(720*1280*3)
                    assert len(raw)==720*1280*3,(name,i,f,len(raw))
                    if i==0:first=clock()-t
                    if f in pics:pics[f]=raw
                    proc.stdin.write(raw)
                    if i%30==0:print(idx,name,i,round(clock()-t,3),flush=True)
                feed=clock()-t
                proc.stdin.close()
                assert proc.wait()==0
            total=clock()-t
            row={'index':idx,'name':name,'n':len(seq),'frames':seq,'pictures':list(pics),'first_s':first,'feed_s':feed,'time_s':total,'seconds_per_frame':total/len(seq)}
            print('Complete',idx,name,round(total,3), 'window ms per frame',round(1000*(feed-first)/(len(seq)-1),2),flush=True)
            result.append(row)
            (where/'result.json').write_text(json.dumps({'setup_of_both_s':warm,'blocks':result},indent=2))
            for f,b in pics.items():
                Image.frombytes('RGB',(720,1280),b).save(where/f'{name}_{f}.jpg',quality=96,subsampling=0)
        for p in pool:p.stdin.close()
        for p in pool:assert p.wait()==0
    finally:
        for p in pool:
            if p.poll() is None:p.terminate()
if __name__=='__main__':
    if len(sys.argv)>1:worker(int(sys.argv[1]))
    else:master()
