from PIL import Image
from pathlib import Path
import sys
d=Path('probe' if len(sys.argv)<2 else sys.argv[1])
t=Image.new('RGB',(960,800))
for i,(f,x,y) in enumerate([(10,130,225),(1133,75,140)]):
    for j,k in enumerate(('old','new')):
        file=d/f'{k}_{f}.jpg'
        im=Image.open(file)
        t.paste(im.crop((x,y,x+480,y+400)),(j*480,i*400))
t.save('detail.png')
