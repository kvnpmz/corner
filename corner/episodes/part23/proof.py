from pathlib import Path
import sys, time
import play
from PIL import Image


def sheet(frames, w=270):
    play.data()
    play.setup(w, 4 if w >= 360 else 0)
    folder = play.HERE / "work/detail"
    start = time.monotonic()
    out = []
    for f in frames or [(s["start"] + s["end"]) // 2 for s in play.shots]:
        im = play.render(f)
        im.save(folder / f"fit{f}.jpg", quality=96)
        out.append(im)
    print("PASS", len(out), "frames", round(time.monotonic() - start, 2))
    h = out[0].height
    composite = Image.new("RGB", (w * 5, h * ((len(out) + 4) // 5)))
    for i, img in enumerate(out):
        composite.paste(img, (i % 5 * w, i // 5 * h))
    composite.save(folder / "board.jpg", quality=92)


if __name__ == "__main__":
    sheet(list(map(int, sys.argv[2:])), int(sys.argv[1]) if len(sys.argv) > 1 else 270)

def studies():
    import numpy as np
    import staging, furniture, blocking as b
    from model import Mesh,A,ry
    from screening import panel
    import subprocess
    play.data()
    scope=play.setup(270,0)
    folder=play.HERE/'work/detail'
    faces=[]
    for k in 'MGR':
        r=b.acting(k,120,120)
        r[3:9]=0;r[19]=0;r[13:18]=0;r[9]=.45
        p=b.solve(k,r,120)
        batch=Mesh()
        import registry
        man=play.cast[k]
        registry.lookup(k).build(batch,man,p)
        registry.lookup(k).dress(batch,man,p)
        print(k,sum(len(v)//3 for v in batch.pack().values()))
        center=p['H']+[0,-.064,0]
        for a in [0,90,-38]:
            faces.append(Image.fromarray(scope.render([staging.person(k,p,batch)],(center+ry(a)@[0,0,.67],center,49))))
    panel(faces,folder/'wardrobe.jpg',270,480,3)
    room=__import__('landing').room()
    # Strip back the studio walls above skirting height for both witness cameras.
    for k,v in room.items():
        tri=v.reshape(-1,3,12)
        h=tri[:,:,:3].mean(1)
        room[k]=tri[(tri[:,:,1].max(1)<.18)|((abs(h[:,2])<.12)&(abs(h[:,0])<.59)&(h[:,1]<1.6))].reshape(-1,12)
    studio=dict(draws=scope.upload({k:v for k,v in room.items() if len(v)}))
    cmd=['ffmpeg','-v','error','-y','-filter_threads','2','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','540x480','-r','10','-i','-','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p',folder/'witness.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        cells=[]
        for f in range(480,1740,3):
            layers=[studio,dict(mesh=furniture.sofa(f))]
            for k in 'MG':
                p,m=play.person(k,b.edit(f))
                layers.append(staging.person(k,p,m))
            x,y,z=b.load(f)[0]
            aim=A([0,y-.14,z])
            cells2=[]
            for eye in [aim+[0,5,.002],aim+[6.8,.21,.04]]:
                cells2.append(scope.render(layers,(eye,aim,55)))
            frame=np.hstack(cells2)
            enc.stdin.write(frame.tobytes())
            if f in [480,555,585,627,738,897,984,1140,1197,1269,1338,1443,1560,1665,1737]:
                cells.append(Image.fromarray(frame).resize((360,320)))
        enc.stdin.close()
        assert enc.wait()==0
        panel(cells,folder/'trials.jpg',360,320,3)
