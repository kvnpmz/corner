"""Verify the series eye colour in both eyes after lighting, grading and encoding."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import play, look
from readings import sound,OUT
from sightlines import landmarks, EYES
from opening import decode


def project(f, world):
    vp=look.view(*play.lenses[f],9/16)[0]
    x,y,z,w=vp @ np.r_[world,1.]
    assert w>0 and abs(z/w)<1
    return np.rint([(1+x/w)*360,(1-y/w)*640]).astype(int)


def check(movie):
    play.data()
    checks=OUT/"candidate"
    samples={}
    panels=[]
    for f,im in decode(movie):
        shot=play.cut[f]
        # Test the principal in each close-up, including over the shoulder.
        if shot["id"] in ("volunteer","think","good","count","date","campus","nod"):
            k="M"
        elif shot["id"] in ("caught","hear","tired","last","fourth","stairs"):
            k="C"
        elif len(shot["visible"])==1:
            k=shot["visible"][0]
        else:
            continue
        centre,_,pose=landmarks(k,f,play.curves[k][f])
        R=pose["R"]["head"]
        eyes=[]
        for sign in (-1,1):
            p=centre+R @ [sign*1.052*EYES[k][0]*1.055,0,.015]
            x,y=project(f,p)
            assert 0<x<720 and 0<y<1280,(f,x,y)
            eyes.append(im.crop((x-40,y-22,x+40,y+22)))
        r,g,b=np.concatenate([np.asarray(i) for i in eyes],axis=1).astype(float).transpose(2,0,1)
        red=(r>120)&(r-g>65)&(b>g-14)&(b>55)
        # Warm skin and the former pink wash can pass the broad red test.
        # Count saturated red separately on each side, keeping iris colour free.
        vivid=red & (r-np.maximum(g,b)>90)
        counts=[int(side.sum()) for side in np.hsplit(vivid,2)]
        blue=(b>85)&(b>r+12)&(b>g+5)
        samples.setdefault(shot["id"],[]).append([f,pose["blink"],int(red.sum()),int(blue.sum()),float(np.std(g)),*counts])
        if f%4==0 or f in (50,92,129,180,254):
            panels.append(eyes)
    grid=Image.new("RGB",(160*6,46*((len(panels)+5)//6)))
    for i,pair in enumerate(panels):
        for side,im in enumerate(pair):
            grid.paste(im,(i%6*160+side*80,i//6*46))
    grid.save(checks/"eye-pairs.png")
    summary={}
    for key,rows in samples.items():
        open_eyes=np.array([row[2:] for row in rows if row[1]<.15])
        red,blue,contrast,left,right=np.median(open_eyes,axis=0).tolist()
        assert len(open_eyes)>5 and np.isfinite(open_eyes).all()
        if key in ("nod","stairs","campus"):
            assert contrast>20 and np.percentile(open_eyes[:,2],10)>16, (key,contrast)
        assert red>2 and min(left,right)>15,(key,red,left,right)
        if key in ("mile","hand","elevator"):
            assert blue>4, (key,blue)
        summary[key]=dict(openFrames=len(open_eyes),redMedian=red,blueMedian=blue,greenContrast=contrast,redPerEye=[left,right])
    sound.dump(checks/"eyes.json",dict(sha256=sound.digest(movie),measurements=samples,shots=summary))
    print("PASS screen eye patches",summary)


if __name__=="__main__":
    check(Path(sys.argv[1]))
