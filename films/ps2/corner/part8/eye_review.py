"""Check face materials in exported poses and measure decoded eye regions at release size."""
from pathlib import Path
import io, json, hashlib, runpy, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import paint, glb, preflight

R=Path('out/part8')
C=R/'comparisons'
maps={w:np.array(paint.eyes(w)) for w in "MGD"}
old=runpy.run_path("part8/control/paint.py")["eyes"]
sclera,iris=preflight.eye_masks()
result={"sclera_sha256":hashlib.sha256(maps["M"][sclera].tobytes()).hexdigest(),"iris_sha256":{w:hashlib.sha256(maps[w][iris].tobytes()).hexdigest() for w in maps},"colour":{},"glb_eyes":{},"frames":{}}
baseline=np.array(old("M"),dtype=np.int16)
high=np.array(paint.saturated_eye(),dtype=np.int16)
midpoint=np.rint((baseline+high)/2).astype(np.int16)
assert np.array_equal(maps["M"][sclera],midpoint[sclera])
result["maximum_channel_rounding_error"]=float(np.max(abs(maps["M"]-midpoint)[sclera]))
result["reference_weight"]=0.5
for w in "MGD":
    current=maps[w]
    assert np.array_equal(current[sclera],maps["M"][sclera])
    preflight.eye_colour(current,w)
    def stats(t):
        a=t[181:203,264:334].astype(float).mean(axis=(0,1))
        return {"mean_rgb":a.round(1).tolist(),"red_minus_stronger_of_green_blue":round(float(a[0]-max(a[1:])),1)}
    result["colour"][w]={"Part 7 control":stats(baseline),"upper endpoint":stats(high),"Part 8":stats(current)}
assert len(set(result["iris_sha256"].values()))==3
for p in sorted(Path("media/cast_part8").glob("*.glb")) + [Path('media/part8/combo.glb')]:
    j,blob=glb.read(p)
    seen=[]
    for im in j["images"]:
        if im["name"] not in ("M2","M3","G2","G3"): continue
        bv=j["bufferViews"][im["bufferView"]]
        offset=bv["byteOffset"]
        png=Image.open(io.BytesIO(blob[offset:offset+bv["byteLength"]])).convert('RGB')
        assert np.array_equal(np.array(png),maps[im["name"][0]]), (p,im['name'])
        seen.append(im["name"])
    assert len(seen)==(4 if p.stem=="combo" else 2)
    result["glb_eyes"][p.name]=seen

def frame(n):
    return Image.open(R/'detail'/('%04d.png'%n))

# Eye bands in the 720-pixel encoded master. Test both sides independently.
areas={5:(209,432,357,372,493,544),431:(242,410,448,475,603,533),1691:(248,536,397,493,595,657)}
for f,(x,y,end,second,right,bottom) in areas.items():
    counts=[]
    for l,r in ((x,end),(second,right)):
        a=np.array(frame(f).crop((l,y,r,bottom)),float)
        # The illuminated sclera has a strong red signal with visible green and blue.
        pure=(a[:,:,0]>162)&(a[:,:,0]-a[:,:,1]>105)&(a[:,:,0]-a[:,:,2]>92)&(a[:,:,1]>29)&(a[:,:,1]<104)&(a[:,:,2]>28)
        counts.append(int(pure.sum()))
    print('Decoded', f, counts,flush=True)
    assert min(counts)>=35, (f,counts)
    result["frames"][str(f)]={"red_pixels_per_eye":counts}
result['status']='pass'
(R/'verification/eyes.json').write_text(json.dumps(result,indent=2)+'\n')
paper=Image.new('RGB',(1296,1034),'#151d24')
d=ImageDraw.Draw(paper)
def label(x,y,s,n=23,c='#ffcd8a'):
    d.text((x,y),s,fill=c,font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf',n))
label(36,22,'THE CORNER     /     08                       Eyes in the same pose and light',34,'#fff0da')
for i,n in enumerate(('seven','eight')):
    src=Image.open(C/(n+'.jpg'))
    for j,name in enumerate(('MARV','GUS')):
        x=36+(i+2*j)*309
        label(x,95,'PART '+str(i+7)+'   /   '+name)
        y=j*384
        pic=src.crop((576,y+20,864,y+338))
        paper.paste(pic,(x,135))
        paper.paste(pic.crop((64,117,224,176)).resize((288,106),Image.Resampling.LANCZOS),(x,461))
label(36,617,'From the finished film',31,'#fff0da')
for i,(f,name,x,y) in enumerate([(5,'INTERRUPTION',159,337),(431,'RECOGNITION',219,312),(1691,'LAST LINE',221,448)]):
    xx=36+i*412
    paper.paste(frame(f).crop((x,y,x+396,y+285)),(xx,687))
    label(xx,981,'%04d     /     %s'%(f,name),20)
paper.save(C/'eyes.jpg',quality=98,subsampling=0)
