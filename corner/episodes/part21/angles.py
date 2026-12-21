"""Matched-angle rehearsal of the physical beats with the compiled rows."""
import numpy as np
from PIL import Image
import play,staging,subprocess
from model import A,ry

def study():
    play.data()
    play.make_cast(reuse_maps=True)
    staging.stage(180,0)
    groups=[
      (0,60,[-.056,1.25,1.82],[-.39,1.078,0],33),
      (148,201,[.435,1.13,1.59],[0,.76,.25],62),
      (516,578,[.421,1.12,1.42],[.21,.852,.26],64),
      (621,661,[.25,.702,.85],[.39,.625,.566],46),
      (927,991,[.303,.068,.805],[.58,.044,.729],38),
      (1035,1120,[-.045,1.187,.491],[-.15,1.08,-.08],59),
      (1495,1699,[.474,1.213,1.07],[.269,1.17,.408],61)]
    out=play.HERE/'work/detail'
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','360x320','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p',out/'angles.mp4'],stdin=subprocess.PIPE)
    for i,(a,z,eye,target,fov) in enumerate(groups):
        ims=[]
        for f in range(a,z):
            layers=play.prepare(f)
            pair=np.hstack([staging.expose(f,layers,lens) for lens in [play.lenses[f],(A(eye),A(target),fov)]])
            proc.stdin.write(pair.tobytes())
            if f in np.linspace(a,z-1,6).astype(int):ims.append(pair)
        Image.fromarray(np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:])])).save(out/f'angle{i}.jpg',quality=95)
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':study()
