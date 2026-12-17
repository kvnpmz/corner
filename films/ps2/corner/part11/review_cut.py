"""Decode the entire movie and measure change between successive frames, including frame-accurate matched views."""
import subprocess as sp,numpy as np,sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from sound import dump,digest
base=Path('out/part11')
early=base/'early'
movie=Path(sys.argv[1])
draft=movie.name=='workprint.mp4'
area=early if draft else base
shots=json.load(open('part11/shots.json'))['shots']
w=360 if draft else 720
h=w*16//9
n=shots[-1]['end']
out=area/'detail'
out.mkdir(exist_ok=True)
im=Image.new('RGB',(960,len(shots)*160),'#162731')
d=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',14)
t={e['id']:e['start'] for e in json.load(open('part11/performance.json'))}
pairs=[(8,'The declaration'),(110,'The reveal'),(159,'The lapel'),(233,'Lunch'),(407,'Extra pickles'),
       (496,'Sharing'),(598,'The calculation'),(675,'Weekends'),(810,'Christmas'),(866,'Why?'),
       (937,'The twenty-sixth'),(1089,'The burger'),(1138,'The withdrawal'),(1282,'Taking the weight'),(n-1,'Still')]
beat=sorted({f for f,_ in pairs}|{0,29,30,61,89,90,201,323,384,445,534,606,739,781,981,1040,1192,1232,1271,1326,1363,1371,1430,1453})
stats=[];prev=None
with sp.Popen(['ffmpeg','-v','error','-xerror','-i',movie,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as proc:
 for y,s in enumerate(shots):
    a,b=s['start'],s['end']
    selected=np.linspace(a,b-1,9).round().astype(int).tolist()
    d.text((7,49+160*y),s["id"],font=font,fill='#ffd393')
    d.text((7,70+160*y),str(a),font=font)
    for f in range(a,b):
        raw=proc.stdout.read(w*h*3)
        pic=Image.frombytes("RGB",(w,h),raw)
        if f in selected:im.paste(pic.resize((89,158)),(145+90*selected.index(f),y*160))
        if f in beat:pic.save(out/f'pick-{f:04d}.png',compress_level=2)
        small=np.asarray(pic.resize((90,160)),float)
        stats.append([f,float(np.abs(prev-small).mean()) if f and f!=a else None,small.mean(),small.std()])
        prev=small
 assert proc.stdout.read()==b'' and proc.wait()==0
for i in range((len(shots)+8)//9):im.crop((0,i*1440,960,min(im.height,(i+1)*1440))).save(out/f'motion-{i}.jpg',quality=93)
dump(out/'scan.json',dict(sha256=digest(movie),columns=['frame','within_cut_change','mean','std'],motion=stats))
print(movie,n,'largest noncut',sorted((r[1],r[0]) for r in stats if r[1])[-6:])
if not draft:
    s=Image.new('RGB',(1194,5*388+86),'#10222a')
    draw=ImageDraw.Draw(s)
    draw.text((19,21),'SEDUCTION     /     Early cut on the left     •     Checked picture on the right',font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif.ttf',25),fill='#fff0d4')
    for i,(f,label) in enumerate(pairs):
        x=i%3*398+9;y=i//3*388+77
        for j,root in enumerate([early,area]):
            src=Image.open(root/'detail'/f'pick-{f:04d}.png')
            s.paste(src.resize((189,336),Image.Resampling.LANCZOS),(x+j*190,y))
        draw.text((x+4,y+343),f'{f:04d}     {label}',font=font,fill='#ffcb85')
    s.save(base/'comparisons/matched.jpg',quality=96)
