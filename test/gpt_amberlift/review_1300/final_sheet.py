"""Small proof sheet comparing matching source frames without changing their colors."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys
frames=list(map(int,sys.argv[1:]))
root=Path('frames')
fnt='fast/data/DejaVuSans-Bold.ttf'
preview=len(frames)>4
w,h=(180,320) if preview else (396,704)
pair=2*w+38
cols=4 if preview else 2
rows=(len(frames)+cols-1)//cols
row=h+88
pic=Image.new('RGB',(cols*pair+10,rows*row+22),'#151616')
d=ImageDraw.Draw(pic)
font=ImageFont.truetype(fnt,12 if preview else 18)
small=ImageFont.truetype(fnt,12 if preview else 15)
for i,f in enumerate(frames):
    x,y=18+pair*(i%cols),13+(i//cols)*row
    d.text((x,y+3),f'FRAME {f:04}',font=small,fill='#c8aa84')
    for name,label,col in [('old','Part 12',0),('new','Cedar style preview',1)]:
        X=x+col*(w+8)
        d.text((X,y+30),label,font=font,fill='#f7f7f7')
        im=Image.open(root/f'{name}_{f}.jpg')
        pic.paste(im.resize((w,h),Image.Resampling.LANCZOS),(X,y+60))
pic.save('proof.jpg' if preview else 'Part_12_lighting_test.jpg',quality=96,subsampling=0)
