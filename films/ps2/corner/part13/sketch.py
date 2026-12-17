from PIL import Image, ImageDraw
im=Image.new('RGB',(900,534),'#551538')
d=ImageDraw.Draw(im)
for i in range(3):
    x0=300*i+150
    d.rectangle([x0-146,347,x0+146,495],'#cab393')
    pts=[]
    for s,c,h in [(-1,'#542e48','#d19a54'),(1,'#194152','#46252b')]:
        x=x0+s*(86-i*11)
        d.ellipse([x-41,132,x+41,309],c)
        d.ellipse([x-23,85,x+23,143],'#c07c58')
        d.pieslice([x-25,75,x+25,125],180,360,h)
        if s<0:d.rectangle([x-22,109,x+23,119],outline='black',width=3)
        for k in [-1,1]:
            a=(x0+s*([113,82,45][i] if k==1 else [43,12,2][i]),235+k*36+[0,19,-13][i]*s)
            d.line((x+34*k*s,158,x+49*k*s,228,*a),c,20)
            pts.append(a)
    d.polygon([pts[j]for j in (0,1,3,2)],'#fff3cb','#e11c31',4)
    for x,y in pts:d.ellipse([x-10,y-11,x+10,y+11],'#cf9364','#732d2a',2)
im.save('part13/storyboard/pockets.png')
