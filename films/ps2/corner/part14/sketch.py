from PIL import Image,ImageDraw
im=Image.new('RGB',(810,480),'#9dc7bd')
d=ImageDraw.Draw(im)
for i in range(3):
 x=135+270*i
 d.rectangle((x-133,233,x+132,436),'#852033')
 for s,c,h in [(-1,'#114152','#471c18'),(1,'#65264c','#d38a42')]:
    a=x+s*[69,34,28][i]; y=143+([0,29,-8][i] if s==1 else 0)
    d.ellipse((x+s*54-68,203,x+s*54+68,420),c)
    d.ellipse((a-33,y,a+33,y+85),'#dd9765')
    d.pieslice((a-37,y-10,a+37,y+52),180,360,h)
    d.line((a-13,y+38,a+12,y+36),'#3d2218',5)
    d.arc((a-15,y+39,a+15,y+65),10,170,'#892817',4)
    if s==-1 or i==2:
        b=y-2
        d.polygon([(a-34,b),(a-41,b-53),(a-17,b-33),(a,b-66),(a+15,b-32),(a+40,b-52),(a+34,b)],'#ffce3c')
 for s in ([-1] if i==1 else [1] if i==2 else []):
    d.line((x+s*62,240,x+s*40,310,x-s*44,247),'#114152' if s<0 else '#65264c',34)
    d.ellipse((x-s*44-16,222,x-s*44+16,260),'#dd9765')
 d.rectangle((x-133,363,x+132,477),'#bf6e39')
 d.ellipse((x-90,375,x+90,423),'#ffefcf')
im.save('part14/storyboard/pull.png')
