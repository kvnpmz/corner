"""Draw separate fronts and shadows on the shared jacket chart."""
import numpy as np
from PIL import Image,ImageDraw
from ensemble import men,suit
from model import col

def jacket(k,man):
    work=k!='R'
    man.design.update(tie=None,cuffs=None,crown=None,seat='727573',legs='797875')
    if work:man.design.update(shoes=['15181c','0b121f','1d2329','886646','4c3529','50332b','583629','2a1918'])
    cloth='5485aa' if work else 'd89a2d'
    dark='#2e506e' if work else '#905219'
    line='#9db5ba' if work else '#f4bf62'
    shirt='#e9d9b0' if k!='G' else '#a73020'
    im=Image.new('RGB',(512,512),'#'+cloth)
    d=ImageDraw.Draw(im)
    d.polygon([(138,0),(373,0),(256,176 if work else 285)],shirt)
    for sign in [1,-1]:
        def at(x,y):return (256+x*sign,y)
        if work:
            d.polygon([at(0,176),at(58,0),at(127,0),at(153,133),at(77,104)],dark)
            d.line([at(58,7),at(94,98),at(148,125)],line,3)
            d.line([at(12,179),at(12,510)],dark,4)
            d.line([at(20,173),at(20,510)],line,2)
            d.line([at(x,y) for x,y in [(87,217),(87,383),(173,409),(245,389),(245,217)]],dark,6)
            d.line([at(x,y) for x,y in [(96,219),(96,376),(173,402),(238,383),(238,220)]],line,2)
            d.polygon([at(79,219),at(250,219),at(247,260),at(173,274),at(79,250)],dark)
        else:
            d.line([at(130,0),at(10,284),at(10,512)],dark,26)
            d.line([at(117,0),at(0,281),at(0,512)],line,6)
    for i in range(188 if work else 304,505,78):
        d.ellipse((244,i-12,268,i+12),fill='#53301f',outline='#c8ac6a',width=4)
    if work:
        d.rounded_rectangle((329,124,477,252),21,'#183653',line,5)
        d.rounded_rectangle((336,131,470,245),16,outline='#dba957',width=3)
        d.line([(364,146),(380,146),(394,220),(445,208)],'#ffe7a3',10)
        d.polygon([(394,164),(426,156),(438,196),(402,204)],'#f4ab52')
        d.ellipse((380,208,402,230),fill='#e7e2bc')
    grain=suit.cloth_tone(192)
    men.LIBRARY[k+'front']=np.asarray(im.resize((192,192),Image.Resampling.LANCZOS))/255*grain
    men.LIBRARY[k+'key']=np.ones((4,4,3))
    men.LIBRARY[k+'weave']=grain*col(cloth)
    men.LIBRARY[k+'drill']=grain*col('515866' if work else '785344')
    man.design['maps']=dict(man.design['maps'],legs=k+'drill')
