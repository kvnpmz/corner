"""Compare encoded frames to the reviewed full-size camera renders, including frame zero."""
import json
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from PIL import Image
from readings import OUT, sound
import play


def decode(movie, width=720, count=None):
    height=width*16//9
    args=["ffmpeg","-v","error","-xerror","-i",movie,"-map","0:v:0",
          "-vf",f"scale={width}:{height}","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"]
    with sp.Popen(args, stdout=sp.PIPE) as proc:
        for f in range(play.N if count is None else count):
            data=proc.stdout.read(width*height*3)
            assert len(data)==width*height*3, f
            yield f, Image.frombytes("RGB",(width,height),data)
        assert not proc.stdout.read(1) and proc.wait()==0


def check(movie):
    play.data()
    dest=OUT/"candidate"
    digest=sound.digest(movie)
    manifest=json.loads((OUT/"render.json").read_text())
    assert digest==manifest["movie"]==json.loads((dest/"checks.json").read_text())["sha256"]
    assert manifest["msaa"]==4 and manifest["width"]==720
    if manifest["internalWidth"]==720:
        assert manifest["perSampleShading"] is False and manifest["mapTaps"]==4 and manifest["preset"]=="fast"
    else:
        # The retained original table study used 1080-wide lighting.
        assert manifest["internalWidth"]==1080 and movie.resolve()==OUT/"look/table.mp4"
    assert play.shots[0]["visible"]==["M","C"] and play.shots[-1]["visible"]==["M","C"]
    from preflight import frames
    refs=set(frames(play))|{0,26,53,59,60,1420,1528}
    play.make_cast(reuse_maps=True)
    play.open_stage(720,4)
    row_count=int(np.loadtxt(dest/"master.csv",delimiter=",",skiprows=1)[:,3].shape[0])
    assert row_count==play.N
    reports={}
    edges={f for s in play.shots for f in (s["start"],s["end"]-1)}
    fast=json.loads((dest/"checks.json").read_text())["noncut_extrema_frame_value"]["motion"][1][0]
    for f,im in decode(movie):
        if f in edges or f in refs or abs(f-fast)<=1:
            im.save(dest/f"full_{f:04}.png")
        if f in refs:
            delta=np.abs(np.asarray(im).astype(float)-np.asarray(play.render(f)))
            reports[f]=dict(meanRGB=float(delta.mean()),p99=float(np.percentile(delta,99)))
            assert delta.mean()<5, (f,reports[f])
    sound.dump(dest/"matched.json", dict(sha256=digest,frames=reports,fastest=fast))
    print("PASS opening and all shots",len(reports),"matched frames",len(edges),"edit endpoints")


if __name__=="__main__":
    check(Path(sys.argv[1]))
