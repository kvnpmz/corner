"""Screen patches in 720x1280 sRGB review frames. The source eye check is separate."""
import sys
import numpy as np
from PIL import Image
from readings import sound,OUT,V
from scipy.ndimage import gaussian_filter

def patch(im,rect):
    x,y,w,h=rect
    return im[y:y+h,x:x+w].astype(float)

def measure(im,rect,percentile=50):
    return np.percentile(patch(im,rect).reshape(-1,3),percentile,axis=0).round().astype(int).tolist()

def load(path):
    return np.array(Image.open(path).convert("RGB"))

def report(label):
    path=OUT/"detail"/label
    before=load(OUT/"comparisons/cutoff/d_G_front.png")
    after=load(path/"G-front.png")
    hand=load(path/"stage-129.png")
    ref=load(OUT/"comparisons/gus647.png")
    patches={
        "brow":((384,433,33,8),(358,377,68,11)),
        "forehead":((325,394,64,23),(257,317,88,44)),
        "hair":((319,309,197,50),(199,131,211,66)),
        "side":((524,352,29,85),(500,210,45,113)),
        "cheek":((397,511,75,56),(358,461,84,59)),
        "shadow":((473,505,44,68),(473,455,34,101)),
        "neck":((435,650,33,16),(392,719,53,44)),
        "hand":((435,1215,92,54),(490,866,51,46)),
        "jacket":((87,804,85,95),(58,810,70,100)),
        "lapel":((246,792,42,61),(150,1019,61,64)),
        "collar":((352,741,34,77),(225,870,59,44)),
        "tie":((414,861,75,78),(334,990,36,112)),
    }
    out={}
    for k,(r,t) in patches.items():
        img=hand if k=="hand" else after
        out[k]=dict(part14=measure(ref,r),test=measure(img,t),refBox=r,box=t)
        print(k,out[k]["part14"],out[k]["test"])
    out["highlights"]=[measure(im,b,90) for im,b in zip((ref,after),patches["hair"])]
    def noise(im):
        y=patch(im,patches["cheek"][1])@[.299,.587,.114]
        return round(float(np.std(y-gaussian_filter(y,4))),3)
    out["cheek_detail_rms_before_after"]=list(map(noise,(before,after)))
    for k,x in zip("MG",(213,208)):
        face=load(path/(k+"-face.png"))
        sclera=measure(face,(x-43,629,12,9))
        iris=measure(face,(x-22,628,6,10))
        print(k,sclera,iris)
        assert sclera[0]>2*sclera[1] and (iris[0]>iris[2] if k=="M" else iris[2]>iris[0])
        out[k]=dict(sclera=sclera,iris=iris)
    out["sha256"]={f.name:sound.digest(f) for f in [path/"G-front.png",path/"stage-129.png",path/"M-face.png",path/"G-face.png",OUT/"comparisons/gus647.png"]}
    print(out["highlights"],out["cheek_detail_rms_before_after"])
    sound.dump(V/("colour-"+label+".json"),out)

if __name__=="__main__":
    report(sys.argv[1])
