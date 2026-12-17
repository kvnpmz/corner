"""Independent EGL workers and a single ordered, continuous encoder."""
import sys,os,subprocess as sp,json,hashlib
from pathlib import Path
from storage import output
from PIL import Image
from encode import encode
def stream():
    w,aa,first,end,step=map(int,sys.argv[2:7])
    with os.fdopen(os.dup(1),'wb') as pipe:
        os.dup2(2,1)
        import play as p
        p.setup(w,aa);p.data()
        for f in range(first,end,step):
            pipe.write(p.render(f).tobytes())
def cache(root,spans,idx,step):
    import play as p
    p.setup(360,0);p.data()
    for lo,hi in spans:
        for f in range(lo+idx,hi,step):
            path=root/f'{f}.rgb'
            if path.exists():continue
            raw=p.render(f).tobytes()
            path.with_suffix('.tmp').write_bytes(raw)
            path.with_suffix('.sha').write_text(hashlib.sha256(raw).hexdigest())
            path.with_suffix('.tmp').replace(path)
            if f%100==0:print(f,flush=True)
def printfilm():
    out=output(sys.argv[1])
    w,aa=map(int,sys.argv[2:4])
    N=json.load(open('part12/shots.json'))['frames']
    a,z=map(int,sys.argv[4:]) if len(sys.argv)>4 else (0,N)
    assert 1500<=N<=1800 and 0<=a<z<=N
    assert (w,aa) in [(720,4),(360,0)]
    workers=min(5,z-a)
    pool=[]
    def worker(*args):return [sys.executable,'-B','-S','-P',__file__,*map(str,args)]
    try:
        if w==360:
            from prepare import inputs
            key=hashlib.sha256()
            for f in inputs()+sorted(Path('part12').glob('*.json')):
                key.update(str(f).encode()+b'\0')
                key.update(hashlib.sha256(f.read_bytes()).digest())
            root=output('out/part12/tmp/'+key.hexdigest())
            root.mkdir(exist_ok=True)
            spans=[(a,z)]
            if (a,z)==(0,182):spans.extend([(320,874),(915,1472),(1597,1770)])
            if any(not (root/f'{f}.rgb').exists() for lo,hi in spans for f in range(lo,hi)):
                pool=[sp.Popen(worker('cache',root,json.dumps(spans),j,workers)) for j in range(workers)]
                for proc in pool:assert proc.wait()==0
            def draw(f):
                path=root/f'{f}.rgb'
                raw=path.read_bytes()
                assert hashlib.sha256(raw).hexdigest()==path.with_suffix('.sha').read_text()
                return Image.frombytes('RGB',(w,w*16//9),raw)
        else:
            pool=[sp.Popen(worker('worker',w,aa,a+j,z,workers),stdout=sp.PIPE) for j in range(workers)]
            def draw(f):
                data=pool[(f-a)%workers].stdout.read(w*w*16//3)
                return Image.frombytes('RGB',(w,w*16//9),data)
        encode(draw,out,w,a,z,'audio/part12/mix.wav')
        for proc in pool:assert proc.wait()==0
    finally:
        for proc in pool:
            if proc.poll() is None:proc.terminate()
if __name__=='__main__':
    if sys.argv[1]=='worker':stream()
    elif sys.argv[1]=='cache':cache(output(sys.argv[2]),json.loads(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
    else:printfilm()
