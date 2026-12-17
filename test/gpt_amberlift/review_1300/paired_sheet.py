import sys
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
r=Path('paired')
p=json.loads((r/'result.json').read_text())
if len(sys.argv)==2:
    seq=p['blocks'][int(sys.argv[1])]['pictures']
    w,h=108,192
    pic=Image.new('RGB',(6*(w*2+10),5*(h+34)),'#171717')
    for i,f in enumerate(seq):
        x=(i%6)*(2*w+10);y=(i//6)*(h+34)
        ImageDraw.Draw(pic).text((x+2,y+1),str(f),font=ImageFont.truetype('fast/data/DejaVuSans-Bold.ttf',14),fill='#ece5cc')
        for j,name in enumerate(('old','new')):
            pic.paste(Image.open(r/f'{name}_{f}.jpg').resize((w,h),Image.Resampling.LANCZOS),(x+j*(w+1),y+23))
    pic.save(f'grid{sys.argv[1]}.jpg',quality=94)
else:
    code=Path('sheet.py').read_text().replace("Path('probe')","Path('paired')").replace("Cedar lighting test","Cedar style test")
    exec(compile(code,'sheet.py','exec'))
