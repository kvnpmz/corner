"""Scratch print of Part 12 using its original camera, performance and encoder with Cedar shading."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,sys,subprocess as sp, time, json

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
WORKERS = 5
FRAMES = json.load(open("part12/shots.json"))["frames"]

def worker(i):
    with os.fdopen(os.dup(1),"wb") as output:
        os.dup2(2,1)
        import bridge as b
        # Regenerate the precise motion and the lenses as in the production print.
        b.p.data()
        def consume(draw, job):
            output.write(b.resize(draw,job).tobytes())
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending=[]
            for frame in range(i,FRAMES,WORKERS):
                draw=b.draws["opening" if frame<116 else "hall"]
                job=draw.raw(frame/30)
                pending.append(pool.submit(consume,draw,job))
                if len(pending)>=2:
                    pending.pop(0).result()
            for task in pending:
                task.result()
        output.flush()
        (HERE/f"full_geometry_{i}.json").write_text(json.dumps(b.per_frame))

def main():
    from encode import encode
    from PIL import Image
    from storage import output
    pool=[]
    try:
        for i in range(WORKERS):
            pool.append(sp.Popen([sys.executable,"-B","-S","-P",__file__,str(i)],stdout=sp.PIPE))
        def get_frame(f):
            data=pool[f%WORKERS].stdout.read(720*1280*3)
            if len(data)!=720*1280*3: raise ValueError(f"Short frame {f}")
            return Image.frombytes("RGB",(720,1280),data)
        encode(get_frame,output("out/part12/cedar_pilot.mp4"),720,0,FRAMES,"audio/part12/mix.wav")
        for proc in pool:
            if proc.wait(): raise RuntimeError("Worker exit")
    finally:
        for proc in pool:
            if proc.poll() is None:proc.terminate()

if __name__=="__main__":
    if len(sys.argv)==1:main()
    else:worker(int(sys.argv[1]))
