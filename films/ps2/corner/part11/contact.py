"""Frame by frame tri-view with one batch shared across the three lenses."""
from pathlib import Path
import subprocess as sp
import play as p
from PIL import Image
from sound import dump
p.setup(180,0);p.data()
dest=Path("out/part11/comparisons")
stem="rough" if p.provisional else "transfer"
size=360
screen=p.Screen(size,size,4)
p.render(p.touch)
table=[]
start=p.touch-32
stop=p.ready+9
with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{3*size}x{size}','-pix_fmt','rgb24','-framerate','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','13',dest/(stem+'.mp4')],stdin=sp.PIPE) as writer:
    for f in range(start,stop):
        b=p.Batch()
        P=p.parcel(f)
        row=dict(frame=f,parcel=P.tolist(),**p.owners(f))
        for w in "GX":
            arm=p.person(b,w,f)
            row[w]=arm.tolist()
            p.chair(b,p.A([p.seats[w][0],0,14.66]),1)
        p.props(b,f,p.rows_at(f),'GX')
        p.shadow.cast(b,P)
        strip=Image.new("RGB",(size*3,size))
        for i,vec in enumerate(([0,.062,.814],[.754,.089,.235],[0,.823,.076])):
            screen.start()
            p.camera(P+vec,P,52,1)
            b.draw()
            strip.paste(screen.read(),(i*size,0))
        b.release()
        if f in (start,p.touch,p.load,p.touch+55,p.release,p.release+8,p.release+23,p.ready):
            strip.save(dest/(stem+str(f)+'.png'))
        writer.stdin.write(strip.tobytes())
        table.append(row)
    writer.stdin.close();assert writer.wait()==0
dump(dest/(stem+'.json'),table)
